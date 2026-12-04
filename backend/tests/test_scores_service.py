"""Tests for the score service."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.core.types import Notation, ScoreView
from app.services import scores as service

MUSICXML_WITH_TWO_MEASURES = """<score-partwise version="4.0"><part-list/>
  <part id="P1"><measure number="1"/><measure number="2"/></part></score-partwise>"""

MUSICXML_WITH_THREE_MEASURES = """<score-partwise version="4.0"><part-list/>
  <part id="P1"><measure number="1"/><measure number="2"/><measure number="3"/></part>
</score-partwise>"""


async def test_create_and_fetch_a_score(db_session: AsyncSession) -> None:
    score = await service.create_score(
        db_session, notation=Notation.STAFF, title="Canon", file_hash="abc123"
    )
    await db_session.commit()

    fetched = await service.get_score(db_session, score.id)
    assert fetched.title == "Canon"
    assert fetched.notation == "staff"
    assert fetched.view == "staff"


async def test_fetching_a_missing_score_raises(db_session: AsyncSession) -> None:
    try:
        await service.get_score(db_session, "sco_missing")
    except NotFoundError as error:
        assert error.status_code == 404
        assert error.code == "NOT_FOUND"
    else:
        raise AssertionError("a missing score must raise")


async def test_the_same_file_is_found_by_its_hash(db_session: AsyncSession) -> None:
    await service.create_score(db_session, notation=Notation.STAFF, file_hash="same")
    await db_session.commit()

    found = await service.find_score_by_hash(db_session, "same")
    assert found is not None
    assert await service.find_score_by_hash(db_session, "other") is None


async def test_the_library_lists_newest_first(db_session: AsyncSession) -> None:
    first = await service.create_score(db_session, notation=Notation.STAFF, title="First")
    await db_session.commit()
    second = await service.create_score(db_session, notation=Notation.NUMBERED, title="Second")
    await db_session.commit()

    listed, total = await service.list_scores(db_session, page=1, page_size=10)
    assert total == 2
    assert [score.id for score in listed] == [second.id, first.id]


async def test_the_library_pages(db_session: AsyncSession) -> None:
    for index in range(5):
        await service.create_score(db_session, notation=Notation.STAFF, title=f"Score {index}")
        await db_session.commit()

    listed, total = await service.list_scores(db_session, page=2, page_size=2)
    assert total == 5
    assert len(listed) == 2


async def test_the_measure_count_follows_the_musicxml(db_session: AsyncSession) -> None:
    score = await service.create_score(
        db_session, notation=Notation.STAFF, musicxml=MUSICXML_WITH_TWO_MEASURES
    )
    await db_session.commit()
    assert score.measure_count == 2

    await service.save_musicxml(db_session, score, MUSICXML_WITH_THREE_MEASURES)
    await db_session.commit()
    assert score.measure_count == 3


async def test_view_settings_do_not_touch_the_musicxml(db_session: AsyncSession) -> None:
    score = await service.create_score(db_session, notation=Notation.STAFF, musicxml="<score/>")
    await db_session.commit()

    await service.save_view_settings(
        db_session, score, view=ScoreView.NUMBERED, transposition=-3, target_key="Eb"
    )
    await db_session.commit()

    assert score.view == "numbered"
    assert score.transposition == -3
    assert score.target_key == "Eb"
    assert score.musicxml == "<score/>"


async def test_a_second_recognition_does_not_replace_the_first(db_session: AsyncSession) -> None:
    score = await service.create_score(db_session, notation=Notation.NUMBERED)
    await db_session.commit()

    await service.store_raw_recognition(db_session, score.id, {"notes": [1, 2]})
    await db_session.commit()
    await service.store_raw_recognition(db_session, score.id, {"notes": [3]})
    await db_session.commit()

    latest = await service.get_raw_recognition(db_session, score.id)
    assert latest == {"notes": [3]}


async def test_annotations_are_anchored_to_a_measure_and_a_note(db_session: AsyncSession) -> None:
    score = await service.create_score(db_session, notation=Notation.STAFF)
    await db_session.commit()

    await service.add_annotation(
        db_session,
        score.id,
        measure_id="m12",
        note_id="n_01",
        annotation_type="text",
        content="watch the high note",
        style={"color": "#e53935"},
    )
    await db_session.commit()

    annotations = await service.list_annotations(db_session, score.id)
    assert len(annotations) == 1
    assert annotations[0].measure_id == "m12"
    assert annotations[0].note_id == "n_01"


async def test_replacing_the_lyrics_removes_the_old_ones(db_session: AsyncSession) -> None:
    score = await service.create_score(db_session, notation=Notation.NUMBERED)
    await db_session.commit()

    await service.replace_lyrics(
        db_session, score.id, [{"verse": 1, "text": "one", "note_id": "n_01", "position": 0}]
    )
    await db_session.commit()
    await service.replace_lyrics(
        db_session, score.id, [{"verse": 1, "text": "two", "note_id": "n_02", "position": 0}]
    )
    await db_session.commit()

    lyrics = await service.list_lyrics(db_session, score.id)
    assert [lyric.text for lyric in lyrics] == ["two"]


async def test_a_job_moves_through_its_states(db_session: AsyncSession) -> None:
    job = await service.create_job(db_session)
    await db_session.commit()

    assert job.status == "QUEUED"
    job.status = "RUNNING"
    job.stage = "recognise"
    job.progress = 0.5
    await db_session.commit()

    fetched = await service.get_job(db_session, job.id)
    assert fetched.status == "RUNNING"
    assert fetched.stage == "recognise"
    assert fetched.progress == 0.5
