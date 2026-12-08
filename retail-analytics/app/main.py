from fastapi import FastAPI

from app.routers import customers, webhooks

app = FastAPI(title="Order Analytics & Customer API", version="1.0.0")
app.include_router(customers.router)
app.include_router(webhooks.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
