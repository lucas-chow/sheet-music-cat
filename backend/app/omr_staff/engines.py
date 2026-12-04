"""The staff notation engines.

homr and oemer sit behind one interface, so the choice stays reversible
(`PROJECT.md` §4.2). The comparison of the two lives in `docs/omr-evaluation.md`.

Both engines are pure Python and run on ONNX Runtime: no Java virtual machine
is involved. Audiveris was dropped for that reason — it needs a JVM, and the
others do not (`docs/omr-evaluation.md`).
"""

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from app.core.config import settings
from app.core.errors import UnsupportedEngineError
from app.omr_staff import weights

#: How long an engine may run for one page.
ENGINE_TIMEOUT_SECONDS = 300


@dataclass(frozen=True)
class EngineSpec:
    """How to run one engine.

    The engine is a command that reads an image and leaves a MusicXML file
    behind. Where that file lands differs per engine, so the spec says how to
    find it.
    """

    name: str
    executable: str
    arguments: tuple[str, ...]
    #: The engine writes `<image stem>.musicxml` beside the image it read.
    writes_beside_the_image: bool = True


ENGINES: dict[str, EngineSpec] = {
    "homr": EngineSpec(
        name="homr",
        executable="homr",
        # The image is the only argument; the MusicXML is written next to it.
        arguments=("{image}",),
    ),
    "oemer": EngineSpec(
        name="oemer",
        executable="oemer",
        # oemer takes the image and the place to write the result.
        arguments=("{image}", "--output-path", "{output}"),
    ),
}


def available_engines() -> list[str]:
    """The engines that are installed on this machine."""
    return [name for name in ENGINES if executable_of(name)]


def executable_of(engine: str) -> str | None:
    """Where an engine lives, or None when it is not installed."""
    spec = ENGINES.get(engine)
    if spec is None:
        return None
    return shutil.which(spec.executable)


def is_available(engine: str) -> bool:
    """Whether an engine is installed."""
    return executable_of(engine) is not None


def recognise(engine: str, image: Path, output_dir: Path) -> str:
    """Recognise one page and return the MusicXML the engine produced.

    The image is copied into the output folder first, because the engines
    write their result next to the image they read — and the folder the job
    owns is the one that may be written to.
    """
    spec = ENGINES.get(engine)
    if spec is None:
        raise UnsupportedEngineError(engine)
    executable = executable_of(engine)
    if executable is None:
        raise UnsupportedEngineError(f"{engine} is not installed")
    weights.link_weights(settings.model_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    working = output_dir / image.name
    shutil.copy2(image, working)
    arguments = [part.format(image=str(working), output=str(output_dir)) for part in spec.arguments]
    result = subprocess.run(  # noqa: S603
        [executable, *arguments],
        capture_output=True,
        text=True,
        timeout=ENGINE_TIMEOUT_SECONDS,
        check=False,
        cwd=output_dir,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{engine} failed: {_reason_of(result.stderr)}")
    return _read_written_musicxml(output_dir, image.stem)


def _reason_of(stderr: str) -> str:
    """The line that says why the engine gave up.

    The engine narrates what it does and puts the reason at the end, so the
    last lines are the ones that matter.
    """
    lines = [line for line in stderr.strip().splitlines() if line.strip()]
    if not lines:
        return "it wrote nothing"
    reason = lines[-1]
    for line in reversed(lines):
        if "error" in line.lower() or "no " in line.lower():
            reason = line
            break
    return reason.strip()[:300]


def _read_written_musicxml(output_dir: Path, stem: str) -> str:
    """The MusicXML an engine left behind."""
    candidates = [output_dir / f"{stem}.musicxml", output_dir / f"{stem}.mxl"]
    candidates += sorted(output_dir.glob("*.musicxml")) + sorted(output_dir.glob("*.mxl"))
    for candidate in candidates:
        if candidate.exists():
            return candidate.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError("the engine wrote no MusicXML")
