"""The numbered-notation model and its conversion to and from MusicXML.

The numbered notation is relative: a digit is a scale degree, and the key
signature gives the pitch (PRJ-MUS-02). The conversion resolves the degrees
into absolute pitches and back, which is what the round trip test proves
(PRJ-MUS-04).
"""

from dataclasses import dataclass, field
from fractions import Fraction
from xml.etree import ElementTree

from app.core.duration import xml_type
from app.core.musicxml import parse_musicxml
from app.core.pitch import Pitch, degree_pitch

#: The divisions used in the generated MusicXML: a sixteenth is one division.
DIVISIONS = 4

#: The accidentals the notation uses.
ACCIDENTAL_ALTER = {"#": 1, "b": -1, "natural": 0}


@dataclass
class NumberedNote:
    """One note of the numbered notation."""

    id: str
    degree: int
    octave: int = 0
    duration: Fraction = Fraction(1)
    dots: int = 0
    accidental: str | None = None
    tie: bool = False
    slur_start: bool = False
    slur_stop: bool = False
    chord: str | None = None
    lyric: str | None = None
    confidence: float | None = None
    bbox: tuple[int, int, int, int] | None = None

    @property
    def is_rest(self) -> bool:
        """Whether the note is a rest — the digit `0`."""
        return self.degree == 0


@dataclass
class NumberedMeasure:
    """One measure of the numbered notation."""

    index: int
    notes: list[NumberedNote] = field(default_factory=list)
    barline: str = "single"
    time_signature: str | None = None
    rehearsal_mark: str | None = None
    tempo: int | None = None


@dataclass
class NumberedScore:
    """A whole score in the numbered notation."""

    measures: list[NumberedMeasure] = field(default_factory=list)
    fifths: int = 0
    time_signature: str = "4/4"
    title: str | None = None
    composer: str | None = None


def _pitch_for(note: NumberedNote, fifths: int) -> Pitch:
    """The absolute pitch of a numbered note."""
    pitch = degree_pitch(fifths, note.degree, note.octave)
    if note.accidental is None:
        return pitch
    alter = ACCIDENTAL_ALTER[note.accidental]
    if alter == pitch.alter:
        return pitch
    return Pitch(step=pitch.step, alter=alter, octave=pitch.octave)


def _add_pitch_element(parent: ElementTree.Element, pitch: Pitch) -> None:
    """Write a pitch into a note element."""
    element = ElementTree.SubElement(parent, "pitch")
    ElementTree.SubElement(element, "step").text = pitch.step
    if pitch.alter:
        ElementTree.SubElement(element, "alter").text = str(pitch.alter)
    ElementTree.SubElement(element, "octave").text = str(pitch.octave)


def _add_attributes(measure: ElementTree.Element, score: NumberedScore, first: bool) -> None:
    """Write the key, the time signature and the divisions into a measure."""
    attributes = ElementTree.SubElement(measure, "attributes")
    if first:
        ElementTree.SubElement(attributes, "divisions").text = str(DIVISIONS)
        key = ElementTree.SubElement(attributes, "key")
        ElementTree.SubElement(key, "fifths").text = str(score.fifths)
        time = ElementTree.SubElement(attributes, "time")
        beats, _, beat_type = score.time_signature.partition("/")
        ElementTree.SubElement(time, "beats").text = beats
        ElementTree.SubElement(time, "beat-type").text = beat_type
        clef = ElementTree.SubElement(attributes, "clef")
        ElementTree.SubElement(clef, "sign").text = "G"
        ElementTree.SubElement(clef, "line").text = "2"
    else:
        ElementTree.SubElement(attributes, "divisions").text = str(DIVISIONS)


def _add_note_element(measure: ElementTree.Element, note: NumberedNote, fifths: int) -> None:
    """Write one note into a measure."""
    element = ElementTree.SubElement(measure, "note")
    element.set("id", note.id)
    if note.is_rest:
        ElementTree.SubElement(element, "rest")
    else:
        _add_pitch_element(element, _pitch_for(note, fifths))
    ElementTree.SubElement(element, "duration").text = str(int(note.duration * DIVISIONS))
    if note.tie:
        ElementTree.SubElement(element, "tie", {"type": "start"})
    ElementTree.SubElement(element, "voice").text = "1"
    ElementTree.SubElement(element, "type").text = xml_type(note.duration)
    for _ in range(note.dots):
        ElementTree.SubElement(element, "dot")
    if note.slur_start:
        slur = ElementTree.SubElement(element, "slur", {"type": "start"})
        slur.set("number", "1")
    if note.slur_stop:
        slur = ElementTree.SubElement(element, "slur", {"type": "stop"})
        slur.set("number", "1")
    if note.lyric:
        lyric = ElementTree.SubElement(element, "lyric", {"number": "1"})
        ElementTree.SubElement(lyric, "text").text = note.lyric


