"""Compare a recognised score against the ground truth.

The accuracy numbers of `PROJECT.md` §10.1 come from here: the measure
accuracy and the note accuracy, over a set of samples.
"""

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree


@dataclass
class MeasureResult:
    """How one measure went."""

    number: str
    matched: bool
    notes_expected: int
    notes_matched: int


@dataclass
class DiffResult:
    """How one score went."""

    name: str
    measures: list[MeasureResult] = field(default_factory=list)

    @property
    def measure_accuracy(self) -> float:
        """The share of measures that are entirely right."""
        if not self.measures:
            return 0.0
        matched = sum(1 for measure in self.measures if measure.matched)
        return matched / len(self.measures)

    @property
    def note_accuracy(self) -> float:
        """The share of notes with the right pitch and duration."""
        expected = sum(measure.notes_expected for measure in self.measures)
        if not expected:
            return 0.0
        matched = sum(measure.notes_matched for measure in self.measures)
        return matched / expected


def notes_of(measure: ElementTree.Element) -> list[tuple[str, str, int]]:
    """The notes of a measure: the pitch, the duration and the dots."""
    found: list[tuple[str, str, int]] = []
    divisions = 1
    for element in measure.iter():
        if element.tag == "divisions" and element.text:
            divisions = int(element.text)
    for note in measure.findall("note"):
        pitch = note.find("pitch")
        if pitch is None:
            continue
        step = pitch.findtext("step", "C")
        alter = int(pitch.findtext("alter", "0"))
        octave = int(pitch.findtext("octave", "4"))
        duration = int(note.findtext("duration", "0"))
        dots = len(note.findall("dot"))
        found.append((f"{step}{alter}:{octave}", f"{duration / divisions:g}", dots))
    return found


def compare(expected_xml: str, found_xml: str, name: str = "score") -> DiffResult:
    """Compare two MusicXML documents."""
    expected = ElementTree.fromstring(expected_xml)
    found = ElementTree.fromstring(found_xml)
    expected_measures = expected.findall(".//measure")
    found_measures = found.findall(".//measure")
    result = DiffResult(name=name)
    for index, measure in enumerate(expected_measures):
        number = measure.get("number", str(index + 1))
        expected_notes = notes_of(measure)
        if index >= len(found_measures):
            result.measures.append(MeasureResult(number, False, len(expected_notes), 0))
            continue
        found_notes = notes_of(found_measures[index])
        matched = sum(1 for note in expected_notes if note in found_notes)
        result.measures.append(
            MeasureResult(
                number=number,
                matched=matched == len(expected_notes) and len(expected_notes) > 0,
                notes_expected=len(expected_notes),
                notes_matched=matched,
            )
        )
    return result


def main() -> None:
    """Compare a directory of recognised scores with their ground truth."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=Path, required=True, help="the ground truth directory")
    parser.add_argument("--found", type=Path, required=True, help="the recognised directory")
    parser.add_argument("--json", action="store_true", help="write the report as JSON")
    arguments = parser.parse_args()

    results = []
    for expected_path in sorted(arguments.expected.glob("*.musicxml")):
        found_path = arguments.found / expected_path.name
        if not found_path.exists():
            results.append(DiffResult(name=expected_path.stem))
            continue
        results.append(
            compare(
                expected_path.read_text(encoding="utf-8"),
                found_path.read_text(encoding="utf-8"),
                name=expected_path.stem,
            )
        )

    if arguments.json:
        report = [
            {
                "name": result.name,
                "measure_accuracy": result.measure_accuracy,
                "note_accuracy": result.note_accuracy,
            }
            for result in results
        ]
        print(json.dumps(report, indent=2))
        return

    for result in results:
        print(
            f"{result.name:30} measures {result.measure_accuracy:6.1%}   "
            f"notes {result.note_accuracy:6.1%}"
        )


if __name__ == "__main__":
    main()
