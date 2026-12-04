"""The export service.

An export is written under `data/exports` with a generated name, and served
from there (DEV-SEC-10).
"""

from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.core.errors import ApiError, ErrorCode
from app.export.formats import FORMATS, export_midi, export_musicxml, export_rendered


def export_score(score_id: str, musicxml: str, export_format: str) -> Path:
    """Write one export of a score, and return its path."""
    known = FORMATS.get(export_format)
    if known is None:
        raise ApiError(
            422,
            f"{export_format} is not an export format; use one of {sorted(FORMATS)}",
            ErrorCode.VALIDATION_ERROR,
        )
    target_dir = settings.data_dir / "exports" / score_id
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{uuid4().hex}{known.suffix}"
    source = target_dir / f"{uuid4().hex}.musicxml"
    if export_format == "musicxml":
        export_musicxml(musicxml, target)
    elif export_format == "midi":
        export_midi(musicxml, target)
    else:
        export_rendered(musicxml, target, source)
    source.unlink(missing_ok=True)
    return target


def media_type_of(export_format: str) -> str:
    """The media type of an export."""
    known = FORMATS.get(export_format)
    return known.media_type if known else "application/octet-stream"