def _add_harmony(measure: ElementTree.Element, chord: str) -> None:
    """Write a chord symbol before the note it belongs to."""
    harmony = ElementTree.SubElement(measure, "harmony")
    root = ElementTree.SubElement(harmony, "root")
    ElementTree.SubElement(root, "root-step").text = chord[0]
    if len(chord) > 1 and chord[1] in "#b":
        ElementTree.SubElement(root, "root-alter").text = "1" if chord[1] == "#" else "-1"


def _add_barline(measure: ElementTree.Element, barline: str) -> None:
    """Write the barline at the end of a measure."""
    if barline == "single":
        return
    element = ElementTree.SubElement(measure, "barline", {"location": "right"})
    style = "light-heavy" if barline == "final" else "light-light"
    ElementTree.SubElement(element, "bar-style").text = style


def numbered_to_musicxml(score: NumberedScore) -> str:
    """Convert a numbered score into MusicXML (PRJ-MUS-01)."""
    root = ElementTree.Element("score-partwise", {"version": "4.0"})
    part_list = ElementTree.SubElement(root, "part-list")
    score_part = ElementTree.SubElement(part_list, "score-part", {"id": "P1"})
    ElementTree.SubElement(score_part, "part-name").text = "Music"
    part = ElementTree.SubElement(root, "part", {"id": "P1"})
    for index, measure in enumerate(score.measures):
        element = ElementTree.SubElement(part, "measure", {"number": str(measure.index)})
        _add_attributes(element, score, first=index == 0)
        for note in measure.notes:
            if note.chord:
                _add_harmony(element, note.chord)
            _add_note_element(element, note, score.fifths)
        _add_barline(element, measure.barline)
    return ElementTree.tostring(root, encoding="unicode")


def _fifths_of(root: ElementTree.Element) -> int:
    """The key signature of a parsed score."""
    element = root.find(".//key/fifths")
    return int(element.text) if element is not None and element.text else 0


def _time_signature_of(root: ElementTree.Element) -> str:
    """The time signature of a parsed score."""
    element = root.find(".//time")
    if element is None:
        return "4/4"
    beats = element.findtext("beats", "4")
    beat_type = element.findtext("beat-type", "4")
    return f"{beats}/{beat_type}"


def _degree_of(pitch: Pitch, fifths: int) -> tuple[int, int, str | None]:
    """The numbered degree of an absolute pitch, with its octave offset.

    Returns the degree, the octave offset and the accidental when the note is
    not the plain degree of the key.
    """
    for index in range(1, 8):
        base = degree_pitch(fifths, index, 0)
        if base.step == pitch.step and base.alter == pitch.alter:
            octave_offset = pitch.octave - base.octave
            return index, octave_offset, None
        if base.step == pitch.step:
            accidental = "#" if pitch.alter > base.alter else "b"
            octave_offset = pitch.octave - base.octave
            return index, octave_offset, accidental
    return 0, 0, None


def musicxml_to_numbered(musicxml: str) -> NumberedScore:
    """Convert MusicXML into the numbered notation (PRJ-MUS-04).

    A score with no music yet has no measures.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return NumberedScore()
    fifths = _fifths_of(root)
    score = NumberedScore(fifths=fifths, time_signature=_time_signature_of(root))
    divisions = int(root.findtext(".//divisions", "1"))
    for measure_element in root.findall(".//measure"):
        measure = NumberedMeasure(index=int(measure_element.get("number", "0")))
        for note_element in measure_element.findall("note"):
            measure.notes.append(_note_from_xml(note_element, fifths, divisions))
        barline = measure_element.find("barline/bar-style")
        if barline is not None and barline.text in {"light-light", "light-heavy"}:
            measure.barline = "final" if barline.text == "light-heavy" else "double"
        score.measures.append(measure)
    return score


def _note_from_xml(element: ElementTree.Element, fifths: int, divisions: int) -> NumberedNote:
    """Read one note of a MusicXML measure."""
    note_id = element.get("id", "")
    duration_element = element.findtext("duration")
    duration = Fraction(int(duration_element or 0), divisions) if divisions else Fraction(0)
    if element.find("rest") is not None:
        return NumberedNote(id=note_id, degree=0, duration=duration)
    pitch_element = element.find("pitch")
    if pitch_element is None:
        return NumberedNote(id=note_id, degree=0, duration=duration)
    step = pitch_element.findtext("step", "C")
    alter = int(pitch_element.findtext("alter", "0"))
    octave = int(pitch_element.findtext("octave", "4"))
    pitch = Pitch(step=step, alter=alter, octave=octave)
    degree, octave_offset, accidental = _degree_of(pitch, fifths)
    return NumberedNote(
        id=note_id,
        degree=degree,
        octave=octave_offset,
        duration=duration,
        dots=len(element.findall("dot")),
        accidental=accidental,
        tie=element.find("tie") is not None,
    )
