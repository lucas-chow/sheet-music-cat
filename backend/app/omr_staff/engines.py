"""The staff notation engines.

Audiveris, oemer and homr sit behind one interface, so the choice stays
reversible (`PROJECT.md` §4.2). The comparison of the three lives in
`docs/omr-evaluation.md`.
"""

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from app.core.errors import UnsupportedEngineError

#: How long an engine may run for one page.
ENGINE_TIMEOUT_SECONDS = 300


@dataclass(frozen=True)
class EngineSpec:
    """How to run one engine."""

    name: str
    executable: str
    arguments: tuple[str, ...]
    writes_a_file: bool


ENGINES: dict[str, EngineSpec] = {
    "homr": EngineSpec(
        name="homr",
        executable="homr",
        arguments=("--output-format", "musicxml", "--input", "{image}"),
        writes_a_file=False,
    ),
    "oemer": EngineSpec(
        name="oemer",
        executable="oemer",
        arguments=("--output_format", "musicxml", "-i", "{image}"),
        writes_a_file=False,
    ),
    "audiveris": EngineSpec(
        name="audiveris",
        executable="audiveris",
        arguments=("-export", "-output", "{output}", "{image}"),
        writes_a_file=True,
    ),
}


def available_engines() -> list[str]:
    """The engines that are installed on this machine."""
    return [name for name, spec in ENGINES.items() if shutil.which(spec.executable)]


def is_available(engine: str) -> bool:
    """Whether an engine is installed."""
    spec = ENGINES.get(engine)
    return bool(spec and shutil.which(spec.executable))


def recognise(engine: str, image: Path, output_dir: Path) -> str:
    """Recognise one page and return the MusicXML the engine produced."""
    spec = ENGINES.get(engine)
    if spec is None:
        raise UnsupportedEngineError(engine)
    if not is_available(engine):
        raise UnsupportedEngineError(f"{engine} is not installed")
    output_dir.mkdir(parents=True, exist_ok=True)
    arguments = [part.format(image=str(image), output=str(output_dir)) for part in spec.arguments]
    result = subprocess.run(  # noqa: S603
        [spec.executable, *arguments],
        capture_output=True,
        text=True,
        timeout=ENGINE_TIMEOUT_SECONDS,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{engine} failed: {result.stderr.strip()[:200]}")
    if spec.writes_a_file:
        return _read_written_musicxml(output_dir)
    return result.stdout


def _read_written_musicxml(output_dir: Path) -> str:
    """The MusicXML a file-writing engine left behind."""
    candidates = sorted(output_dir.glob("*.mxl")) + sorted(output_dir.glob("*.musicxml"))
    if not candidates:
        raise RuntimeError("the engine wrote no MusicXML")
    return candidates[0].read_text(encoding="utf-8", errors="replace")
