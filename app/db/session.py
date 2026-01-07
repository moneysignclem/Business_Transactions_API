import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.db.base import Base

settings = get_settings()


def _ensure_sqlite_path(url: str) -> None:
    if not url.startswith("sqlite:///"):
        return
    db_path = url.replace("sqlite:///", "", 1)
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)


def _engine_from_settings():
    connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
    _ensure_sqlite_path(settings.database_url)
    return create_engine(settings.database_url, future=True, echo=False, connect_args=connect_args)


engine = _engine_from_settings()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)


def init_db() -> None:
    """Create database tables if they do not exist."""
    from app import models  # noqa: F401 - ensure models are registered

    Base.metadata.create_all(bind=engine)


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

