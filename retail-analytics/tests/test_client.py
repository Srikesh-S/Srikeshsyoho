"""fetch_all(): pagination, token refresh on 401, sleeping on rate limit (no database needed)."""
import httpx
import pytest
from fastapi.testclient import TestClient

from app.client import FetchError, fetch_all
from app.mock_server import create_mock_app

URL = "http://testserver/items"
TOKEN_URL = "http://testserver/oauth/token"


class FakeClock:
    """Lets the test 'sleep' instantly while the mock server still sees time pass."""
    def __init__(self):
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self):
        return self.now

    def sleep(self, seconds: float):
        self.sleeps.append(seconds)
        self.now += seconds


def run(app, clock, **kwargs):
    return fetch_all(
        URL, token_url=TOKEN_URL, client_id="demo-client", client_secret="demo-secret",
        client=TestClient(app), sleep=clock.sleep, **kwargs,
    )


def test_fetch_all_paginates_refreshes_token_and_respects_rate_limit():
    clock = FakeClock()
    app = create_mock_app(token_max_uses=2, rate_limit=2, window_seconds=1.0,
                          total_items=23, clock=clock)
    items = run(app, clock, page_size=10)

    assert [i["id"] for i in items] == list(range(1, 24))      # all 23 items, in order, no dupes
    assert app.state.stats["unauthorized"] >= 1                # token expired at least once...
    assert app.state.stats["tokens_issued"] >= 2               # ...and was refreshed
    assert len(clock.sleeps) >= 1                              # slept when remaining hit 0
    assert app.state.stats["rate_limited"] == 0                # never actually got a 429


def test_fetch_all_with_bad_credentials_fails():
    clock = FakeClock()
    app = create_mock_app(clock=clock)
    with pytest.raises(httpx.HTTPStatusError):
        fetch_all(URL, token_url=TOKEN_URL, client_id="demo-client", client_secret="WRONG",
                  client=TestClient(app), sleep=clock.sleep)
