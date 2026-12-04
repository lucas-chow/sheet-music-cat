"""Tests for the key signatures, the scale degrees and the pitches."""

import pytest

from app.core.keys import (
    key_alterations,
    key_name,
    scale_degrees,
    scale_letters,
    transpose_fifths,
)
from app.core.pitch import Pitch, degree_pitch, pitch_from_midi, spell, transpose_pitch


def test_c_major_has_no_alterations() -> None:
    assert key_alterations(0) == dict.fromkeys("CDEFGAB", 0)
    assert scale_letters(0) == ("C", "D", "E", "F", "G", "A", "B")


def test_a_sharp_key_alters_the_right_letters() -> None:
    alters = key_alterations(1)
    assert alters["F"] == 1
    assert alters["C"] == 0


def test_a_flat_key_alters_the_right_letters() -> None:
    alters = key_alterations(-2)
    assert alters["B"] == -1
    assert alters["E"] == -1
    assert alters["F"] == 0


def test_the_scale_of_g_major_starts_on_g() -> None:
    degrees = scale_degrees(1)
    assert degrees[0] == ("G", 0)
    assert degrees[6] == ("F", 1)


def test_the_degree_of_c_major_is_c4() -> None:
    assert degree_pitch(0, 1) == Pitch("C", 0, 4)


def test_the_fourth_degree_of_g_major_is_c5() -> None:
    assert degree_pitch(1, 4) == Pitch("C", 0, 5)


def test_the_seventh_degree_of_c_major_is_b4() -> None:
    assert degree_pitch(0, 7) == Pitch("B", 0, 4)


def test_the_octave_offset_moves_the_degree() -> None:
    assert degree_pitch(0, 1, 1) == Pitch("C", 0, 5)
    assert degree_pitch(0, 1, -1) == Pitch("C", 0, 3)


def test_a_degree_outside_the_scale_is_rejected() -> None:
    with pytest.raises(ValueError):
        degree_pitch(0, 8)


def test_a_note_of_the_key_keeps_the_key_spelling() -> None:
    assert spell(6, fifths=1) == ("F", 1)
    assert spell(6, fifths=-2) == ("G", -1)


def test_the_accidental_preference_wins_over_the_key() -> None:
    assert spell(10, fifths=0, preference="flat") == ("B", -1)
    assert spell(10, fifths=0, preference="sharp") == ("A", 1)


def test_a_pitch_from_a_midi_number_is_spelled_for_the_key() -> None:
    # 61 is C#4; in B flat major it is spelled D flat.
    pitch = pitch_from_midi(61, fifths=-2)
    assert pitch.step == "D"
    assert pitch.alter == -1
    assert pitch.octave == 4


def test_transposing_a_pitch_keeps_the_note_in_range() -> None:
    moved = transpose_pitch(Pitch("C", 0, 4), 2, fifths=2)
    assert moved.step == "D"
    assert moved.octave == 4


def test_transposing_up_a_semitone_spells_a_flat_in_a_flat_key() -> None:
    moved = transpose_pitch(Pitch("C", 0, 4), 1, fifths=-2)
    assert moved.step == "D"
    assert moved.alter == -1


def test_transposing_the_key_uses_the_minimum_change() -> None:
    assert transpose_fifths(0, 0) == 0
    assert transpose_fifths(0, 2) == 2
    assert transpose_fifths(0, 3) == -3
    assert transpose_fifths(0, 7) == 1


def test_the_key_name_is_readable() -> None:
    assert key_name(0) == "C"
    assert key_name(-3) == "E♭"
