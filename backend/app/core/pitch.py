"""Pitches, their spelling, and the scale degrees that produce them.

The spelling rules are what keep a transposition honest: an F in a flat key
stays a flat, and the enharmonic choice follows the accidental preference
(DEV-UI-17, PRJ-MUS-03).
"""

from dataclasses import dataclass

from app.core.keys import LETTERS, key_alterations, scale_degrees, tonic_letter

BASE_PITCH_CLASSES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

#: The pitch class of every letter, sharp spelling.
SHARP_SPELLING: dict[int, tuple[str, int]] = {
    0: ("C", 0),
    1: ("C", 1),
    2: ("D", 0),
    3: ("D", 1),
    4: ("E", 0),
    5: ("F", 0),
    6: ("F", 1),
    7: ("G", 0),
    8: ("G", 1),
    9: ("A", 0),
    10: ("A", 1),
    11: ("B", 0),
}

#: The pitch class of every letter, flat spelling.
FLAT_SPELLING: dict[int, tuple[str, int]] = {
    0: ("C", 0),
    1: ("D", -1),
    2: ("D", 0),
    3: ("E", -1),
    4: ("E", 0),
    5: ("F", 0),
    6: ("G", -1),
    7: ("G", 0),
    8: ("A", -1),
    9: ("A", 0),
    10: ("B", -1),
    11: ("B", 0),
}

#: The octave the plain `1` of the numbered notation means (PRJ-MUS-02).
TONIC_OCTAVE = 4


@dataclass(frozen=True)
class Pitch:
    """A written pitch: a letter, an alteration and an octave."""

    step: str
    alter: int
    octave: int

    @property
    def pitch_class(self) -> int:
        """The pitch class, 0 for C."""
        return (BASE_PITCH_CLASSES[self.step] + self.alter) % 12

    @property
    def midi(self) -> int:
        """The MIDI note number."""
        return (self.octave + 1) * 12 + self.pitch_class

    def __str__(self) -> str:
        accidental = "#" * self.alter if self.alter > 0 else "b" * -self.alter
        return f"{self.step}{accidental}{self.octave}"


def pitch_class_name(pitch_class: int) -> str:
    """The pitch class as a number, for the interface."""
    return str(pitch_class % 12)


def degree_pitch(fifths: int, degree: int, octave_offset: int = 0) -> Pitch:
    """The pitch of a scale degree in a key.

    The plain `1` of the numbered notation is the tonic in octave 4; the
    octave offset moves it (PRJ-MUS-02).
    """
    degrees = scale_degrees(fifths)
    if not 1 <= degree <= 7:
        raise ValueError(f"a scale degree runs from 1 to 7, not {degree}")
    letter, alter = degrees[degree - 1]
    tonic_index = LETTERS.index(tonic_letter(fifths))
    octave = TONIC_OCTAVE + octave_offset + (tonic_index + degree - 1) // 7
    return Pitch(step=letter, alter=alter, octave=octave)


def spell(pitch_class: int, fifths: int, preference: str = "auto") -> tuple[str, int]:
    """Spell a pitch class as a letter and an alteration.

    A note that belongs to the key keeps the key's spelling; a chromatic note
    follows the accidental preference.
    """
    pitch_class %= 12
    if preference == "sharp":
        return SHARP_SPELLING[pitch_class]
    if preference == "flat":
        return FLAT_SPELLING[pitch_class]
    alters = key_alterations(fifths)
    for letter, alter in alters.items():
        if (BASE_PITCH_CLASSES[letter] + alter) % 12 == pitch_class:
            return letter, alter
    if fifths < 0:
        return FLAT_SPELLING[pitch_class]
    return SHARP_SPELLING[pitch_class]


def pitch_from_midi(midi_note: int, fifths: int, preference: str = "auto") -> Pitch:
    """The pitch of a MIDI note number, spelled for a key."""
    pitch_class = midi_note % 12
    letter, alter = spell(pitch_class, fifths, preference)
    octave = midi_note // 12 - 1
    return Pitch(step=letter, alter=alter, octave=octave)


def transpose_pitch(pitch: Pitch, semitones: int, fifths: int, preference: str = "auto") -> Pitch:
    """A pitch moved by the given number of semitones, respelled for the key."""
    target = pitch.midi + semitones
    letter, alter = spell(target % 12, fifths, preference)
    return Pitch(step=letter, alter=alter, octave=target // 12 - 1)


def pitch_with_octave(pitch: Pitch, semitones: int) -> Pitch:
    """A pitch moved by the given number of semitones, keeping its spelling."""
    target = pitch.midi + semitones
    return Pitch(step=pitch.step, alter=pitch.alter, octave=target // 12 - 1)
