"""The background track of a score.

A background track is the accompaniment the user practises against: an mp3
of the song, kept beside the score so the two play together. It is a file
under `data/`, never a row of bytes in the database (DEV-STOR-14).
"""

from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import ApiError, ErrorCode, NotFoundError
from app.db.models import Score, ScoreFile

#: The kind a background track is filed under.
KIND = "background"

#: The file types a background track may have.
ALLOWED_SUFFIXES = {".mp3", ".m4a", ".wav", ".ogg"}

#: The media type each suffix is served as.
MEDIA_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
}


def validate_track(filename: str, size: int) -> Path:
    """Check a background track and return the suffix it is kept under."""
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        allowed = ", ".join(sorted(ALLOWED_SUFFIXES))
        raise ApiError(
            415,
            f"Only {allowed} background tracks are accepted, not {suffix or 'that file'}",
            ErrorCode.UNSUPPORTED_FILE,
        )
    if size > settings.max_upload_mb * 1024 * 1024:
        raise ApiError(
            413,
            f"The track is larger than the {settings.max_upload_mb} MB limit",
            ErrorCode.FILE_TOO_LARGE,
        )
    return suffix


def store_track(score_id: str, data: bytes, suffix: Path) -> Path:
    """Keep a background track under `data/`, and return its path."""
    target = settings.data_dir / "tracks" / score_id
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"background{suffix}"
    path.write_bytes(data)
    return path


async def find_track(session: AsyncSession, score_id: str) -> ScoreFile | None:
    """The background track of a score, if it has one."""
    result = await session.execute(
        select(ScoreFile).where(
            ScoreFile.score_id == score_id,
            ScoreFile.kind == KIND,
        )
    )
    return result.scalars().first()


async def get_track(session: AsyncSession, score_id: str) -> ScoreFile:
    """The background track of a score."""
    track = await find_track(session, score_id)
    if track is None:
        raise NotFoundError("This score has no background track")
    return track


async def replace_track(
    session: AsyncSession, score: Score, data: bytes, suffix: Path, filename: str
) -> ScoreFile:
    """Store a background track, replacing the one the score had."""
    path = store_track(score.id, data, suffix)
    existing = await find_track(session, score.id)
    if existing is not None:
        await session.delete(existing)
        await session.flush()
    track = ScoreFile(
        id=f"file_{uuid4().hex[:12]}",
        score_id=score.id,
        kind=KIND,
        path=str(path.relative_to(settings.data_dir)),
        filename=filename[:255] or None,
    )
    session.add(track)
    await session.flush()
    return track


async def delete_track(session: AsyncSession, score_id: str) -> None:
    """Remove the background track of a score."""
    track = await find_track(session, score_id)
    if track is None:
        raise NotFoundError("This score has no background track")
    path = settings.data_dir / track.path
    if path.exists():
        path.unlink()
    await session.delete(track)
    await session.flush()
