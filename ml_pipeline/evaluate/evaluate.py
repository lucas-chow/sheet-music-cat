"""Measuring how well the recognition works.

The numbers come from the real samples — the synthetic data is a diagnostic,
never the evidence (DEV-ML-04, DEV-TEST-16).
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tools"))

from musicxml_diff import compare  # noqa: E402


def evaluate(expected: Path, found: Path) -> list[dict]:
    """Compare every recognised score with its ground truth."""
    results = []
    for expected_path in sorted(expected.glob("*.musicxml")):
        found_path = found / expected_path.name
        if not found_path.exists():
            continue
        result = compare(
            expected_path.read_text(encoding="utf-8"),
            found_path.read_text(encoding="utf-8"),
            name=expected_path.stem,
        )
        results.append(
            {
                "name": result.name,
                "measure_accuracy": result.measure_accuracy,
                "note_accuracy": result.note_accuracy,
            }
        )
    return results


def main() -> None:
    """Evaluate the recognition over the real samples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=Path, required=True, help="the ground truth directory")
    parser.add_argument("--found", type=Path, required=True, help="the recognised directory")
    parser.add_argument("--output", type=Path, help="where the metrics are written")
    arguments = parser.parse_args()

    results = evaluate(arguments.expected, arguments.found)
    if not results:
        print("nothing to compare")
        return
    measures = sum(result["measure_accuracy"] for result in results) / len(results)
    notes = sum(result["note_accuracy"] for result in results) / len(results)
    for result in results:
        print(
            f"{result['name']:30} measures {result['measure_accuracy']:6.1%}"
            f"   notes {result['note_accuracy']:6.1%}"
        )
    print(f"{'overall':30} measures {measures:6.1%}   notes {notes:6.1%}")
    if arguments.output:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(
            "\n".join(
                f"{result['name']},{result['measure_accuracy']:.4f},{result['note_accuracy']:.4f}"
                for result in results
            )
            + "\n"
        )


if __name__ == "__main__":
    main()
