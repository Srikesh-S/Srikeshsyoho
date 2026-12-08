"""fetch_all(): offset pagination + OAuth2 client-credentials token refresh + rate-limit sleeping."""
import logging
import time
from typing import Callable

import httpx

logger = logging.getLogger("client")


class FetchError(Exception):
    pass


def get_token(http: httpx.Client, token_url: str, client_id: str, client_secret: str) -> str:
    """OAuth 2.0 client-credentials flow: exchange client id + secret for an access token."""
    resp = http.post(
        token_url,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
    )
    resp.raise_for_status()
    logger.info("Obtained a new access token")
    return resp.json()["access_token"]


def fetch_all(
    url: str,
    *,
    token_url: str,
    client_id: str,
    client_secret: str,
    page_size: int = 10,
    client: httpx.Client | None = None,
    sleep: Callable[[float], None] = time.sleep,   # injectable so tests don't really wait
) -> list[dict]:
    """Download every item from an offset-paginated endpoint.

    * pagination  : ?offset=0&limit=N, then offset += len(items) until `total` is reached
    * 401         : the token expired -> fetch a new one and retry the SAME page
    * rate limit  : when X-RateLimit-Remaining is 0, sleep X-RateLimit-Reset seconds
                    (a 429 + Retry-After is handled the same way)
    """
    http = client or httpx.Client(timeout=10)
    results: list[dict] = []
    offset = 0
    token: str | None = None
    auth_failures_in_a_row = 0

    try:
        while True:
            if token is None:
                token = get_token(http, token_url, client_id, client_secret)

            resp = http.get(
                url,
                params={"offset": offset, "limit": page_size},
                headers={"Authorization": f"Bearer {token}"},
            )

            if resp.status_code == 401:
                auth_failures_in_a_row += 1
                if auth_failures_in_a_row > 1:     # a brand-new token was rejected too -> give up
                    raise FetchError("Still 401 after refreshing the token")
                logger.info("401 received -> refreshing token")
                token = None
                continue
            auth_failures_in_a_row = 0

            if resp.status_code == 429:
                wait = float(resp.headers.get("Retry-After", 1))
                logger.info("429 received -> sleeping %.2fs", wait)
                sleep(wait)
                continue

            resp.raise_for_status()
            body = resp.json()
            items = body["items"]
            results.extend(items)
            offset += len(items)
            logger.info("Fetched %d/%d items", len(results), body["total"])

            if not items or offset >= body["total"]:
                return results

            if resp.headers.get("X-RateLimit-Remaining") == "0":
                wait = float(resp.headers.get("X-RateLimit-Reset", 1))
                logger.info("Rate limit reached -> sleeping %.2fs", wait)
                sleep(wait)
    finally:
        if client is None:
            http.close()
