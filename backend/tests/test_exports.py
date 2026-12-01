"""Tests for the export service and the export route."""

from pathlib import Path

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import ApiError
from app.core.types import Notation
from app.export.formats import FORMATS
from app.services import exports
from app.services import scores as service

MUSICXML = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>4</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
      </attributes>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""


@pytest.fixture
def export_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Keep the exports out of the developer's data folder."""
    data_dir = tmp_path / "data"
    monkeypatch.setattr(settings, "data_dir", data_dir)
    return data_dir


def test_the_formats_are_the_four_the_specification_names() -> None:
    assert set(FORMATS) == {"musicxml", "midi", "pdf", "png"}


def test_a_musicxml_export_writes_the_score(export_dir: Path) -> None:
    path = exports.export_score("sco_1", MUSICXML, "musicxml")
    assert path.exists()
    assert "<step>C</step>" in path.read_text()


def test_a_midi_export_writes_a_file(export_dir: Path) -> None:
    path = exports.export_score("sco_1", MUSICXML, "midi")
    assert path.exists()
    assert path.stat().st_size > 0


def test_an_unknown_format_is_rejected(export_dir: Path) -> None:
    try:
        exports.export_score("sco_1", MUSICXML, "wav")
    except ApiError as error:
        assert error.status_code == 422
        assert error.code == "VALIDATION_ERROR"
    else:
        raise AssertionError("an unknown format must raise")


def test_a_render_without_the_renderer_says_so(export_dir: Path) -> None:
    from app.export import formats

    if formats.shutil.which(formats.VEROVIO_EXECUTABLE):
        pytest.skip("the renderer is installed on this machine")
    try:
        exports.export_score("sco_1", MUSICXML, "png")
    except ApiError as error:
        assert error.status_code == 424
        assert "not installed" in error.detail
    else:
        raise AssertionError("a missing renderer must raise")


def test_the_exports_land_under_the_data_folder(export_dir: Path) -> None:
    path = exports.export_score("sco_1", MUSICXML, "musicxml")
    assert export_dir in path.parents


async def test_the_export_route_sends_the_file(
    client: AsyncClient, db_session: AsyncSession, export_dir: Path
) -> None:
    score = await service.create_score(
        db_session, notation=Notation.STAFF, title="Canon", musicxml=MUSICXML
    )
    await db_session.commit()

    response = await client.post(f"/api/v1/scores/{score.id}/export", json={"format": "musicxml"})
    assert response.status_code == 200
    assert "<step>C</step>" in response.text
    assert "musicxml" in response.headers["content-type"]


async def test_the_export_route_rejects_an_unknown_format(
    client: AsyncClient, db_session: AsyncSession, export_dir: Path
) -> None:
    score = await service.create_score(db_session, notation=Notation.STAFF, musicxml=MUSICXML)
    await db_session.commit()

    response = await client.post(f"/api/v1/scores/{score.id}/export", json={"format": "wav"})
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
