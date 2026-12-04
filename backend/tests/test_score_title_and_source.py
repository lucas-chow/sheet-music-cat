"""Tests for the score's name and its original file."""

from pathlib import Path

import pytest
from httpx import AsyncClient

from app.core.config import settings

MINIMAL_PDF = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj
trailer<</Root 1 0 R>>
"""


@pytest.fixture
def work_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Keep the uploads out of the developer's data folder."""
    data_dir = tmp_path / "data"
    monkeypatch.setattr(settings, "data_dir", data_dir)
    return data_dir


@pytest.fixture
def no_recognition(monkeypatch: pytest.MonkeyPatch) -> None:
    """Do not run the pipeline in the tests."""

    async def fake(job_id: str, path: Path, notation) -> None:
        return None

    monkeypatch.setattr("app.api.v1.uploads.run_recognition", fake)


async def _upload(client: AsyncClient, filename: str, data: bytes) -> str:
    """Upload a file and return the score id."""
    response = await client.post(
        "/api/v1/scores/upload", files={"file": (filename, data, "application/pdf")}
    )
    assert response.status_code == 201
    return response.json()["score_id"]


async def test_a_score_can_be_renamed(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    response = await client.put(f"/api/v1/scores/{score_id}/title", json={"title": "My Song"})
    assert response.status_code == 200
    assert response.json()["title"] == "My Song"


async def test_the_new_name_is_kept(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    await client.put(f"/api/v1/scores/{score_id}/title", json={"title": "My Song"})
    response = await client.get(f"/api/v1/scores/{score_id}")
    assert response.json()["title"] == "My Song"


async def test_the_name_is_stripped(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    response = await client.put(f"/api/v1/scores/{score_id}/title", json={"title": "  My Song  "})
    assert response.json()["title"] == "My Song"


async def test_an_empty_name_leaves_the_score_without_one(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    response = await client.put(f"/api/v1/scores/{score_id}/title", json={"title": "   "})
    assert response.json()["title"] is None


async def test_a_name_that_is_too_long_is_refused(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    response = await client.put(f"/api/v1/scores/{score_id}/title", json={"title": "x" * 256})
    assert response.status_code == 422


async def test_renaming_a_score_that_is_not_there_is_refused(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    response = await client.put("/api/v1/scores/sco_nothing/title", json={"title": "My Song"})
    assert response.status_code == 404


async def test_the_original_file_is_served(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    response = await client.get(f"/api/v1/scores/{score_id}/source")
    assert response.status_code == 200
    assert response.content == MINIMAL_PDF
    assert response.headers["content-type"].startswith("application/pdf")


async def test_the_original_file_of_an_imported_score_is_not_there(
    client: AsyncClient, work_dir: Path
) -> None:
    response = await client.post(
        "/api/v1/scores/import",
        files={"file": ("notes.musicxml", b"<score-partwise/>", "application/xml")},
    )
    assert response.status_code == 201
    score_id = response.json()["score_id"]
    source = await client.get(f"/api/v1/scores/{score_id}/source")
    assert source.status_code == 404


async def test_the_original_file_of_a_score_that_is_not_there_is_refused(
    client: AsyncClient, work_dir: Path
) -> None:
    response = await client.get("/api/v1/scores/sco_nothing/source")
    assert response.status_code == 404


async def test_the_warnings_carry_what_the_checker_found(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    """A warning says what kind of problem it is and where it is."""
    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    # The raw recognition is what the correction interface reads.
    response = await client.get(f"/api/v1/scores/{score_id}/ocr")
    assert response.status_code == 200
    assert response.json()["warnings"] == []


async def test_a_warning_of_an_unknown_kind_is_shown_as_a_structure(
    client: AsyncClient, work_dir: Path, no_recognition: None, db_session
) -> None:
    from app.services import scores as service

    score_id = await _upload(client, "notes.pdf", MINIMAL_PDF)
    await service.store_raw_recognition(
        db_session,
        score_id,
        {"notes": [], "warnings": [{"kind": "something_new", "detail": "a problem"}]},
    )
    await db_session.commit()

    response = await client.get(f"/api/v1/scores/{score_id}/ocr")
    warnings = response.json()["warnings"]
    assert warnings == [{"kind": "structure", "detail": "a problem", "measure": None}]
