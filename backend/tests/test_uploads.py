"""Tests for the upload and import routes."""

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


async def test_an_upload_of_an_unknown_type_is_rejected(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    response = await client.post(
        "/api/v1/scores/upload", files={"file": ("notes.txt", b"hello", "text/plain")}
    )
    assert response.status_code == 415
    assert response.json()["code"] == "UNSUPPORTED_FILE"


async def test_an_upload_starts_a_job(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    response = await client.post(
        "/api/v1/scores/upload", files={"file": ("score.pdf", MINIMAL_PDF, "application/pdf")}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "QUEUED"
    assert body["id"].startswith("job_")


async def test_an_upload_is_kept_under_the_data_folder(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    response = await client.post(
        "/api/v1/scores/upload", files={"file": ("score.pdf", MINIMAL_PDF, "application/pdf")}
    )
    score_id = response.json()["score_id"]
    uploads = list((work_dir / "uploads" / score_id).glob("source.pdf"))
    assert uploads


async def test_the_same_file_is_not_recognised_twice(
    client: AsyncClient, work_dir: Path, no_recognition: None
) -> None:
    first = await client.post(
        "/api/v1/scores/upload", files={"file": ("score.pdf", MINIMAL_PDF, "application/pdf")}
    )
    second = await client.post(
        "/api/v1/scores/upload", files={"file": ("score.pdf", MINIMAL_PDF, "application/pdf")}
    )
    assert first.json()["score_id"] == second.json()["score_id"]


async def test_an_import_of_musicxml_creates_a_score(client: AsyncClient, work_dir: Path) -> None:
    musicxml = (
        b'<score-partwise version="4.0"><part-list>'
        b'<score-part id="P1"><part-name>Music</part-name></score-part></part-list>'
        b'<part id="P1"><measure number="1"/></part></score-partwise>'
    )
    response = await client.post(
        "/api/v1/scores/import", files={"file": ("score.musicxml", musicxml, "text/xml")}
    )
    assert response.status_code == 201
    score_id = response.json()["score_id"]
    detail = await client.get(f"/api/v1/scores/{score_id}")
    assert "<score-partwise" in detail.json()["musicxml"]


async def test_an_import_of_broken_musicxml_is_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/scores/import", files={"file": ("score.musicxml", b"<not-xml", "text/xml")}
    )
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


async def test_an_import_of_an_unknown_type_is_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/scores/import", files={"file": ("notes.txt", b"hello", "text/plain")}
    )
    assert response.status_code == 415
