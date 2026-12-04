"""Tests for the synthetic data generator and the comparison tool."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tools"))

from musicxml_diff import compare  # noqa: E402

from ml_pipeline.synth_data.generate import build_sample, write_dataset  # noqa: E402
from ml_pipeline.train.train_detector import CLASSES, to_yolo_label  # noqa: E402

EXPECTED = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>4</divisions></attributes>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""

FOUND = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>4</divisions></attributes>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""

WRONG = EXPECTED.replace("<step>C</step>", "<step>G</step>")


def test_a_sample_has_a_label_for_every_symbol() -> None:
    sample = build_sample(1, 7)
    assert sample.symbols
    label = sample.label()
    assert len(label["symbols"]) == len(sample.symbols)
    assert label["key"].startswith("1=")


def test_the_dataset_is_written_with_its_sources(tmp_path: Path) -> None:
    written = write_dataset(tmp_path / "synthetic", count=3, seed=1)
    assert len(written) == 3
    for label_path in written:
        payload = json.loads(label_path.read_text())
        assert payload["symbols"]
        source = label_path.parent.parent / "sources" / f"{payload['name']}.numbered"
        assert source.exists()


def test_a_yolo_label_is_normalised() -> None:
    row = to_yolo_label(
        {"kind": "digit", "x": 10, "y": 20, "width": 30, "height": 40}, width=100, height=100
    )
    class_id, x, y, width, height = row.split()
    assert class_id == str(CLASSES.index("digit"))
    assert 0.0 < float(x) < 1.0
    assert float(width) == 0.3


def test_the_same_score_scores_perfectly() -> None:
    result = compare(EXPECTED, FOUND)
    assert result.measure_accuracy == 1.0
    assert result.note_accuracy == 1.0


def test_a_wrong_pitch_costs_the_measure() -> None:
    result = compare(EXPECTED, WRONG)
    assert result.measure_accuracy == 0.0
    assert result.note_accuracy == 0.0


def test_a_missing_measure_is_counted() -> None:
    empty = """<score-partwise version="4.0"><part-list/>
  <part id="P1"><measure number="1"/></part></score-partwise>"""
    result = compare(EXPECTED, empty)
    assert result.measure_accuracy == 0.0
