from .rag import build_vectorstore

if __name__ == "__main__":
    store = build_vectorstore()
    print("Ingestion complete. Chroma collection:", store._collection.name)


