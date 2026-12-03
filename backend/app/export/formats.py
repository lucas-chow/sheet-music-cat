"""The export formats.

MusicXML and MIDI are written by the application; the PDF and the PNG are
rendered by the Verovio command line tool, the same renderer the staff view
uses (PRJ-MUS-13).
"""

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from app.core.errors import ApiError, ErrorCode

#: How long a renderer may run.
RENDER_TIMEOUT_SECONDS = 120

#: The command line renderer, when it is installed.
VEROVIO_EXECUTABLE = "verovio"


@dataclass(frozen=True)
class ExportFormat:
    """One export format."""

    name: str
    suffix: str
    media_type: str


FORMATS: dict[str, ExportFormat] = {
    "musicxml": ExportFormat("musicxml", ".musicxml", "application/vnd.recordare.musicxml+xml"),
    "midi": ExportFormat("midi", ".mid", "audio/midi"),
    "pdf": ExportFormat("pdf", ".pdf", "application/pdf"),
    "png": ExportFormat("png", ".png", "image/png"),
}


def is_available(formats: list[str]) -> bool:
    """Whether the renderer for the given formats is installed."""
    if any(name in {"pdf", "png"} for name in formats):
        return shutil.which(VEROVIO_EXECUTABLE) is not None
    return True


def export_musicxml(musicxml: str, target: Path) -> Path:
    """Write the corrected MusicXML."""
    target.write_text(musicxml, encoding="utf-8")
    return target


def export_midi(musicxml: str, target: Path) -> Path:
    """Write the score as MIDI."""
    from music21 import converter

    if not musicxml.strip():
        raise ApiError(422, "The score has no music to export yet", ErrorCode.VALIDATION_ERROR)
    parsed = converter.parse(musicxml, format="musicxml")
    parsed.write("midi", fp=str(target))
    return target


def export_rendered(musicxml: str, target: Path, source: Path) -> Path:
    """Render the score with the Verovio command line tool."""
    if shutil.which(VEROVIO_EXECUTABLE) is None:
        raise ApiError(
            424,
            f"{VEROVIO_EXECUTABLE} is not installed, so the score cannot be rendered",
            ErrorCode.UNSUPPORTED_ENGINE,
        )
    source.write_text(musicxml, encoding="utf-8")
    result = subprocess.run(  # noqa: S603
        [VEROVIO_EXECUTABLE, "-o", str(target), str(source)],
        capture_output=True,
        text=True,
        timeout=RENDER_TIMEOUT_SECONDS,
        check=False,
    )
    if result.returncode != 0 or not target.exists():
        raise ApiError(
            424,
            f"the renderer failed: {result.stderr.strip()[:200]}",
            ErrorCode.UNSUPPORTED_ENGINE,
        )
    return target
