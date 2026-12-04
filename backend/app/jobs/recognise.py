"""The recognition pipeline, run as a job.

The stages are the ones of `PROJECT.md` §4: ingest, recognise, assemble,
validate, save. Each stage records itself on the job, so the browser can
follow the run (DEV-JOB-06).
"""

import asyncio
import logging
from pathlib import Path
from xml.etree import ElementTree

from app.convert.note_ids import with_note_ids
from app.convert.numbered import NumberedScore, numbered_to_musicxml
from app.core.config import settings
from app.core.errors import RecognitionError
from app.core.types import JobStage, JobStatus, Notation
from app.db.session import session_factory
from app.grammar.checks import check_score
from app.ingest.pipeline import prepare_score
from app.omr_numbered.assemble import assemble
from app.omr_numbered.detect import OnnxDetector
from app.omr_staff import engines
from app.services import scores as service

logger = logging.getLogger(__name__)

#: The model that finds the numbered-notation symbols.
DETECTOR_MODEL_NAME = "numbered_detector.onnx"


async def run_recognition(job_id: str, source_path: Path, notation: Notation) -> None:
    """Run one recognition job from end to end."""
    work_dir = settings.data_dir / "work" / job_id
    try:
        async with session_factory() as session:
            job = await service.get_job(session, job_id)
            job.status = JobStatus.RUNNING.value
            job.stage = JobStage.INGEST.value
            await session.commit()

            prepared = await asyncio.to_thread(prepare_score, source_path, work_dir)
            await _record_pages(session, job, prepared)
            await _record(session, job, stage=JobStage.RECOGNISE, progress=0.3)

            # The recognition runs an engine in a subprocess, which takes
            # minutes; it is given a thread of its own so the server keeps
            # answering while it works.
            musicxml, raw = await asyncio.to_thread(_recognise, prepared, notation, work_dir)
            await _record(session, job, stage=JobStage.ASSEMBLE, progress=0.7)

            issues = await asyncio.to_thread(check_score, musicxml)
            await _record(session, job, stage=JobStage.VALIDATE, progress=0.85)

            if job.score_id:
                await service.save_musicxml(
                    session, await service.get_score(session, job.score_id), musicxml
                )
                await service.store_raw_recognition(
                    session,
                    job.score_id,
                    {
                        **raw,
                        "warnings": [
                            {
                                "kind": issue.kind,
                                "measure": issue.measure,
                                "detail": issue.detail,
                            }
                            for issue in issues
                        ],
                    },
                )
            job.status = JobStatus.DONE.value
            job.stage = JobStage.SAVE.value
            job.progress = 1.0
            await session.commit()
            logger.info("recognition finished: job_id=%s", job_id)
    except Exception as error:  # noqa: BLE001 - the job records the failure
        logger.exception("recognition failed: job_id=%s", job_id)
        await _fail(job_id, str(error))


async def _record_pages(session, job, prepared) -> None:
    """Remember the pages that were prepared, for the correction interface."""
    if not job.score_id:
        return
    from uuid import uuid4

    from app.db.models import ScoreFile

    for page in prepared.pages:
        session.add(
            ScoreFile(
                id=f"file_{uuid4().hex[:12]}",
                score_id=job.score_id,
                kind="preprocessed",
                path=str(page.path.relative_to(settings.data_dir)),
                page_number=page.index,
                width=page.width,
                height=page.height,
            )
        )
    await session.commit()


async def _record(session, job, *, stage: JobStage, progress: float) -> None:
    """Write a stage onto the job."""
    job.stage = stage.value
    job.progress = progress
    await session.commit()


async def _fail(job_id: str, detail: str) -> None:
    """Mark a job as failed."""
    async with session_factory() as session:
        job = await service.get_job(session, job_id)
        job.status = JobStatus.FAILED.value
        job.error_detail = detail[:500]
        await session.commit()


def _recognise(prepared, notation: Notation, work_dir: Path) -> tuple[str, dict]:
    """Recognise the pages of a prepared score."""
    if notation is Notation.STAFF:
        return _recognise_staff(prepared, work_dir)
    return _recognise_numbered(prepared, work_dir)


def _recognise_staff(prepared, work_dir: Path) -> tuple[str, dict]:
    """Run the staff engine over every page."""
    engine = settings.omr_engine
    parts: list[str] = []
    for page in prepared.pages:
        musicxml = engines.recognise(engine, page.path, work_dir / "omr")
        parts.append(musicxml)
    # The engine writes the music, not the bookkeeping: the notes get their
    # ids here, so the annotations and the lyrics can bind to them.
    return with_note_ids(_join_parts(parts)), {}


def _recognise_numbered(prepared, work_dir: Path) -> tuple[str, dict]:
    """Find the symbols on every page and assemble them.

    The local detector comes first; when its model is not there, the Vision LLM
    fallback reads the page as text — if it is switched on.
    """
    model = settings.model_dir / DETECTOR_MODEL_NAME
    if model.exists():
        return _recognise_with_detector(prepared, model)
    return _recognise_with_vision_llm(prepared)


def _recognise_with_detector(prepared, model: Path) -> tuple[str, dict]:
    """The local detector, over every page."""
    detector = OnnxDetector(model)
    score = NumberedScore()
    raw_notes: list[dict] = []
    for page in prepared.pages:
        symbols = detector.detect(page.path)
        for measure in assemble(symbols, start_index=len(score.measures) + 1):
            score.measures.append(measure)
        for symbol in symbols:
            if symbol.kind == "digit":
                raw_notes.append(
                    {
                        "id": f"n_{symbol.x:05d}_{symbol.y:05d}",
                        "bbox": list(symbol.bbox),
                        "confidence": symbol.confidence,
                    }
                )
    return numbered_to_musicxml(score), {"notes": raw_notes}


def _recognise_with_vision_llm(prepared) -> tuple[str, dict]:
    """The Vision LLM fallback: the page as text, then the DSL."""
    from app.clients.vision_llm import VisionLlm
    from app.convert.dsl import parse_dsl

    client = VisionLlm()
    if not client.is_enabled:
        raise RecognitionError(
            "Neither the numbered-notation detector nor the Vision LLM fallback is available",
            stage="recognise",
        )
    score = NumberedScore()
    raw_notes: list[dict] = []
    for page in prepared.pages:
        text = client.read_page(page.path)
        parsed = parse_dsl(text)
        score.fifths = parsed.fifths
        score.time_signature = parsed.time_signature
        for measure in parsed.measures:
            measure.index = len(score.measures) + 1
            score.measures.append(measure)
        raw_notes.append({"page": page.index, "text": text})
    return numbered_to_musicxml(score), {"notes": raw_notes}


def _join_parts(parts: list[str]) -> str:
    """Put the pages of a staff score into one document."""
    if not parts:
        return ""
    root = ElementTree.fromstring(parts[0])
    for part in parts[1:]:
        other = ElementTree.fromstring(part)
        for measure in other.findall(".//measure"):
            target = root.find(".//part")
            if target is not None:
                target.append(measure)
    return ElementTree.tostring(root, encoding="unicode")
