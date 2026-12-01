"""Tests for the range analysis."""

from app.range.analysis import (
    INSTRUMENT_RANGES,
    ScoreRange,
    analyse_range,
    suggest_key,
)


def _score(steps: list[tuple[str, int]]) -> str:
    """A score with one note per step."""
    notes = "\n".join(
        f'      <note id="n_{index}"><pitch><step>{step}</step><octave>{octave}</octave></pitch>'
        f"<duration>4</duration><type>quarter</type></note>"
        for index, (step, octave) in enumerate(steps)
    )
    return f"""<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>4</divisions></attributes>
{notes}
    </measure>
  </part>
</score-partwise>"""


def test_the_range_of_a_score_spans_its_lowest_and_highest_note() -> None:
    score_range = analyse_range(_score([("C", 4), ("G", 4), ("C", 5)]))
    assert score_range.lowest_midi == 60
    assert score_range.highest_midi == 72


def test_a_score_that_fits_the_instrument_needs_no_transposition() -> None:
    score_range = analyse_range(_score([("C", 4), ("E", 4)]))
    flute = INSTRUMENT_RANGES["flute"]
    assert score_range.fits(flute)
    assert suggest_key(score_range, flute) is None


def test_a_score_below_the_instrument_is_transposed_up() -> None:
    score_range = analyse_range(_score([("C", 3), ("D", 3)]))
    flute = INSTRUMENT_RANGES["flute"]
    assert not score_range.fits(flute)
    assert suggest_key(score_range, flute) == 12


def test_a_score_above_the_instrument_is_transposed_down() -> None:
    score_range = analyse_range(_score([("C", 7), ("D", 7)]))
    alto_sax = INSTRUMENT_RANGES["alto_sax"]
    below, above = score_range.overflow(alto_sax)
    assert above > 0
    assert below == 0


def test_the_overflow_is_measured_in_semitones() -> None:
    score_range = ScoreRange(lowest_midi=30, highest_midi=40)
    flute = INSTRUMENT_RANGES["flute"]
    assert score_range.overflow(flute) == (30, 0)


def test_the_piano_range_holds_everything_around_the_middle() -> None:
    piano = INSTRUMENT_RANGES["piano"]
    assert piano.contains(60)
    assert piano.contains(21)
    assert piano.contains(108)
