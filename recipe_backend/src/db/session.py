import os
from contextlib import contextmanager
from typing import Iterator, Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session

# Note: Do not read .env file directly; environment is managed by orchestrator.
DEFAULT_DB_URL = "sqlite:///./recipes.db"


class Base(DeclarativeBase):
    """SQLAlchemy Declarative Base for all ORM models."""


def _get_database_url() -> str:
    """Resolve database URL from environment with SQLite fallback."""
    return os.getenv("DATABASE_URL", DEFAULT_DB_URL)


def _create_engine(url: Optional[str] = None) -> Engine:
    """
    Create SQLAlchemy engine with SQLite-specific kwargs.
    """
    url = url or _get_database_url()
    connect_args = {}
    if url.startswith("sqlite"):
        # Needed for SQLite to allow usage across threads in FastAPI
        connect_args["check_same_thread"] = False
    return create_engine(url, connect_args=connect_args, future=True)


# Engine and Session factory
engine: Engine = _create_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, class_=Session)


# PUBLIC_INTERFACE
def get_db() -> Iterator[Session]:
    """
    Yield a database session for request-scoped operations.

    Yields:
        sqlalchemy.orm.Session: An active database session to be used within request lifecycle.

    Usage:
        Dependency in FastAPI routes:
            def endpoint(db: Session = Depends(get_db)):
                ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def db_session() -> Iterator[Session]:
    """
    Context manager for database session useful for scripts or background tasks.

    Example:
        with db_session() as db:
            ...
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# PUBLIC_INTERFACE
def init_db() -> None:
    """
    Initialize database by creating all tables defined in SQLAlchemy models.

    This function imports models to ensure they are registered with Base.metadata
    and then creates tables if they do not already exist.
    """
    # Import here to avoid circular imports at module load time
    from src.db import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
