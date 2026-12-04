"""Test fixtures shared by the backend suite."""

from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.db.base import Base
from app.db.session import build_engine, build_session_factory, get_db_session

# The models are imported before the schema is made, so every table the
# models declare is one the database has.
import app.db.models  # noqa: F401  isort:skip


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    """A temporary SQLite file, never the developer's `data/` (DEV-TEST-04)."""
    return tmp_path / "test.db"


@pytest.fixture
async def db_engine(database_path: Path) -> AsyncIterator[AsyncEngine]:
    """An engine on a temporary database, with the schema applied."""
    engine = build_engine(database_path)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    """A session on the temporary database."""
    factory = build_session_factory(db_engine)
    async with factory() as session:
        yield session


@pytest.fixture
async def client(db_engine: AsyncEngine) -> AsyncIterator[AsyncClient]:
    """An HTTP client over the ASGI app, backed by the temporary database."""
    from app.main import app

    factory = build_session_factory(db_engine)

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db_session] = override_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
    app.dependency_overrides.clear()
