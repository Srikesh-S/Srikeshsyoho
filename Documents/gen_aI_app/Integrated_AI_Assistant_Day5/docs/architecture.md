# Architecture diagram

```mermaid
flowchart LR
    UI[HTML / JavaScript Chat UI] -->|fetch JSON / multipart| API[FastAPI]
    API -->|retrieve chunks| VS[(Local Vector Store)]
    API -->|customer lookup| CRM[CRM Tool]
    API -->|order lookup| ORDER[Order Tool]
    CRM --> DB[(PostgreSQL)]
    ORDER --> DB
    API -->|optional LLM request| LLM[Gemini API]
    API -->|session history| HIST[(Session Memory)]
    UI -->|POST /draft-email| API
```

The starter project uses SQLite by default so it runs locally without installing PostgreSQL. Set `DATABASE_URL` to PostgreSQL in `.env` to use PostgreSQL. The local retrieval implementation is a lightweight lexical store; for production, replace it with an embedding-backed vector database such as Chroma or pgvector.
