"""Demo of fetch_all() against the mock server.
1) in another terminal:  uvicorn app.mock_server:app --port 9000
2) then:                 python -m scripts.run_client
Watch the log: tokens being refreshed after 401 and sleeping on the rate limit.
"""
import logging

from app.client import fetch_all

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")

if __name__ == "__main__":
    items = fetch_all(
        "http://localhost:9000/items",
        token_url="http://localhost:9000/oauth/token",
        client_id="demo-client",
        client_secret="demo-secret",
        page_size=10,
    )
    print(f"\nDownloaded {len(items)} items (first: {items[0]}, last: {items[-1]})")
