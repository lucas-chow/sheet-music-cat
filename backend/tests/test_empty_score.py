"""Tests for a score that holds no music yet.

A score is created before the recognition has run, so its MusicXML can be
empty. Every route the score page calls must answer that state, not fail.
"""

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.types import Notation
from app.services import scores as service


async def _an_empty_score(db_session: AsyncSession) -> str:
    """A score whose recognition has not run yet."""
    score = await service.create_score(db_session, notation=Notation.STAFF, title="Blank")
    await db_session.commit()
    return score.id


async def test_the_numbered_notation_of_an_empty_score_is_empty(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.get(f"/api/v1/scores/{score_id}/numbered")
    assert response.status_code == 200
    body = response.json()
    assert body["measures"] == []
    assert body["time_signature"] == "4/4"


async def test_the_score_itself_is_still_readable(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.get(f"/api/v1/scores/{score_id}")
    assert response.status_code == 200
    assert response.json()["musicxml"] == ""


async def test_transposing_an_empty_score_leaves_it_alone(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.post(f"/api/v1/scores/{score_id}/transpose", json={"transposition": 2})
    assert response.status_code == 200
    assert response.json()["musicxml"] == ""


async def test_setting_the_key_of_an_empty_score_leaves_it_alone(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.post(f"/api/v1/scores/{score_id}/key", json={"fifths": 3})
    assert response.status_code == 200
    assert response.json()["musicxml"] == ""


async def test_the_range_of_an_empty_score_is_the_middle_of_the_piano(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.get(f"/api/v1/scores/{score_id}/range-suggestion")
    assert response.status_code == 200
    assert response.json()["current_lowest"] == 60


async def test_exporting_an_empty_score_as_midi_says_so(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    score_id = await _an_empty_score(db_session)
    response = await client.post(f"/api/v1/scores/{score_id}/export", json={"format": "midi"})
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
