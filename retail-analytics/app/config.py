"""Settings come from environment variables (loaded from .env). Never hard-code secrets."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # does not override variables that are already set (tests rely on this)


@dataclass(frozen=True)
class Settings:
    database_url: str
    test_database_url: str
    mongo_url: str
    mongo_db: str
    api_key: str
    webhook_secret: str


def get_settings() -> Settings:
    # Read at call time (not import time) so tests can set env vars first.
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL", "postgresql+psycopg2://retail:retail@localhost:5433/retail"
        ),
        test_database_url=os.getenv(
            "TEST_DATABASE_URL", "postgresql+psycopg2://retail:retail@localhost:5433/retail_test"
        ),
        mongo_url=os.getenv("MONGO_URL", "mongodb://localhost:27017"),
        mongo_db=os.getenv("MONGO_DB", "retail_events"),
        api_key=os.getenv("API_KEY", ""),
        webhook_secret=os.getenv("WEBHOOK_SECRET", ""),
    )
