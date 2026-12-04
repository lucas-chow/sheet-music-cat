"""The range of a score, and the ranges of the practice instruments.

The ranges are the practical ones; they live in one place so they can be
corrected (the range suggestion in F8 depends on them).
"""

from dataclasses import dataclass

from app.core.musicxml import parse_musicxml
from app.core.pitch import Pitch


#: The MIDI note number of the lowest and the highest note of a range.
@dataclass(frozen=True)
class InstrumentRange:
    """The playable range of an instrument, in sounding pitch."""

    name: str
    lowest_midi: int
    highest_midi: int

    def contains(self, midi_note: int) -> bool:
        """Whether the note is inside the range."""
        return self.lowest_midi <= midi_note <= self.highest_midi


#: The practice instruments of this project.
INSTRUMENT_RANGES: dict[str, InstrumentRange] = {
    "alto_sax": InstrumentRange("Alto Sax (E♭)", 37, 68),
    "piano": InstrumentRange("Piano", 21, 108),
    "guitar": InstrumentRange("Guitar", 40, 88),
    "flute": InstrumentRange("Flute", 60, 98),
}

#: The voice ranges, for the male and the female key of a score header.
VOICE_RANGES: dict[str, InstrumentRange] = {
    "male": InstrumentRange("Male voice", 36, 69),
    "female": InstrumentRange("Female voice", 57, 84),
}


@dataclass(frozen=True)
class ScoreRange:
    """The range a score occupies."""

    lowest_midi: int
    highest_midi: int
    lowest: Pitch | None = None
    highest: Pitch | None = None

    def fits(self, instrument: InstrumentRange) -> bool:
        """Whether the whole score fits the instrument."""
        return instrument.contains(self.lowest_midi) and instrument.contains(self.highest_midi)

    def overflow(self, instrument: InstrumentRange) -> tuple[int, int]:
        """How far the score reaches outside the instrument, in semitones."""
        below = max(0, instrument.lowest_midi - self.lowest_midi)
        above = max(0, self.highest_midi - instrument.highest_midi)
        return below, above


def analyse_range(musicxml: str) -> ScoreRange:
    """The lowest and the highest sounding pitch of a score."""
    root = parse_musicxml(musicxml)
    if root is None:
        return ScoreRange(lowest_midi=60, highest_midi=60)
    midi_notes: list[int] = []
    for element in root.findall(".//pitch"):
        step = element.findtext("step", "C")
        alter = int(element.findtext("alter", "0"))
        octave = int(element.findtext("octave", "4"))
        pitch = Pitch(step=step, alter=alter, octave=octave)
        midi_notes.append(pitch.midi)
    if not midi_notes:
        return ScoreRange(lowest_midi=60, highest_midi=60)
    return ScoreRange(lowest_midi=min(midi_notes), highest_midi=max(midi_notes))


def suggest_key(
    score_range: ScoreRange, instrument: InstrumentRange, *, step: int = 1
) -> int | None:
    """The number of semitones that brings a score into an instrument's range.

    `None` means the score already fits and needs no transposition.
    """
    for shift in range(0, 25, step):
        for candidate in {shift, -shift} if shift else {0}:
            lowest = score_range.lowest_midi + candidate
            highest = score_range.highest_midi + candidate
            if instrument.contains(lowest) and instrument.contains(highest):
                return candidate or None
    return None
