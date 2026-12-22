"""SQLAlchemy engine and request-scoped session helpers."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.core.config import Settings


def create_database_engine(settings: Settings) -> Engine:
    """Create a sync SQLAlchemy engine for SQLite or PostgreSQL-compatible URLs."""

    connect_args = {}
    poolclass = None
    if settings.database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
        if ":memory:" in settings.database_url:
            poolclass = StaticPool
    return create_engine(
        settings.database_url,
        connect_args=connect_args,
        poolclass=poolclass,
        future=True,
    )


class Database:
    """Own an engine and session factory for one application instance."""

    def __init__(self, settings: Settings) -> None:
        self.engine = create_database_engine(settings)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )

    def session(self) -> Generator[Session, None, None]:
        """Yield one database session and always close it."""

        db = self.session_factory()
        try:
            yield db
        finally:
            db.close()

    def create_schema(self) -> None:
        """Create missing tables for the local modular-monolith runtime."""

        from backend.app.incident import models  # noqa: F401
        from backend.app.db.base import Base

        Base.metadata.create_all(self.engine)
