import os

# Set BEFORE importing the app so tests never depend on your real .env secrets.
os.environ["API_KEY"] = "test-api-key"
os.environ["WEBHOOK_SECRET"] = "test-webhook-secret"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import Base, get_db
from app.main import app
from app import models  # noqa: F401  (registers the tables on Base.metadata)


@pytest.fixture(scope="session")
def test_engine():
    """A separate TEST database (retail_test) - the real 'retail' data is never touched."""
    url = make_url(get_settings().test_database_url)
    assert url.database and url.database.endswith("_test"), "test DB name must end with _test"

    # create the test database if it does not exist yet
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": url.database}
        ).scalar()
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{url.database}"'))
    admin.dispose()

    engine = create_engine(url, pool_pre_ping=True)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def clean_tables(test_engine):
    """Every test starts with empty tables."""
    with test_engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE orders, products, customers RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def session_factory(test_engine):
    return sessionmaker(bind=test_engine, expire_on_commit=False)


@pytest.fixture
def client(session_factory):
    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def auth():
    return {"X-API-Key": "test-api-key"}


@pytest.fixture
def customer_payload():
    return {"name": "Arun", "city": "Chennai", "email": "arun@example.com", "phone": "9876543210"}
