"""The score service — the rules about scores, without HTTP (DEV-STRUCT-01)."""

import hashlib
import json
from pathlib import Path
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.core.types import JobStatus, Notation, ScoreView
from app.db.models import (
    Annotation,
    Lyric,
    RawRecognition,
    RecognitionJob,
    Score,
    ScoreFile,
)

SCORE_ID_PREFIX = "sco_"
JOB_ID_PREFIX = "job_"
ANNOTATION_ID_PREFIX = "ann_"


def new_score_id() -> str:
    """A new score id (the glossary's identifier patterns)."""
    return f"{SCORE_ID_PREFIX}{uuid4().hex}"


def new_job_id() -> str:
    """A new job id."""
    return f"{JOB_ID_PREFIX}{uuid4().hex}"


def new_annotation_id() -> str:
    """A new annotation id."""
    return f"{ANNOTATION_ID_PREFIX}{uuid4().hex[:8]}"


def content_hash(data: bytes) -> str:
    """The hash of an uploaded file, used to recognise the same score twice."""
    return hashlib.sha256(data).hexdigest()


async def create_score(
    session: AsyncSession,
    *,
    notation: Notation,
    title: str | None = None,
    musicxml: str = "",
    source_filename: str | None = None,
    file_hash: str | None = None,
    instrument: str = "piano",
) -> Score:
    """Store a new score."""
    score = Score(
        id=new_score_id(),
        title=title,
        notation=notation.value,
        musicxml=musicxml,
        measure_count=count_measures(musicxml),
        source_filename=source_filename,
        content_hash=file_hash,
        view=ScoreView.STAFF.value,
    )
    session.add(score)
    await session.flush()
    return score


async def get_score(session: AsyncSession, score_id: str) -> Score:
    """Fetch one score, or raise `NotFoundError`."""
    score = await session.get(Score, score_id)
    if score is None:
        raise NotFoundError(f"Score not found: {score_id}")
    return score


async def find_score_by_hash(session: AsyncSession, file_hash: str) -> Score | None:
    """Find a score already imported from the same file."""
    result = await session.execute(select(Score).where(Score.content_hash == file_hash))
    return result.scalars().first()


