import json, math, re
from pathlib import Path

STORE_PATH = Path("data/vector_store.json")

def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def _similarity(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / math.sqrt(len(ta) * len(tb))

class LocalVectorStore:
    """Small persistent lexical-retrieval store for the training project.
    Replace with Chroma/pgvector embeddings for a production deployment.
    """
    def __init__(self):
        STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
        if not STORE_PATH.exists():
            STORE_PATH.write_text("[]", encoding="utf-8")

    def add_text(self, filename: str, text: str) -> int:
        chunks = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
        if not chunks:
            chunks = [text[:3000]]
        data = json.loads(STORE_PATH.read_text(encoding="utf-8"))
        for index, chunk in enumerate(chunks):
            data.append({"source": filename, "chunk": chunk, "chunk_id": index})
        STORE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return len(chunks)

    def search(self, query: str, limit: int = 3) -> list[dict]:
        data = json.loads(STORE_PATH.read_text(encoding="utf-8"))
        ranked = sorted(data, key=lambda item: _similarity(query, item["chunk"]), reverse=True)
        return [item for item in ranked[:limit] if _similarity(query, item["chunk"]) > 0]
