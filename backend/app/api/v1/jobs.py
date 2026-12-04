"""The job routes.

A job is a recognition run; the browser polls it (DEV-JOB-07).
"""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, field_serializer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.format import to_utc_iso
from app.db.session import get_db_session
from app.services import scores as service

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobOut(BaseModel):
    """The state of a recognition run."""

    id: str
    score_id: str | None
    status: Literal["QUEUED", "RUNNING", "DONE", "FAILED", "CANCELLED"]
    stage: str | None
    progress: float
    error_detail: str | None
    created_at: datetime
    updated_at: datetime

    @field_serializer("created_at", "updated_at")
    def _utc(self, value: datetime) -> str:
        return to_utc_iso(value)


def job_out(job) -> JobOut:
    """The DTO of a job."""
    return JobOut(
        id=job.id,
        score_id=job.score_id,
        status=job.status,
        stage=job.stage,
        progress=job.progress,
        error_detail=job.error_detail,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.get("/{job_id}", response_model=JobOut)
async def get_job(
    job_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> JobOut:
    """The progress of one recognition run."""
    job = await service.get_job(session, job_id)
    return job_out(job)
