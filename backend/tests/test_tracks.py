"""Tests for the background track routes."""

from pathlib import Path

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.types import Notation
from app.services import scores as service

#: A tiny file that stands in for an mp3.
TRACK = b"ID3\x03\x00\x00\x00\x00\x00\x00background audio"


@pytest.fixture
def work_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Keep the tracks out of the developer's data folder."""
    data_dir = tmp_path / "data"
    monkeypatch.setattr(settings, "data_dir", data_dir)
    return data_dir


@pytest.fixture
async def a_score(db_session: AsyncSession) -> str:
    """One score in the library."""
    score = await service.create_score(db_session, notation=Notation.STAFF, title="Canon")
    await db_session.commit()
    return score.id


async def test_a_track_is_uploaded(client: AsyncClient, work_dir: Path, a_score: str) -> None:
    response = await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "song.mp3"
    assert body["content_type"] == "audio/mpeg"
    assert body["size_bytes"] == len(TRACK)


async def test_the_track_is_kept_under_the_data_folder(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
    )
    kept = list((work_dir / "tracks" / a_score).glob("background.*"))
    assert len(kept) == 1
    assert kept[0].read_bytes() == TRACK


async def test_a_file_that_is_not_audio_is_rejected(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    response = await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 415
    assert response.json()["code"] == "UNSUPPORTED_FILE"


async def test_a_track_is_described(client: AsyncClient, work_dir: Path, a_score: str) -> None:
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
    )
    body = (await client.get(f"/api/v1/scores/{a_score}/track")).json()
    assert body["filename"] == "song.mp3"
    assert body["size_bytes"] == len(TRACK)


async def test_the_audio_is_served(client: AsyncClient, work_dir: Path, a_score: str) -> None:
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
    )
    response = await client.get(f"/api/v1/scores/{a_score}/track/audio")
    assert response.status_code == 200
    assert response.content == TRACK
    assert response.headers["content-type"] == "audio/mpeg"


async def test_a_second_track_replaces_the_first(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("one.mp3", TRACK, "audio/mpeg")},
    )
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("two.mp3", TRACK, "audio/mpeg")},
    )
    body = (await client.get(f"/api/v1/scores/{a_score}/track")).json()
    assert body["filename"] == "two.mp3"


async def test_a_track_is_deleted(client: AsyncClient, work_dir: Path, a_score: str) -> None:
    await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
    )
    response = await client.delete(f"/api/v1/scores/{a_score}/track")
    assert response.status_code == 204
    assert (await client.get(f"/api/v1/scores/{a_score}/track")).status_code == 404


async def test_a_score_without_a_track_is_a_404(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    response = await client.get(f"/api/v1/scores/{a_score}/track")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


async def test_a_write_from_another_origin_is_rejected(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    response = await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
        headers={"Origin": "https://elsewhere.example"},
    )
    assert response.status_code == 403
    assert response.json()["code"] == "UNTRUSTED_ORIGIN"


async def test_a_write_from_the_app_is_allowed(
    client: AsyncClient, work_dir: Path, a_score: str
) -> None:
    response = await client.post(
        f"/api/v1/scores/{a_score}/track",
        files={"file": ("song.mp3", TRACK, "audio/mpeg")},
        headers={"Origin": settings.cors_origins[0]},
    )
    assert response.status_code == 201
