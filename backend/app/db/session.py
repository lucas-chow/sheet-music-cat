"""The database engine and the per-request session.

One SQLite file, one session per request, one write transaction per request
(DEV-STOR-01 … DEV-STOR-04).
"""

from collections.abc import AsyncIterator
from pathlib import Path

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings


def build_engine(database_path: Path) -> AsyncEngine:
    """Build an engine for one SQLite file."""
    url = f"sqlite+aiosqlite:///{database_path}"
    engine = create_async_engine(url, echo=False, connect_args={"timeout": 30})
    _register_pragmas(engine)
    return engine


def _register_pragmas(engine: AsyncEngine) -> None:
    """Turn on foreign keys and WAL for every connection (DEV-STOR-12)."""

    @event.listens_for(engine.sync_engine, "connect")
    def _set_pragmas(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Build the session factory for one engine."""
    return async_sessionmaker(engine, expire_on_commit=False)


engine = build_engine(settings.database_path)
session_factory = build_session_factory(engine)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """Yield one session per request; commit on success, roll back on error."""
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
