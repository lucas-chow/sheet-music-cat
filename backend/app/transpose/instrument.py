"""The written pitch and the sounding pitch.

A transposing instrument reads a different pitch from the page than it
sounds (PRJ-MUS-12). The `<transpose>` element of the MusicXML says which, and
this module moves the score between the two — respelling the notes for the key
they are in, so a written C on an alto sax sounds as an E flat and not as a D
sharp.
"""

from xml.etree import ElementTree

from app.core.instruments import Instrument, instrument_of
from app.core.keys import transpose_fifths
from app.core.musicxml import parse_musicxml
from app.core.pitch import Pitch, spell

#: The elements that follow the transpose inside the attributes.
AFTER_TRANSPOSE = ("directive", "measure-style")


def set_instrument(musicxml: str, name: str) -> str:
    """Write the transpose of an instrument into a score.

    A score with no music yet is left as it is.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    instrument = instrument_of(name)
    for attributes in root.findall(".//attributes"):
        for existing in attributes.findall("transpose"):
            attributes.remove(existing)
        if instrument.is_transposing:
            element = ElementTree.Element("transpose")
            if instrument.transpose_semitones:
                chromatic = ElementTree.SubElement(element, "chromatic")
                chromatic.text = str(instrument.transpose_semitones)
            if instrument.transpose_diatonic:
                diatonic = ElementTree.SubElement(element, "diatonic")
                diatonic.text = str(instrument.transpose_diatonic)
            if instrument.octave_change:
                octave = ElementTree.SubElement(element, "octave-change")
                octave.text = str(instrument.octave_change)
            _insert_transpose(attributes, element)
    return ElementTree.tostring(root, encoding="unicode")


def _insert_transpose(attributes: ElementTree.Element, element: ElementTree.Element) -> None:
    """Put the transpose where the MusicXML expects it.

    The order inside `<attributes>` is: clef, staff details, transpose,
    directive — so the transpose goes after the clef and before the directive.
    """
    position = len(attributes)
    for index, child in enumerate(attributes):
        if child.tag in AFTER_TRANSPOSE:
            position = index
            break
    attributes.insert(position, element)


def sounding_pitch(musicxml: str, instrument: Instrument) -> str:
    """The sounding pitch of a score written for a transposing instrument.

    The notes are spelled for the concert key, so a written C on an alto sax
    sounds as an E flat and not as a D sharp.
    """
    if not instrument.is_transposing:
        return musicxml
    semitones = _semitones(instrument)
    written_fifths = _fifths_of(musicxml)
    concert_fifths = transpose_fifths(written_fifths, semitones)
    return _move(musicxml, semitones, concert_fifths)


def written_pitch(musicxml: str, instrument: Instrument) -> str:
    """The written pitch of a score, from its sounding pitch."""
    if not instrument.is_transposing:
        return musicxml
    semitones = _semitones(instrument)
    concert_fifths = _fifths_of(musicxml)
    written_fifths = transpose_fifths(concert_fifths, -semitones)
    return _move(musicxml, -semitones, written_fifths)


def _semitones(instrument: Instrument) -> int:
    """How far the instrument sounds below the written pitch."""
    return instrument.transpose_semitones + instrument.octave_change * 12


def _fifths_of(musicxml: str) -> int:
    """The key signature of a score."""
    root = parse_musicxml(musicxml)
    if root is None:
        return 0
    element = root.find(".//key/fifths")
    return int(element.text) if element is not None and element.text else 0


def _move(musicxml: str, semitones: int, fifths: int) -> str:
    """Move every note by the given number of semitones, spelling it for the key.

    The key signature moves with the notes.

    A score with no music yet is left as it is.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    for element in root.findall(".//key/fifths"):
        element.text = str(fifths)
    for element in root.findall(".//pitch"):
        step = element.findtext("step", "C")
        alter = int(element.findtext("alter", "0"))
        octave = int(element.findtext("octave", "4"))
        pitch = Pitch(step=step, alter=alter, octave=octave)
        moved = pitch.midi + semitones
        letter, new_alter = spell(moved % 12, fifths)
        element.find("step").text = letter
        element.find("octave").text = str(moved // 12 - 1)
        alter_element = element.find("alter")
        if new_alter:
            if alter_element is None:
                alter_element = ElementTree.SubElement(element, "alter")
            alter_element.text = str(new_alter)
        elif alter_element is not None:
            element.remove(alter_element)
    return ElementTree.tostring(root, encoding="unicode")


def instrument_of_score(musicxml: str) -> str | None:
    """The instrument a score names, if it names one."""
    root = parse_musicxml(musicxml)
    if root is None:
        return None
    element = root.find(".//transpose")
    if element is None:
        return None
    chromatic = int(element.findtext("chromatic", "0"))
    octave = int(element.findtext("octave-change", "0"))
    if chromatic == -9 and octave == 0:
        return "alto_sax"
    if chromatic == 0 and octave == -1:
        return "guitar"
    return None
