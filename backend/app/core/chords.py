"""Chord symbols.

The samples carry the advanced notations of `PROJECT.md` §8: maj7(#11), 7(sus4),
add9, slash chords, bracketed alternatives and N.C. — so the parser has to
keep the quality exactly as it was written and move only the root.
"""

from dataclasses import dataclass

from app.core.pitch import BASE_PITCH_CLASSES, spell

#: The symbol that stands for "no chord".
NO_CHORD = "N.C."

#: The letters a chord root may use.
LETTERS = "CDEFGAB"


@dataclass(frozen=True)
class Chord:
    """One chord symbol, read apart."""

    root: str = ""
    root_alter: int = 0
    quality: str = ""
    bass: str = ""
    bass_alter: int = 0
    is_no_chord: bool = False
    is_alternative: bool = False


def parse_chord(symbol: str) -> Chord:
    """Read a chord symbol apart.

    The quality is kept as it was written — a `7(sus4)` stays a `7(sus4)`, so
    a transposition never rewrites what the arranger wrote.
    """
    text = symbol.strip()
    if not text or text.upper() == NO_CHORD:
        return Chord(is_no_chord=True)
    is_alternative = text.startswith("(") and text.endswith(")")
    if is_alternative:
        text = text[1:-1].strip()
    root_part, _, bass = text.partition("/")
    if not root_part:
        root_part = bass
        bass = ""
    root, root_alter = _read_pitch(root_part)
    quality = root_part[len(root) :]
    bass_letter, bass_alter = _read_pitch(bass) if bass else ("", 0)
    return Chord(
        root=root,
        root_alter=root_alter,
        quality=quality,
        bass=bass_letter,
        bass_alter=bass_alter,
        is_alternative=is_alternative,
    )


def _read_pitch(text: str) -> tuple[str, int]:
    """The letter and the alteration of a written pitch."""
    if not text:
        return "", 0
    letter = text[0].upper()
    if letter not in LETTERS:
        return "", 0
    alter = 0
    for mark in text[1:]:
        if mark == "#":
            alter += 1
        elif mark == "b":
            alter -= 1
        else:
            break
    return letter, alter


def chord_pitch_class(chord: Chord) -> int:
    """The pitch class of the root of a chord."""
    return (BASE_PITCH_CLASSES.get(chord.root, 0) + chord.root_alter) % 12


def transpose_chord(chord: Chord, semitones: int, fifths: int) -> str:
    """A chord moved by the given number of semitones, spelled for the key."""
    if chord.is_no_chord:
        return NO_CHORD
    root_class = (chord_pitch_class(chord) + semitones) % 12
    root, root_alter = spell(root_class, fifths)
    text = f"{root}{_accidental(root_alter)}{chord.quality}"
    if chord.bass:
        bass_class = (BASE_PITCH_CLASSES.get(chord.bass, 0) + chord.bass_alter + semitones) % 12
        bass, bass_alter = spell(bass_class, fifths)
        text = f"{text}/{bass}{_accidental(bass_alter)}"
    if chord.is_alternative:
        text = f"({text})"
    return text


def _accidental(alter: int) -> str:
    """The accidental of an alteration."""
    if alter > 0:
        return "#" * alter
    if alter < 0:
        return "b" * -alter
    return ""
