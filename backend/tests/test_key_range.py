"""Tests for the key signatures at the edges of the circle."""

from app.core.keys import (
    MAXIMUM_FIFTHS,
    MINIMUM_FIFTHS,
    key_name,
    normalise_fifths,
    scale_degrees,
    transpose_fifths,
)


def test_c_sharp_major_is_a_key() -> None:
    assert key_name(7) == "C♯"
    assert scale_degrees(7)[0] == ("C", 1)
    assert scale_degrees(7)[-1] == ("B", 1)


def test_c_flat_major_is_a_key() -> None:
    assert key_name(-7) == "C♭"
    assert scale_degrees(-7)[0] == ("C", -1)


def test_a_fifths_count_outside_the_circle_is_brought_back() -> None:
    assert normalise_fifths(10) == MAXIMUM_FIFTHS
    assert normalise_fifths(-20) == MINIMUM_FIFTHS


def test_a_transposition_never_leaves_the_circle() -> None:
    for fifths in range(MINIMUM_FIFTHS, MAXIMUM_FIFTHS + 1):
        for semitones in range(-12, 13):
            moved = transpose_fifths(fifths, semitones)
            assert MINIMUM_FIFTHS <= moved <= MAXIMUM_FIFTHS


def test_a_score_with_a_broken_key_signature_still_transposes() -> None:
    # A score left behind by an earlier version can carry a fifths count that
    # is not a key signature at all; the music reads it without crashing.
    moved = transpose_fifths(10, 2)
    assert MINIMUM_FIFTHS <= moved <= MAXIMUM_FIFTHS
    assert key_name(moved)
