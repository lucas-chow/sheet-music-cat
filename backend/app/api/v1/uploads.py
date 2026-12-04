"""The upload and import routes.

An upload is validated, kept under `data/` and handed to a recognition job;
an import brings a score in as MusicXML or MIDI, without recognition.
"""

from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.jobs import JobOut, job_out
from app.core.errors import ApiError, ErrorCode
from app.core.origin import require_same_origin
from app.core.types import JobStage, JobStatus, Notation
from app.db.session import get_db_session
from app.jobs.recognise import run_recognition
from app.services import scores as service
from app.services import uploads

router = APIRouter(prefix="/scores", tags=["uploads"])

#: The file types an import accepts.
IMPORT_SUFFIXES = {".musicxml", ".xml", ".mid", ".midi"}


@router.post(
    "/upload",
    response_model=JobOut,
    status_code=201,
    dependencies=[Depends(require_same_origin)],
)
async def upload_score(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    notation: Notation = Form(Notation.STAFF),
    session: AsyncSession = Depends(get_db_session),
) -> JobOut:
    """Upload a score and start its recognition."""
    data = await file.read()
    suffix = uploads.validate_upload(file.filename or "", len(data))
    existing = await service.find_score_by_hash(session, uploads.content_hash(data))
    if existing is not None:
        path = uploads.store_upload(existing.id, data, suffix)
        job = await service.create_job(session, existing.id)
        await session.commit()
        background_tasks.add_task(run_recognition, job.id, path, notation)
        return job_out(job)
    score = await service.create_score(
        session,
        notation=notation,
        source_filename=file.filename,
        file_hash=uploads.content_hash(data),
    )
    path = uploads.store_upload(score.id, data, suffix)
    job = await service.create_job(session, score.id)
    await session.commit()
    background_tasks.add_task(run_recognition, job.id, path, notation)
    return job_out(job)


@router.post(
    "/import",
    response_model=JobOut,
    status_code=201,
    dependencies=[Depends(require_same_origin)],
)
async def import_score(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
) -> JobOut:
    """Import a score as MusicXML or MIDI, without recognising anything."""
    data = await file.read()
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in IMPORT_SUFFIXES:
        raise ApiError(
            415,
            "Only MusicXML and MIDI files can be imported",
            ErrorCode.UNSUPPORTED_FILE,
        )
    musicxml = _to_musicxml(data, suffix)
    score = await service.create_score(
        session,
        notation=Notation.STAFF,
        title=file.filename,
        source_filename=file.filename,
        musicxml=musicxml,
        file_hash=uploads.content_hash(data),
    )
    job = await service.create_job(session, score.id)
    job.status = JobStatus.DONE.value
    job.stage = JobStage.SAVE.value
    job.progress = 1.0
    await session.commit()
    return job_out(job)


def _to_musicxml(data: bytes, suffix: str) -> str:
    """Read an imported score into MusicXML."""
    from xml.etree import ElementTree

    if suffix in {".musicxml", ".xml"}:
        text = data.decode("utf-8", errors="replace")
        try:
            ElementTree.fromstring(text)
        except ElementTree.ParseError as error:
            raise ApiError(
                422, f"The MusicXML could not be read: {error}", ErrorCode.VALIDATION_ERROR
            ) from error
        return text
    from music21 import converter

    parsed = converter.parse(data, format="midi")
    return parsed.write("musicxml")
