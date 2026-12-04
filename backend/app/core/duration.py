"""Durations.

A duration is counted in quarter notes: a plain digit in the numbered notation
is a quarter (1), one underline is an eighth (0.5), two are a sixteenth (0.25)
— the unit the specification uses (`PROJECT.md` §5.2). The interface shows a
note name, never a decimal (DEV-FMT-08).
"""

from fractions import Fraction

QUARTER = Fraction(1)
EIGHTH = Fraction(1, 2)
SIXTEENTH = Fraction(1, 4)

#: How many quarter notes each MusicXML note type lasts.
TYPE_TO_QUARTER: dict[str, Fraction] = {
    "breve": Fraction(8),
    "whole": Fraction(4),
    "half": Fraction(2),
    "quarter": Fraction(1),
    "eighth": Fraction(1, 2),
    "16th": Fraction(1, 4),
    "32nd": Fraction(1, 8),
    "64th": Fraction(1, 16),
}

#: The MusicXML type of each duration.
QUARTER_TO_TYPE: dict[Fraction, str] = {
    Fraction(8): "breve",
    Fraction(4): "whole",
    Fraction(2): "half",
    Fraction(1): "quarter",
    Fraction(1, 2): "eighth",
    Fraction(1, 4): "16th",
    Fraction(1, 8): "32nd",
    Fraction(1, 16): "64th",
}

#: The name of each duration, for the interface.
QUARTER_TO_NAME: dict[Fraction, str] = {
    Fraction(8): "breve",
    Fraction(4): "whole",
    Fraction(2): "half",
    Fraction(1): "quarter",
    Fraction(1, 2): "eighth",
    Fraction(1, 4): "sixteenth",
    Fraction(1, 8): "thirty-second",
    Fraction(1, 16): "sixty-fourth",
}


def note_value_name(duration: Fraction) -> str:
    """The name of a note value, for the interface."""
    return QUARTER_TO_NAME.get(duration, "dotted")


def to_fraction(value: float | int | Fraction) -> Fraction:
    """Read a duration as an exact fraction of a quarter note."""
    return Fraction(value).limit_denominator(64)


def dotted(duration: Fraction, dots: int) -> Fraction:
    """A duration with the given number of augmentation dots."""
    total = duration
    add = duration
    for _ in range(dots):
        add /= 2
        total += add
    return total


def split_dots(duration: Fraction) -> tuple[Fraction, int]:
    """The base duration and the number of dots of a duration."""
    known = set(TYPE_TO_QUARTER.values())
    for dots in (3, 2, 1):
        factor = Fraction(1)
        for index in range(dots):
            factor += Fraction(1, 2) ** (index + 1)
        base = duration / factor
        if base in known:
            return base, dots
    return duration, 0


def xml_type(duration: Fraction) -> str:
    """The MusicXML type of a duration."""
    base, _ = split_dots(duration)
    return QUARTER_TO_TYPE.get(base, "quarter")


def quarters_in(time_signature: str) -> Fraction:
    """How many quarter notes a measure of the time signature holds."""
    beats, _, beat_type = time_signature.partition("/")
    try:
        beat_count = int(beats)
        denominator = int(beat_type)
    except ValueError as error:
        raise ValueError(f"not a time signature: {time_signature}") from error
    return Fraction(beat_count * 4, denominator)
