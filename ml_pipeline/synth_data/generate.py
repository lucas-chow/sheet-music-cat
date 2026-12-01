"""Generating synthetic numbered-notation pages.

The generator writes the source of a score, renders it, and keeps the source
as the label — the ground truth is what went in, never a re-read of the
rendered image (DEV-ML-02).
"""

import json
import random
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

#: The scales the generator draws from.
DEGREES = [1, 2, 3, 4, 5, 6, 7]

#: The durations a note may have, in quarter notes.
DURATIONS = [1, 0.5, 0.25]


@dataclass(frozen=True)
class Symbol:
    """One labelled symbol."""

    kind: str
    text: str
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class Sample:
    """One synthetic page, with its label."""

    name: str
    key: str
    time_signature: str
    measures: list[str]
    symbols: list[Symbol]

    def label(self) -> dict:
        """The label of the sample, in the detector's format."""
        return {
            "name": self.name,
            "key": self.key,
            "time_signature": self.time_signature,
            "measures": self.measures,
            "symbols": [asdict(symbol) for symbol in self.symbols],
        }


def build_sample(index: int, seed: int) -> Sample:
    """Build one page of random but plausible numbered notation."""
    generator = random.Random(seed)
    key = generator.choice(["1=C", "1=D", "1=E", "1=F", "1=G", "1=A", "1=Bb"])
    time_signature = generator.choice(["4/4", "2/4", "3/4", "6/8"])
    beats = int(time_signature.split("/")[0])
    measures: list[str] = []
    symbols: list[Symbol] = []
    x = 0.0
    for _ in range(4):
        measure, measure_symbols, x = _build_measure(generator, beats, x)
        measures.append(measure)
        symbols.extend(measure_symbols)
        symbols.append(Symbol(kind="barline", text="|", x=x, y=90.0, width=3.0, height=60.0))
        x += 20.0
    return Sample(
        name=f"sample_{index:05d}",
        key=key,
        time_signature=time_signature,
        measures=measures,
        symbols=symbols,
    )


def _build_measure(
    generator: random.Random, beats: int, x: float
) -> tuple[str, list[Symbol], float]:
    """Build one measure of notation, and return where it ends."""
    notes: list[str] = []
    symbols: list[Symbol] = []
    for _ in range(beats):
        degree = generator.choice(DEGREES)
        duration = generator.choice(DURATIONS)
        text = str(degree)
        if duration == 0.5:
            text += "_"
        elif duration == 0.25:
            text += "__"
        notes.append(text)
        symbols.append(Symbol(kind="digit", text=text, x=x, y=100.0, width=20.0, height=30.0))
        x += 28.0
    return " ".join(notes), symbols, x


def write_dataset(target: Path, count: int, seed: int = 0) -> list[Path]:
    """Write the dataset: the labels, the sources, and the rendered pages."""
    target.mkdir(parents=True, exist_ok=True)
    labels = target / "labels"
    sources = target / "sources"
    labels.mkdir(exist_ok=True)
    sources.mkdir(exist_ok=True)
    written: list[Path] = []
    for index in range(count):
        sample = build_sample(index, seed + index)
        label_path = labels / f"{sample.name}.json"
        label_path.write_text(json.dumps(sample.label(), indent=2))
        written.append(label_path)
        source_path = sources / f"{sample.name}.jianpu"
        source_path.write_text(_source_of(sample))
    return written


def _source_of(sample: Sample) -> str:
    """The source text of a sample — what the renderer is given."""
    lines = [f"{sample.key} {sample.time_signature}"]
    lines.extend(f"| {measure} |" for measure in sample.measures)
    return "\n".join(lines) + "\n"


def render(source: Path, target: Path) -> bool:
    """Render a source with the LilyPond numbered-notation preprocessor.

    The tool is not part of the repository; the function says so when it is
    missing rather than writing an empty page.
    """
    import shutil

    executable = shutil.which("jianpu-ly")
    if executable is None:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(  # noqa: S603
        [executable, "-o", str(target), str(source)],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0 and target.exists()
