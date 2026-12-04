"""The practice instruments, and how they transpose.

The written pitch and the sounding pitch are different things for a
transposing instrument (PRJ-MUS-12). The alto sax sounds a major sixth below
the written pitch; the guitar sounds an octave below it.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    """One instrument, and the MusicXML transpose that describes it."""

    name: str
    transpose_semitones: int = 0
    transpose_diatonic: int = 0
    octave_change: int = 0
    is_transposing: bool = False

    @property
    def transpose_element(self) -> str:
        """The `<transpose>` element of the instrument."""
        if not self.is_transposing:
            return ""
        parts = []
        if self.transpose_semitones:
            parts.append(f"<chromatic>{self.transpose_semitones}</chromatic>")
        if self.transpose_diatonic:
            parts.append(f"<diatonic>{self.transpose_diatonic}</diatonic>")
        if self.octave_change:
            parts.append(f"<octave-change>{self.octave_change}</octave-change>")
        return f"<transpose>{''.join(parts)}</transpose>"


#: The instruments the project practises on.
INSTRUMENTS: dict[str, Instrument] = {
    "alto_sax": Instrument(
        name="Alto Sax (E♭)",
        transpose_semitones=-9,
        transpose_diatonic=-5,
        is_transposing=True,
    ),
    "guitar": Instrument(
        name="Guitar",
        octave_change=-1,
        is_transposing=True,
    ),
    "flute": Instrument(name="Flute"),
    "piano": Instrument(name="Piano"),
}


def instrument_of(name: str) -> Instrument:
    """The instrument, or the piano when it is not known."""
    return INSTRUMENTS.get(name, INSTRUMENTS["piano"])
