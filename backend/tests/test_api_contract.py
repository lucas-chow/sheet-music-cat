"""Tests for the API routes."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.types import Notation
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
async def a_score(db_session: AsyncSession) -> str:
    """One score in the library."""
    score = await service.create_score(
        db_session,
        notation=Notation.STAFF,
        title="Canon",
        musicxml=MUSICXML,
    )
    await db_session.commit()
    return score.id


async def test_the_library_starts_empty(client: AsyncClient) -> None:
    response = await client.get("/api/v1/scores")
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["page"] == 1


async def test_the_library_lists_the_scores(client: AsyncClient, a_score: str) -> None:
    body = (await client.get("/api/v1/scores")).json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == a_score
    assert body["items"][0]["title"] == "Canon"
    assert body["items"][0]["notation"] == "staff"


async def test_the_timestamps_are_utc_with_a_z(client: AsyncClient, a_score: str) -> None:
    body = (await client.get("/api/v1/scores")).json()
    assert body["items"][0]["created_at"].endswith("Z")


async def test_the_library_rejects_a_bad_page(client: AsyncClient) -> None:
    response = await client.get("/api/v1/scores?page=0")
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


async def test_a_missing_score_is_a_404_with_a_code(client: AsyncClient) -> None:
    response = await client.get("/api/v1/scores/sco_missing")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


async def test_a_missing_job_is_a_404_with_a_code(client: AsyncClient) -> None:
    response = await client.get("/api/v1/jobs/job_missing")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


async def test_one_score_carries_its_musicxml(client: AsyncClient, a_score: str) -> None:
    body = (await client.get(f"/api/v1/scores/{a_score}")).json()
    assert "<step>C</step>" in body["musicxml"]


async def test_the_corrected_musicxml_is_saved(client: AsyncClient, a_score: str) -> None:
    response = await client.put(f"/api/v1/scores/{a_score}", json={"musicxml": "<score-partwise/>"})
    assert response.status_code == 200
    body = (await client.get(f"/api/v1/scores/{a_score}")).json()
    assert body["musicxml"] == "<score-partwise/>"


async def test_the_display_settings_are_saved(client: AsyncClient, a_score: str) -> None:
    response = await client.put(
        f"/api/v1/scores/{a_score}/view",
        json={"view": "numbered", "transposition": -3, "target_key": "Eb"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["view"] == "numbered"
    assert body["transposition"] == -3
    assert body["target_key"] == "Eb"


async def test_a_transposition_moves_the_score(client: AsyncClient, a_score: str) -> None:
    response = await client.post(f"/api/v1/scores/{a_score}/transpose", json={"transposition": 2})
    assert response.status_code == 200
    body = response.json()
    assert "<step>D</step>" in body["musicxml"]
    assert body["transposition"] == 2


async def test_the_raw_recognition_result_is_empty_at_first(
    client: AsyncClient, a_score: str
) -> None:
    body = (await client.get(f"/api/v1/scores/{a_score}/ocr")).json()
    assert body["notes"] == []
    assert body["score_id"] == a_score


async def test_an_annotation_is_added_and_listed(client: AsyncClient, a_score: str) -> None:
    response = await client.post(
        f"/api/v1/scores/{a_score}/annotations",
        json={"measure_id": "m12", "note_id": "n_01", "type": "text", "content": "watch"},
    )
    assert response.status_code == 201
    listed = (await client.get(f"/api/v1/scores/{a_score}/annotations")).json()
    assert len(listed) == 1
    assert listed[0]["measure_id"] == "m12"
    assert listed[0]["note_id"] == "n_01"


async def test_an_annotation_is_deleted(client: AsyncClient, a_score: str) -> None:
    created = await client.post(
        f"/api/v1/scores/{a_score}/annotations",
        json={"measure_id": "m12", "type": "text", "content": "watch"},
    )
    annotation_id = created.json()["id"]
    response = await client.delete(f"/api/v1/scores/{a_score}/annotations/{annotation_id}")
    assert response.status_code == 204
    listed = (await client.get(f"/api/v1/scores/{a_score}/annotations")).json()
    assert listed == []


async def test_the_lyrics_are_replaced(client: AsyncClient, a_score: str) -> None:
    response = await client.put(
        f"/api/v1/scores/{a_score}/lyrics",
        json={"lines": [{"verse": 1, "text": "one", "note_id": "n_01", "position": 0}]},
    )
    assert response.status_code == 200
    body = (await client.get(f"/api/v1/scores/{a_score}/lyrics")).json()
    assert body[0]["text"] == "one"


async def test_the_range_suggestion_names_the_instrument(client: AsyncClient, a_score: str) -> None:
    response = await client.get(f"/api/v1/scores/{a_score}/range-suggestion?instrument=flute")
    assert response.status_code == 200
    assert response.json()["instrument"] == "Flute"


async def test_every_route_is_versioned(client: AsyncClient) -> None:
    spec = (await client.get("/openapi.json")).json()
    for path in spec["paths"]:
        assert path.startswith("/api/v1/") or path == "/healthz", path


async def test_the_openapi_spec_names_the_models(client: AsyncClient) -> None:
    spec = (await client.get("/openapi.json")).json()
    assert "ScoreOut" in spec["components"]["schemas"]
    assert "Page_ScoreOut_" in spec["components"]["schemas"]


async def test_the_health_probe_is_not_versioned(client: AsyncClient) -> None:
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
