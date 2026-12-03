"""Editing the notes of a score.

The score is MusicXML, so an edit is an edit of the document: the note ids
stay, and the annotations stay with them (PRJ-MUS-05, F12).
"""

from fractions import Fraction
from xml.etree import ElementTree

from app.core.duration import xml_type
from app.core.musicxml import parse_musicxml


def _note_of(root: ElementTree.Element, note_id: str) -> ElementTree.Element | None:
    """The note with the given id."""
    for note in root.findall(".//note"):
        if note.get("id") == note_id:
            return note
    return None


def _measure_of(root: ElementTree.Element, note_id: str) -> ElementTree.Element | None:
    """The measure a note belongs to."""
    for measure in root.findall(".//measure"):
        for note in measure.findall("note"):
            if note.get("id") == note_id:
                return measure
    return None


def _divisions_of(measure: ElementTree.Element) -> int:
    """The divisions of a measure."""
    divisions = measure.findtext("attributes/divisions")
    return int(divisions) if divisions else 1


def update_note(
    musicxml: str,
    note_id: str,
    *,
    step: str | None = None,
    alter: int | None = None,
    octave: int | None = None,
    duration: float | None = None,
    dots: int | None = None,
) -> str:
    """Change a note, and return the new score."""
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    note = _note_of(root, note_id)
    measure = _measure_of(root, note_id)
    if note is None or measure is None:
        return musicxml
    if step is not None or alter is not None or octave is not None:
        _write_pitch(note, step=step, alter=alter, octave=octave)
    if duration is not None:
        _write_duration(note, measure, duration)
    if dots is not None:
        _write_dots(note, dots)
    return ElementTree.tostring(root, encoding="unicode")


def _write_pitch(
    note: ElementTree.Element,
    *,
    step: str | None = None,
    alter: int | None = None,
    octave: int | None = None,
) -> None:
    """Write the pitch of a note."""
    pitch = note.find("pitch")
    if pitch is None:
        return
    if step is not None:
        pitch.find("step").text = step
    if octave is not None:
        pitch.find("octave").text = str(octave)
    alter_element = pitch.find("alter")
    if alter:
        if alter_element is None:
            alter_element = ElementTree.SubElement(pitch, "alter")
        alter_element.text = str(alter)
    elif alter_element is not None:
        pitch.remove(alter_element)


def _write_duration(
    note: ElementTree.Element, measure: ElementTree.Element, duration: float
) -> None:
    """Write the duration of a note, with the type that follows it."""
    quarters = Fraction(duration).limit_denominator(64)
    note.find("duration").text = str(int(quarters * _divisions_of(measure)))
    type_element = note.find("type")
    if type_element is not None:
        type_element.text = xml_type(quarters)


def _write_dots(note: ElementTree.Element, dots: int) -> None:
    """Write the augmentation dots of a note."""
    for element in note.findall("dot"):
        note.remove(element)
    for _ in range(dots):
        ElementTree.SubElement(note, "dot")


def add_note(
    musicxml: str,
    measure_number: str,
    *,
    step: str,
    octave: int,
    duration: float = 1.0,
    alter: int = 0,
    after_note_id: str | None = None,
) -> str:
    """Add a note to a measure, and return the new score."""
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    measure = _find_measure(root, measure_number)
    if measure is None:
        return musicxml
    divisions = _divisions_of(measure)
    quarters = Fraction(duration).limit_denominator(64)
    note = ElementTree.Element("note")
    note.set("id", f"n_{abs(hash((measure_number, step, octave, len(measure)))) % 100000:05d}")
    pitch = ElementTree.SubElement(note, "pitch")
    ElementTree.SubElement(pitch, "step").text = step
    if alter:
        ElementTree.SubElement(pitch, "alter").text = str(alter)
    ElementTree.SubElement(pitch, "octave").text = str(octave)
    ElementTree.SubElement(note, "duration").text = str(int(quarters * divisions))
    ElementTree.SubElement(note, "voice").text = "1"
    ElementTree.SubElement(note, "type").text = xml_type(quarters)
    position = _insert_position(measure, after_note_id)
    measure.insert(position, note)
    return ElementTree.tostring(root, encoding="unicode")


def delete_note(musicxml: str, note_id: str) -> str:
    """Remove a note, and return the new score."""
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    note = _note_of(root, note_id)
    if note is None:
        return musicxml
    for measure in root.findall(".//measure"):
        for element in measure.findall("note"):
            if element is note:
                measure.remove(element)
                return ElementTree.tostring(root, encoding="unicode")
    return musicxml


def _find_measure(root: ElementTree.Element, number: str) -> ElementTree.Element | None:
    """The measure with the given number."""
    for measure in root.findall(".//measure"):
        if measure.get("number") == number:
            return measure
    return None


def _insert_position(measure: ElementTree.Element, after_note_id: str | None) -> int:
    """Where a new note goes in a measure."""
    children = list(measure)
    if not after_note_id:
        return len(children)
    for index, child in enumerate(children):
        if child.get("id") == after_note_id:
            return index + 1
    return len(children)
