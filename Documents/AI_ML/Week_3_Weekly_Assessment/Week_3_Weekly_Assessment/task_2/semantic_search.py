import numpy as np
from sentence_transformers import SentenceTransformer

FAQS = [
    ("HR", "How many casual leaves can an employee take each year?"),
    ("HR", "What is the process for applying for annual leave?"),
    ("HR", "Are employees allowed to work from home?"),
    ("HR", "Where can I find the company remote work policy?"),
    ("IT", "How do I reset my password if I cannot sign in?"),
    ("IT", "What should I do when my account login is locked?"),
    ("IT", "How can I connect to the office VPN?"),
    ("IT", "Who should I contact about a laptop problem?"),
    ("Payroll", "On which date is the monthly salary credited?"),
    ("Payroll", "How can I download my monthly payslip?"),
    ("Payroll", "How are salary deductions and tax calculated?"),
    ("Payroll", "Who can help if my salary payment is missing?")
]

def cosine_similarity(a, b):
    """Cosine similarity implemented with NumPy; returns 0 for zero vectors."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom else 0.0

def keyword_search(query, top_k=3):
    q = set(query.lower().split())
    scored = []
    for item in FAQS:
        words = set(item[1].lower().replace("?", "").split())
        scored.append((len(q & words), item))
    return [item for score, item in sorted(scored, key=lambda x: x[0], reverse=True)[:top_k] if score > 0]

def semantic_search(query, model, embeddings, top_k=3):
    q_vec = model.encode([query], normalize_embeddings=False)[0]
    scores = [cosine_similarity(q_vec, vec) for vec in embeddings]
    indices = np.argsort(scores)[::-1][:top_k]
    return [(FAQS[i], round(scores[i], 3)) for i in indices]

def main():
    print("Loading sentence-transformers model (first run downloads it)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    questions = [x[1] for x in FAQS]
    embeddings = model.encode(questions, normalize_embeddings=False)
    queries = ["I cannot log in", "when is salary credited", "work from home rules"]
    for query in queries:
        kw = keyword_search(query)
        sem = semantic_search(query, model, embeddings)
        print(f"\nQUERY: {query}")
        print("Keyword:", kw if kw else "No keyword match")
        print("Semantic:", sem)
    print("\nComparison guidance:")
    print("- 'I cannot log in': semantic search can connect 'log in' with password reset/account locked.")
    print("- 'work from home rules': semantic search can connect 'rules' with remote work policy.")
    print("- 'when is salary credited': keyword search may also perform well because key words overlap.")

if __name__ == "__main__":
    main()
