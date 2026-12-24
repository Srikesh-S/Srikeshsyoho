import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from pypdf import PdfReader
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
PDF_PATH = ROOT / "data" / "product_manual.pdf"
CHROMA_DIR = ROOT / ".chroma"
COLLECTION = "product_manual"

def embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def load_pdf_pages():
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Product manual not found: {PDF_PATH}. Add the supplied PDF at data/product_manual.pdf.")
    reader = PdfReader(str(PDF_PATH))
    pages = []
    for page_num, page in enumerate(reader.pages, start=1):
        content = page.extract_text() or ""
        if content.strip():
            pages.append({"page_content": content, "metadata": {"page": page_num}})
    if not pages:
        raise ValueError("No extractable text found in the PDF. If it is scanned, OCR it first.")
    return pages

def build_chunks():
    pages = load_pdf_pages()
    splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
    docs = []
    for page in pages:
        for chunk in splitter.create_documents([page["page_content"]], metadatas=[page["metadata"]]):
            docs.append(chunk)
    return docs

def build_vectorstore():
    docs = build_chunks()
    store = Chroma.from_documents(
        documents=docs,
        embedding=embeddings(),
        persist_directory=str(CHROMA_DIR),
        collection_name=COLLECTION,
    )
    return store

def get_vectorstore():
    if not CHROMA_DIR.exists():
        raise RuntimeError("Chroma index not found. Run: python -m task4.ingest")
    return Chroma(
        collection_name=COLLECTION,
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings(),
    )

def retrieve(question, k=3):
    store = get_vectorstore()
    return store.similarity_search(question, k=k)

def grounded_answer(client, model, question, docs):
    if not docs:
        return "I don't know.", []
    context = "\n\n".join(
        f"[Page {doc.metadata.get('page', 'unknown')}] {doc.page_content}" for doc in docs
    )
    prompt = f"""You are a careful product support assistant.
Answer the question using ONLY the supplied manual excerpts.
If the excerpts do not explicitly contain enough information, reply exactly: I don't know.
Do not use outside knowledge. Do not infer missing product behavior.
Cite no page numbers in the prose; sources are returned separately.
MANUAL EXCERPTS:
{context}

QUESTION: {question}
ANSWER:
"""
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0, max_output_tokens=300),
    )
    answer = (response.text or "").strip()
    if not answer:
        answer = "I don't know."
    pages = sorted({doc.metadata.get("page") for doc in docs if doc.metadata.get("page") is not None})
    return answer, [{"page": p} for p in pages]

def search_manual_tool(question):
    try:
        docs = retrieve(question, k=3)
        return {
            "context": [
                {"page": d.metadata.get("page"), "text": d.page_content}
                for d in docs
            ]
        }
    except Exception as exc:
        return {"error": str(exc)}