async def list_scores(
    session: AsyncSession, *, page: int, page_size: int
) -> tuple[list[Score], int]:
    """One page of the score library, newest first (DEV-API-15)."""
    total_result = await session.execute(select(func.count()).select_from(Score))
    total = total_result.scalar_one()
    result = await session.execute(
        select(Score)
        .order_by(Score.created_at.desc(), Score.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.scalars().all()), total


async def save_musicxml(session: AsyncSession, score: Score, musicxml: str) -> None:
    """Save the corrected MusicXML (the second layer of PRJ-MUS-06)."""
    score.musicxml = musicxml
    score.measure_count = count_measures(musicxml)
    await session.flush()


async def save_title(session: AsyncSession, score: Score, title: str) -> None:
    """Give the score the name the user wants.

    An empty name is the score's id again, so the library never shows a
    blank row.
    """
    score.title = title.strip() or None
    await session.flush()


def count_measures(musicxml: str) -> int:
    """How many measures a score holds."""
    from xml.etree import ElementTree

    if not musicxml:
        return 0
    try:
        root = ElementTree.fromstring(musicxml)
    except ElementTree.ParseError:
        return 0
    return len(root.findall(".//measure"))


async def save_view_settings(
    session: AsyncSession,
    score: Score,
    *,
    view: ScoreView | None = None,
    transposition: int | None = None,
    target_key: str | None = None,
    accidental_preference: str | None = None,
) -> None:
    """Save the display settings (the third layer of PRJ-MUS-06)."""
    if view is not None:
        score.view = view.value
    if transposition is not None:
        score.transposition = transposition
    if target_key is not None:
        score.target_key = target_key
    if accidental_preference is not None:
        score.accidental_preference = accidental_preference
    await session.flush()


async def store_raw_recognition(session: AsyncSession, score_id: str, payload: dict) -> None:
    """Store the raw OCR result; a later run adds a new row, it never replaces one."""
    record = RawRecognition(
        id=f"raw_{uuid4().hex[:12]}",
        score_id=score_id,
        payload=json.dumps(payload, ensure_ascii=False),
    )
    session.add(record)
    await session.flush()


async def get_page(session: AsyncSession, score_id: str, page_number: int) -> ScoreFile:
    """One prepared page of a score."""
    result = await session.execute(
        select(ScoreFile).where(
            ScoreFile.score_id == score_id,
            ScoreFile.kind == "preprocessed",
            ScoreFile.page_number == page_number,
        )
    )
    page = result.scalars().first()
    if page is None:
        raise NotFoundError(f"No page {page_number} in this score")
    return page


async def count_pages(session: AsyncSession, score_id: str) -> int:
    """How many pages a score has."""
    result = await session.execute(
        select(func.count())
        .select_from(ScoreFile)
        .where(ScoreFile.score_id == score_id, ScoreFile.kind == "preprocessed")
    )
    return result.scalar_one()


async def get_raw_recognition(session: AsyncSession, score_id: str) -> dict | None:
    """The most recent raw OCR result for a score."""
    result = await session.execute(
        select(RawRecognition)
        .where(RawRecognition.score_id == score_id)
        .order_by(RawRecognition.created_at.desc())
        .limit(1)
    )
    record = result.scalars().first()
    if record is None:
        return None
    return json.loads(record.payload)


async def get_source(session: AsyncSession, score: Score) -> Path:
    """The file the score was uploaded from.

    The folder is looked at rather than the name worked out, because the
    same score may have been uploaded again under a different name — and the
    file that is there is the one the user uploaded last.

    A score that was imported rather than uploaded has no source file, and
    neither has one whose upload has been cleaned away.
    """
    from app.core.config import settings

    folder = settings.data_dir / "uploads" / score.id
    if not score.source_filename or not folder.is_dir():
        raise NotFoundError("This score was not uploaded from a file")
    uploads = sorted(folder.glob("source.*"))
    if not uploads:
        raise NotFoundError("The file this score was uploaded from is not there any more")
    return uploads[0]


async def create_job(session: AsyncSession, score_id: str | None = None) -> RecognitionJob:
    """Create a recognition job."""
    job = RecognitionJob(id=new_job_id(), score_id=score_id, status=JobStatus.QUEUED.value)
    session.add(job)
    await session.flush()
    return job


async def get_job(session: AsyncSession, job_id: str) -> RecognitionJob:
    """Fetch one job, or raise `NotFoundError`."""
    job = await session.get(RecognitionJob, job_id)
    if job is None:
        raise NotFoundError(f"Job not found: {job_id}")
    return job


async def list_annotations(session: AsyncSession, score_id: str) -> list[Annotation]:
    """Every annotation of a score, in creation order."""
    result = await session.execute(
        select(Annotation).where(Annotation.score_id == score_id).order_by(Annotation.created_at)
    )
    return list(result.scalars().all())


async def add_annotation(
    session: AsyncSession,
    score_id: str,
    *,
    measure_id: str,
    note_id: str | None,
    annotation_type: str,
    content: str = "",
    style: dict | None = None,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
) -> Annotation:
    """Add an annotation anchored to a measure and a note."""
    annotation = Annotation(
        id=new_annotation_id(),
        score_id=score_id,
        measure_id=measure_id,
        note_id=note_id,
        type=annotation_type,
        content=content,
        style=json.dumps(style) if style else None,
        offset_x=offset_x,
        offset_y=offset_y,
    )
    session.add(annotation)
    await session.flush()
    return annotation


async def delete_annotation(session: AsyncSession, annotation_id: str) -> None:
    """Delete one annotation."""
    annotation = await session.get(Annotation, annotation_id)
    if annotation is None:
        raise NotFoundError(f"Annotation not found: {annotation_id}")
    await session.delete(annotation)


async def list_lyrics(session: AsyncSession, score_id: str) -> list[Lyric]:
    """Every lyric line of a score, verse by verse."""
    result = await session.execute(
        select(Lyric).where(Lyric.score_id == score_id).order_by(Lyric.verse, Lyric.position)
    )
    return list(result.scalars().all())


async def replace_lyrics(session: AsyncSession, score_id: str, lines: list[dict]) -> list[Lyric]:
    """Replace the lyrics of a score with the given lines."""
    existing = await list_lyrics(session, score_id)
    for lyric in existing:
        await session.delete(lyric)
    await session.flush()
    created: list[Lyric] = []
    for line in lines:
        lyric = Lyric(
            id=f"lyr_{uuid4().hex[:12]}",
            score_id=score_id,
            verse=int(line.get("verse", 1)),
            note_id=line.get("note_id"),
            text=line.get("text", ""),
            position=int(line.get("position", 0)),
        )
        session.add(lyric)
        created.append(lyric)
    await session.flush()
    return created
