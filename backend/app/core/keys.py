"""Key signatures and major scales.

The fifths count is the canonical spelling of a key: positive is sharps,
negative is flats, zero is C major (PRJ-MUS-02).
"""

LETTERS = "CDEFGAB"
SHARP_ORDER = ("F", "C", "G", "D", "A", "E", "B")
FLAT_ORDER = ("B", "E", "A", "D", "G", "C", "F")

#: The tonic letter of each key signature.
TONIC_BY_FIFTHS: dict[int, str] = {
    0: "C",
    1: "G",
    2: "D",
    3: "A",
    4: "E",
    5: "B",
    6: "F♯",
    7: "C♯",
    -1: "F",
    -2: "B♭",
    -3: "E♭",
    -4: "A♭",
    -5: "D♭",
    -6: "G♭",
    -7: "C♭",
}

#: The same, spelled with flats.
TONIC_FIFTHS_FLAT: dict[int, int] = {
    0: 0,
    1: -5,
    2: 2,
    3: -3,
    4: 4,
    5: -1,
    6: -6,
    7: 1,
    8: -4,
    9: 3,
    10: -2,
    11: -7,
}

#: The fifths count of every key, by the pitch class of its tonic — the sharp
#: spelling. Only real key signatures are here: a key runs from seven flats to
#: seven sharps, so A sharp major and D sharp major are spelled as their
#: enharmonic flats instead.
TONIC_FIFTHS_SHARP: dict[int, int] = {
    0: 0,
    1: 7,
    2: 2,
    3: -3,
    4: 4,
    5: -1,
    6: 6,
    7: 1,
    8: -4,
    9: 3,
    10: -2,
    11: 5,
}

#: The lowest and the highest fifths count a key signature can have.
MINIMUM_FIFTHS = -7
MAXIMUM_FIFTHS = 7


def normalise_fifths(fifths: int) -> int:
    """Bring a fifths count into the range a key signature can have.

    A key signature is a position on the circle of fifths, so it runs from
    seven flats to seven sharps. A score that carries anything else — an
    imported file, or one left behind by an earlier version — is brought back
    into the range instead of crashing the music that reads it.
    """
    return max(MINIMUM_FIFTHS, min(MAXIMUM_FIFTHS, fifths))


def key_alterations(fifths: int) -> dict[str, int]:
    """The alteration of every letter in the key signature."""
    fifths = normalise_fifths(fifths)
    alters = dict.fromkeys(LETTERS, 0)
    if fifths > 0:
        for letter in SHARP_ORDER[:fifths]:
            alters[letter] = 1
    elif fifths < 0:
        for letter in FLAT_ORDER[:-fifths]:
            alters[letter] = -1
    return alters


def tonic_letter(fifths: int) -> str:
    """The letter of the tonic, without its accidental."""
    return TONIC_BY_FIFTHS[normalise_fifths(fifths)][0]


def scale_letters(fifths: int) -> tuple[str, ...]:
    """The seven letters of the major scale, from the tonic upwards."""
    start = LETTERS.index(tonic_letter(fifths))
    return tuple(LETTERS[(start + step) % 7] for step in range(7))


def scale_degrees(fifths: int) -> tuple[tuple[str, int], ...]:
    """The seven degrees of the major scale: a letter and its alteration."""
    alters = key_alterations(fifths)
    return tuple((letter, alters[letter]) for letter in scale_letters(fifths))


def tonic_pitch_class(fifths: int) -> int:
    """The pitch class of the tonic of a key."""
    from app.core.pitch import BASE_PITCH_CLASSES

    letter, alter = scale_degrees(fifths)[0]
    return (BASE_PITCH_CLASSES[letter] + alter) % 12


def transpose_fifths(fifths: int, semitones: int) -> int:
    """The fifths count of the key after transposing by the given semitones.

    The new key is the one with the fewest accidentals — the "closest key"
    rule. A tie goes to the sharp side when the music moves up and to the flat
    side when it moves down.
    """
    fifths = normalise_fifths(fifths)
    new_pitch_class = (tonic_pitch_class(fifths) + semitones) % 12
    sharp = TONIC_FIFTHS_SHARP[new_pitch_class]
    flat = TONIC_FIFTHS_FLAT[new_pitch_class]
    if sharp == flat:
        return sharp
    sharp_distance = abs(sharp - fifths)
    flat_distance = abs(flat - fifths)
    if sharp_distance != flat_distance:
        return sharp if sharp_distance < flat_distance else flat
    return sharp if semitones > 0 else flat


def key_name(fifths: int) -> str:
    """The name of the key, for the interface."""
    known = normalise_fifths(fifths)
    return TONIC_BY_FIFTHS.get(known, f"C({fifths})")
