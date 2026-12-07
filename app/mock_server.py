"""A small fake third-party API used to exercise fetch_all():
   POST /oauth/token  - client-credentials token endpoint
   GET  /items        - offset-paginated, token-protected, rate-limited

Run it:  uvicorn app.mock_server:app --port 9000
"""
import secrets
import time
from typing import Callable
from urllib.parse import parse_qs

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse


def create_mock_app(
    *,
    client_id: str = "demo-client",
    client_secret: str = "demo-secret",
    token_max_uses: int = 3,        # each token "expires" after this many successful calls
    rate_limit: int = 4,            # requests allowed per window
    window_seconds: float = 2.0,
    total_items: int = 45,
    clock: Callable[[], float] = time.monotonic,
) -> FastAPI:
    app = FastAPI(title="Mock OAuth + Items API")
    tokens: dict[str, int] = {}
    window = {"start": clock(), "count": 0}
    app.state.stats = {"tokens_issued": 0, "unauthorized": 0, "rate_limited": 0}

    @app.post("/oauth/token")
    async def token(request: Request):
        form = parse_qs((await request.body()).decode())
        get = lambda key: form.get(key, [""])[0]  # noqa: E731
        if get("grant_type") != "client_credentials":
            return JSONResponse({"error": "unsupported_grant_type"}, status_code=400)
        if get("client_id") != client_id or get("client_secret") != client_secret:
            return JSONResponse({"error": "invalid_client"}, status_code=401)
        access_token = secrets.token_urlsafe(16)
        tokens[access_token] = token_max_uses
        app.state.stats["tokens_issued"] += 1
        return {"access_token": access_token, "token_type": "Bearer", "expires_in": 3600}

    @app.get("/items")
    def items(request: Request, offset: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=50)):
        bearer = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        if tokens.get(bearer, 0) <= 0:
            app.state.stats["unauthorized"] += 1
            return JSONResponse(
                {"detail": "Invalid or expired token"},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )

        now = clock()
        if now - window["start"] >= window_seconds:
            window["start"], window["count"] = now, 0
        reset_in = max(window_seconds - (now - window["start"]), 0.0)

        if window["count"] >= rate_limit:
            app.state.stats["rate_limited"] += 1
            return JSONResponse(
                {"detail": "Rate limit exceeded"},
                status_code=429,
                headers={
                    "Retry-After": f"{max(reset_in, 0.01):.2f}",
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": f"{reset_in:.2f}",
                },
            )

        window["count"] += 1
        tokens[bearer] -= 1
        data = [
            {"id": i, "name": f"Item {i}"}
            for i in range(offset + 1, min(offset + limit, total_items) + 1)
        ]
        return JSONResponse(
            {"items": data, "total": total_items, "offset": offset, "limit": limit},
            headers={
                "X-RateLimit-Limit": str(rate_limit),
                "X-RateLimit-Remaining": str(rate_limit - window["count"]),
                "X-RateLimit-Reset": f"{reset_in:.2f}",
            },
        )

    return app


app = create_mock_app()
