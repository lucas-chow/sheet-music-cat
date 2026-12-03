"""Transposition.

The transposition rewrites the pitches and the key signature of a MusicXML
document and leaves everything else alone — the note ids survive, so the
annotations stay where they were (PRJ-MUS-03, PRJ-MUS-05).
"""

from xml.etree import ElementTree

from app.core.keys import transpose_fifths
from app.core.musicxml import parse_musicxml
from app.core.pitch import Pitch, transpose_pitch
from app.transpose.key import transpose_chords

ACCIDENTAL_NAMES = {-2: "flat-flat", -1: "flat", 0: "natural", 1: "sharp", 2: "sharp-sharp"}


def _read_pitch(element: ElementTree.Element) -> Pitch:
    """Read a pitch from a MusicXML pitch element."""
    step = element.findtext("step", "C")
    alter = int(element.findtext("alter", "0"))
    octave = int(element.findtext("octave", "4"))
    return Pitch(step=step, alter=alter, octave=octave)


def _write_pitch(element: ElementTree.Element, pitch: Pitch) -> None:
    """Write a pitch into a MusicXML pitch element."""
    element.find("step").text = pitch.step
    alter = element.find("alter")
    if pitch.alter:
        if alter is None:
            alter = ElementTree.SubElement(element, "alter")
        alter.text = str(pitch.alter)
    elif alter is not None:
        element.remove(alter)
    element.find("octave").text = str(pitch.octave)


#: The elements that follow the accidental inside a note, in MusicXML order.
AFTER_ACCIDENTAL = (
    "time-modification",
    "stem",
    "notehead",
    "notehead-text",
    "staff",
    "beam",
    "notations",
    "lyric",
)


def _update_accidental(note: ElementTree.Element, alter: int) -> None:
    """Keep the printed accidental in step with the pitch."""
    element = note.find("accidental")
    if alter == 0:
        if element is not None:
            note.remove(element)
        return
    if element is None:
        element = ElementTree.Element("accidental")
        position = len(note)
        for index, child in enumerate(note):
            if child.tag in AFTER_ACCIDENTAL:
                position = index
                break
        note.insert(position, element)
    element.text = ACCIDENTAL_NAMES[alter]


def transpose_musicxml(musicxml: str, semitones: int, preference: str = "auto") -> str:
    """Transpose a MusicXML document by the given number of semitones.

    A score with no music yet is left as it is.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    fifths_element = root.find(".//key/fifths")
    fifths = int(fifths_element.text) if fifths_element is not None and fifths_element.text else 0
    new_fifths = transpose_fifths(fifths, semitones)
    for note in root.findall(".//note"):
        pitch_element = note.find("pitch")
        if pitch_element is None:
            continue
        pitch = _read_pitch(pitch_element)
        moved = transpose_pitch(pitch, semitones, new_fifths, preference)
        _write_pitch(pitch_element, moved)
        _update_accidental(note, moved.alter)
    for element in root.findall(".//key/fifths"):
        element.text = str(new_fifths)
    moved = ElementTree.tostring(root, encoding="unicode")
    # The chord symbols move with the notes; a chord left behind would mislead.
    return transpose_chords(moved, semitones, new_fifths)
