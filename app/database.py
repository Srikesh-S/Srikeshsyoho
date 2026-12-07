"""Engine with an explicitly configured connection pool + session factory."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


engine = create_engine(
    get_settings().database_url,
    pool_size=5,         # connections kept open and reused
    max_overflow=10,     # extra temporary connections allowed under load (max 15 in total)
    pool_timeout=30,     # seconds to wait for a free connection before raising an error
    pool_recycle=1800,   # replace connections older than 30 min (avoids stale connections)
    pool_pre_ping=True,  # test a connection before using it, so dead ones are replaced
)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db():
    """FastAPI dependency: one session per request, always closed afterwards."""
    with SessionLocal() as db:
        yield db
