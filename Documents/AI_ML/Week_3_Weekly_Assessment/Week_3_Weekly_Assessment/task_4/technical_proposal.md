# Technical Proposal: Contract Question Answering (60-page contract)

## 1. Problem and objective
Employees need to find reliable answers inside a 60-page contract. Manually searching long documents is slow, while a general chatbot may produce plausible but unsupported answers. The goal is a secure question-answering assistant that returns concise answers with exact page and clause citations, or clearly says when the contract does not contain enough information.

## 2. Recommended approach
Use Retrieval-Augmented Generation (RAG), not model fine-tuning.

1. Ingest approved PDF/DOCX contract files and extract text while preserving page numbers, headings, and clause identifiers.
2. Split text into overlapping chunks aligned to clause boundaries; attach document ID, page, and clause metadata.
3. Generate embeddings and store chunks in a vector index. Use keyword search alongside vector retrieval (hybrid retrieval).
4. For each question, retrieve the most relevant chunks, optionally rerank them, and pass only those chunks to the LLM.
5. Require the model to answer only from retrieved text, cite page/clause for each material claim, and return “Not found in the supplied contract” when evidence is insufficient.
6. Log questions, retrieved evidence, citations, and user feedback. Enforce document-level access permissions.

## 3. Data requirements
- The current, approved 60-page contract in searchable PDF or DOCX format.
- Page numbers, clause headings/IDs, version, effective date, and document owner.
- A reviewed evaluation set of at least 50 representative questions with expected answers and supporting page/clause citations; include unanswerable and ambiguous questions.
- Access-control rules and retention requirements. Do not index confidential documents without authorization.

## 4. Evaluation and target
Primary metric: **citation-supported answer accuracy** — percentage of answerable test questions where the answer is materially correct and every key claim is supported by the cited contract passage.

Target: **at least 90%** on the reviewed test set before pilot release. Also track retrieval Recall@5 (target ≥ 95%), unanswerable-question abstention accuracy (target ≥ 95%), and median response latency (target ≤ 8 seconds). Legal/contract owner signs off on the test set and pilot.

## 5. Estimated build time
Approximately **2–3 weeks** for a small engineering team:
- Days 1–2: document ingestion, access requirements, and evaluation set.
- Days 3–5: chunking, embeddings, hybrid retrieval, and citation metadata.
- Days 6–8: LLM answer generation, abstention behavior, and UI/API.
- Days 9–11: evaluation, error analysis, security checks, and refinement.
- Days 12–15: user acceptance testing, documentation, and pilot deployment.
Schedule depends on document quality, security review, and availability of contract experts.

## 6. Key trade-offs and risks
- **RAG vs fine-tuning:** RAG is easier to update when the contract changes and can show evidence; it still depends on retrieval quality.
- **Chunk size:** small chunks improve precision but can lose context; clause-aware overlapping chunks reduce this risk.
- **Hybrid retrieval:** improves coverage of exact clause terms and semantic paraphrases, but adds indexing and tuning work.
- **Cost and latency:** embeddings and LLM calls add per-query cost; caching and smaller models can reduce it, subject to evaluation.
- **Hallucination/legal risk:** citations and abstention reduce risk but do not eliminate it. The assistant is not a legal decision-maker.

## 7. Human review and release criteria
A contract owner or legal reviewer must verify high-impact answers involving liability, termination, payment, renewal, privacy, or ambiguous wording. Users must be able to open cited source pages. Do not use the system as a substitute for legal advice or to make binding decisions automatically.

## 8. Why not just ask ChatGPT?
A general chat session may not have the approved contract version, may lack company access controls and audit logs, and can produce uncited or incorrect details. A purpose-built RAG system restricts answers to authorized contract passages, preserves page/clause citations, supports abstention, and can be tested against a reviewed question set. A general chatbot can help explore wording, but it is not a controlled production workflow.
