"""Changing the key of a score, and moving its chords.

Changing the key respells the notes for the new key and rewrites the key
signature; the pitches themselves do not move (F4). Transposing a score moves
the notes *and* the chord symbols — a chord left behind would mislead the
player (F13).
"""

from xml.etree import ElementTree

from app.core.chords import parse_chord, transpose_chord
from app.core.musicxml import parse_musicxml
from app.core.pitch import Pitch, spell

#: The chord elements of a MusicXML document.
HARMONY_TAGS = ("root", "bass")


def change_key(musicxml: str, fifths: int, preference: str = "auto") -> str:
    """Move a score into a new key, respelling the notes.

    A score with no music yet is left as it is.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    _rewrite_fifths(root, fifths)
    _respell(root, fifths, preference)
    return ElementTree.tostring(root, encoding="unicode")


def transpose_chords(musicxml: str, semitones: int, fifths: int) -> str:
    """Move the chord symbols of a score by the given number of semitones.

    A score with no music yet is left as it is.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    for harmony in root.findall(".//harmony"):
        symbol = _symbol_of(harmony)
        if not symbol:
            continue
        moved = transpose_chord(parse_chord(symbol), semitones, fifths)
        _write_symbol(harmony, moved)
    return ElementTree.tostring(root, encoding="unicode")


def _rewrite_fifths(root: ElementTree.Element, fifths: int) -> None:
    """Write the key signature."""
    for element in root.findall(".//key/fifths"):
        element.text = str(fifths)


def _respell(root: ElementTree.Element, fifths: int, preference: str) -> None:
    """Spell every note for the new key, keeping its pitch."""
    for element in root.findall(".//pitch"):
        step = element.findtext("step", "C")
        alter = int(element.findtext("alter", "0"))
        octave = int(element.findtext("octave", "4"))
        pitch = Pitch(step=step, alter=alter, octave=octave)
        letter, new_alter = spell(pitch.pitch_class, fifths, preference)
        element.find("step").text = letter
        alter_element = element.find("alter")
        if new_alter:
            if alter_element is None:
                alter_element = ElementTree.SubElement(element, "alter")
            alter_element.text = str(new_alter)
        elif alter_element is not None:
            element.remove(alter_element)


def _symbol_of(harmony: ElementTree.Element) -> str:
    """The chord symbol a harmony element carries."""
    root_step = harmony.findtext("root/root-step")
    if not root_step:
        return ""
    root_alter = int(harmony.findtext("root/root-alter", "0"))
    bass_step = harmony.findtext("bass/bass-step")
    bass_alter = int(harmony.findtext("bass/bass-alter", "0"))
    kind = harmony.findtext("kind")
    symbol = f"{root_step}{'#' * root_alter if root_alter > 0 else 'b' * -root_alter}"
    if kind and kind not in {"none", "other"}:
        symbol += f"({kind})" if kind in {"major-seventh", "minor-seventh"} else kind
    if bass_step:
        symbol += f"/{bass_step}{'#' * bass_alter if bass_alter > 0 else 'b' * -bass_alter}"
    return symbol


def _write_symbol(harmony: ElementTree.Element, symbol: str) -> None:
    """Write a chord symbol into a harmony element."""
    chord = parse_chord(symbol)
    root = harmony.find("root")
    if root is None:
        root = ElementTree.SubElement(harmony, "root")
    root.find("root-step").text = chord.root
    alter = root.find("root-alter")
    if chord.root_alter:
        if alter is None:
            alter = ElementTree.SubElement(root, "root-alter")
        alter.text = str(chord.root_alter)
    elif alter is not None:
        root.remove(alter)
    kind = harmony.find("kind")
    if kind is not None:
        kind.text = _kind_of(chord.quality)
    bass = harmony.find("bass")
    if chord.bass:
        if bass is None:
            bass = ElementTree.SubElement(harmony, "bass")
        bass.find("bass-step").text = chord.bass
    elif bass is not None:
        harmony.remove(bass)


def _kind_of(quality: str) -> str:
    """The MusicXML kind of a chord quality."""
    cleaned = quality.strip()
    if cleaned in {"", "m", "min"}:
        return "minor" if cleaned else "major"
    if cleaned.startswith("maj") or cleaned.startswith("M"):
        return "major-seventh"
    if cleaned.startswith("m") and "7" in cleaned:
        return "minor-seventh"
    if cleaned.startswith("7"):
        return "dominant"
    return "other"
