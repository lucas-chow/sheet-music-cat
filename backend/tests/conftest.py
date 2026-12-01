"""Test fixtures shared by the backend suite."""

from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base
from app.db.session import build_engine, build_session_factory


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    """A temporary SQLite file, never the developer's `data/` (DEV-TEST-04)."""
    return tmp_path / "test.db"


@pytest.fixture
async def db_session(database_path: Path) -> AsyncIterator[AsyncSession]:
    """A session on a temporary database with the schema applied."""
    engine = build_engine(database_path)
    factory = build_session_factory(engine)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with factory() as session:
        yield session
    await engine.dispose()


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """An HTTP client over the ASGI app."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
