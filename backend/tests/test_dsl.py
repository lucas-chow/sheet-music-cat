"""Tests for the numbered-notation text format."""

import pytest

from app.convert.dsl import DslError, parse_dsl, to_dsl
from app.convert.numbered import NumberedMeasure, NumberedNote, NumberedScore

TEXT = """1=C 4/4
| 1 1 5 5 | 6 6 5 - | 4 4 3 3 | 2 2 1 - |
lyric: 一 閃 一 閃 亮 晶 晶 | ...
"""


def test_the_header_is_read() -> None:
    score = parse_dsl(TEXT)
    assert score.fifths == 0
    assert score.time_signature == "4/4"


def test_the_measures_are_cut_at_the_barlines() -> None:
    score = parse_dsl(TEXT)
    assert len(score.measures) == 4
    assert len(score.measures[0].notes) == 4
    assert len(score.measures[1].notes) == 3


def test_the_degrees_are_read() -> None:
    score = parse_dsl(TEXT)
    assert [note.degree for note in score.measures[0].notes] == [1, 1, 5, 5]


def test_the_extension_line_extends_the_note_before_it() -> None:
    score = parse_dsl(TEXT)
    last = score.measures[1].notes[-1]
    assert last.degree == 5
    assert last.duration == 2


def test_an_eighth_is_underlined() -> None:
    score = parse_dsl("1=C 4/4\n| 1_ 1__ 1 |")
    durations = [note.duration for note in score.measures[0].notes]
    assert durations == [0.5, 0.25, 1]


def test_an_octave_is_marked() -> None:
    score = parse_dsl("1=C 4/4\n| 1' 1, 1 |")
    octaves = [note.octave for note in score.measures[0].notes]
    assert octaves == [1, -1, 0]


def test_an_augmentation_dot_is_marked() -> None:
    score = parse_dsl("1=C 4/4\n| 1~ 1 |")
    assert score.measures[0].notes[0].dots == 1


def test_a_zero_is_a_rest() -> None:
    score = parse_dsl("1=C 4/4\n| 0 1 |")
    assert score.measures[0].notes[0].is_rest


def test_the_final_barline_is_read() -> None:
    score = parse_dsl("1=C 4/4\n| 1 1 ||")
    assert score.measures[-1].barline == "final"


def test_the_lyrics_are_bound_to_the_notes() -> None:
    score = parse_dsl(TEXT)
    lyrics = [note.lyric for measure in score.measures for note in measure.notes if note.lyric]
    assert lyrics[:4] == ["一", "閃", "一", "閃"]


def test_a_key_other_than_c_is_read() -> None:
    score = parse_dsl("1=E 3/4\n| 1 2 3 |")
    assert score.fifths == 4
    assert score.time_signature == "3/4"


def test_a_symbol_that_is_not_a_note_is_rejected() -> None:
    with pytest.raises(DslError):
        parse_dsl("1=C 4/4\n| x |")


def test_a_score_written_as_text_comes_back() -> None:
    score = parse_dsl(TEXT)
    written = to_dsl(score)
    assert written.startswith("1=C 4/4")
    assert "| 1 1 5 5 |" in written


def test_the_round_trip_keeps_the_degrees() -> None:
    score = parse_dsl(TEXT)
    again = parse_dsl(to_dsl(score))
    assert [note.degree for measure in again.measures for note in measure.notes] == [
        note.degree for measure in score.measures for note in measure.notes
    ]


def test_the_round_trip_keeps_the_durations() -> None:
    score = parse_dsl(TEXT)
    again = parse_dsl(to_dsl(score))
    assert [note.duration for measure in again.measures for note in measure.notes] == [
        note.duration for measure in score.measures for note in measure.notes
    ]


def test_a_score_written_by_hand_comes_back() -> None:
    score = NumberedScore(
        fifths=2,
        time_signature="4/4",
        measures=[
            NumberedMeasure(
                index=1,
                notes=[
                    NumberedNote(id="n_001", degree=1, duration=1),
                    NumberedNote(id="n_002", degree=3, octave=1, duration=0.5),
                ],
            )
        ],
    )
    written = to_dsl(score)
    assert written.startswith("1=D 4/4")
    assert "3_'" in written
