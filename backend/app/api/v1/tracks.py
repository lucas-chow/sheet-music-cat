"""The background track routes.

A background track is the accompaniment a score is practised against: an
mp3 uploaded beside the score and played at the same time as it.
"""

from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import NotFoundError
from app.core.origin import require_same_origin
from app.db.session import get_db_session
from app.services import background as service
from app.services import scores as score_service

router = APIRouter(prefix="/scores", tags=["tracks"])


class TrackOut(BaseModel):
    """The background track of a score."""

    score_id: str
    filename: str
    content_type: str
    size_bytes: int


@router.post(
    "/{score_id}/track",
    response_model=TrackOut,
    status_code=201,
    dependencies=[Depends(require_same_origin)],
)
async def upload_track(
    score_id: str,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
) -> TrackOut:
    """Upload the background track of a score, replacing the one it had."""
    score = await score_service.get_score(session, score_id)
    data = await file.read()
    suffix = service.validate_track(file.filename or "", len(data))
    track = await service.replace_track(session, score, data, suffix, file.filename or "")
    return TrackOut(
        score_id=score.id,
        filename=track.filename or file.filename or track.path,
        content_type=service.MEDIA_TYPES.get(suffix, "application/octet-stream"),
        size_bytes=len(data),
    )


@router.get("/{score_id}/track", response_model=TrackOut)
async def get_track(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> TrackOut:
    """What is known about the background track of a score."""
    track = await service.get_track(session, score_id)
    suffix = Path(track.path).suffix.lower()
    path = settings.data_dir / track.path
    return TrackOut(
        score_id=score_id,
        filename=track.filename or Path(track.path).name,
        content_type=service.MEDIA_TYPES.get(suffix, "application/octet-stream"),
        size_bytes=path.stat().st_size if path.exists() else 0,
    )


@router.get("/{score_id}/track/audio")
async def get_track_audio(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> FileResponse:
    """The background track of a score, as a stream."""
    track = await service.get_track(session, score_id)
    path = settings.data_dir / track.path
    if not path.exists():
        raise NotFoundError("The background track is not there any more")
    suffix = path.suffix.lower()
    return FileResponse(
        path,
        media_type=service.MEDIA_TYPES.get(suffix, "application/octet-stream"),
    )


@router.delete(
    "/{score_id}/track",
    status_code=204,
    dependencies=[Depends(require_same_origin)],
)
async def delete_track(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """Remove the background track of a score."""
    await service.delete_track(session, score_id)
