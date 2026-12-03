"""Tests for the assembly of the numbered notation."""

from fractions import Fraction

from app.omr_numbered.assemble import assemble
from app.omr_numbered.detect import Symbol


def _digit(text: str, x: int, y: int = 100, width: int = 20, height: int = 30) -> Symbol:
    return Symbol(kind="digit", bbox=(x, y, width, height), confidence=0.9, text=text)


def _dot(x: int, y: int, width: int = 6, height: int = 6) -> Symbol:
    return Symbol(kind="dot", bbox=(x, y, width, height), confidence=0.8)


def _underline(x: int, y: int, width: int = 20, height: int = 3) -> Symbol:
    return Symbol(kind="underline", bbox=(x, y, width, height), confidence=0.8)


def _barline(x: int, y: int = 90, height: int = 60) -> Symbol:
    return Symbol(kind="barline", bbox=(x, y, 3, height), confidence=0.9)


def _dash(x: int, y: int = 110, width: int = 12, height: int = 3) -> Symbol:
    return Symbol(kind="dash", bbox=(x, y, width, height), confidence=0.8)


def test_a_digit_becomes_a_quarter_note() -> None:
    measures = assemble([_digit("1", 10)])
    assert len(measures) == 1
    note = measures[0].notes[0]
    assert note.degree == 1
    assert note.duration == Fraction(1)
    assert note.octave == 0


def test_a_zero_is_a_rest() -> None:
    measures = assemble([_digit("0", 10)])
    assert measures[0].notes[0].degree == 0
    assert measures[0].notes[0].is_rest


def test_a_dot_above_a_digit_lifts_it_an_octave() -> None:
    measures = assemble([_digit("1", 10), _dot(16, 70)])
    assert measures[0].notes[0].octave == 1


def test_a_dot_below_a_digit_lowers_it_an_octave() -> None:
    measures = assemble([_digit("1", 10), _dot(16, 140)])
    assert measures[0].notes[0].octave == -1


def test_one_underline_makes_an_eighth_note() -> None:
    measures = assemble([_digit("1", 10), _underline(10, 135)])
    assert measures[0].notes[0].duration == Fraction(1, 2)


def test_two_underlines_make_a_sixteenth_note() -> None:
    measures = assemble([_digit("1", 10), _underline(10, 135), _underline(10, 142)])
    assert measures[0].notes[0].duration == Fraction(1, 4)


def test_a_dash_after_a_digit_extends_it_by_a_beat() -> None:
    measures = assemble([_digit("1", 10), _dash(36)])
    assert measures[0].notes[0].duration == Fraction(2)


def test_a_dot_beside_the_digit_is_an_augmentation_dot() -> None:
    measures = assemble([_digit("1", 10), _dot(34, 110)])
    assert measures[0].notes[0].dots == 1


def test_a_barline_cuts_the_row_into_measures() -> None:
    measures = assemble([_digit("1", 10), _digit("2", 40), _barline(80), _digit("3", 100)])
    assert len(measures) == 2
    assert len(measures[0].notes) == 2
    assert len(measures[1].notes) == 1


def test_a_second_row_becomes_its_own_measures() -> None:
    measures = assemble([_digit("1", 10, y=100), _digit("2", 10, y=200)])
    assert len(measures) == 2


def test_the_notes_keep_their_confidence_and_box() -> None:
    measures = assemble([_digit("5", 42)])
    note = measures[0].notes[0]
    assert note.confidence == 0.9
    assert note.bbox == (42, 100, 20, 30)


def test_the_measures_are_numbered_from_the_start() -> None:
    symbols = [_digit("1", 10), _digit("2", 40), _barline(80), _digit("3", 100)]
    measures = assemble(symbols, start_index=3)
    assert [measure.index for measure in measures] == [3, 4]
