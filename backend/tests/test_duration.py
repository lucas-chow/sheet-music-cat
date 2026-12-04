"""Tests for the durations."""

from fractions import Fraction

from app.core.duration import (
    dotted,
    note_value_name,
    quarters_in,
    split_dots,
    to_fraction,
    xml_type,
)


def test_a_quarter_is_one() -> None:
    assert to_fraction(1) == Fraction(1)
    assert xml_type(Fraction(1)) == "quarter"


def test_an_eighth_is_half_a_quarter() -> None:
    assert to_fraction(0.5) == Fraction(1, 2)
    assert xml_type(Fraction(1, 2)) == "eighth"


def test_a_sixteenth_is_a_quarter_of_a_quarter() -> None:
    assert to_fraction(0.25) == Fraction(1, 4)
    assert xml_type(Fraction(1, 4)) == "16th"


def test_the_note_value_names_are_readable() -> None:
    assert note_value_name(Fraction(4)) == "whole"
    assert note_value_name(Fraction(1)) == "quarter"
    assert note_value_name(Fraction(1, 2)) == "eighth"


def test_a_dot_adds_half_of_the_duration() -> None:
    assert dotted(Fraction(1), 1) == Fraction(3, 2)
    assert dotted(Fraction(1), 2) == Fraction(7, 4)


def test_a_dotted_duration_splits_back_into_its_base() -> None:
    assert split_dots(Fraction(3, 2)) == (Fraction(1), 1)
    assert split_dots(Fraction(7, 4)) == (Fraction(1), 2)
    assert split_dots(Fraction(1)) == (Fraction(1), 0)


def test_a_time_signature_counts_quarters() -> None:
    assert quarters_in("4/4") == Fraction(4)
    assert quarters_in("3/4") == Fraction(3)
    assert quarters_in("6/8") == Fraction(3)
    assert quarters_in("2/4") == Fraction(2)
