"""Tests for the transposition of a MusicXML document."""

from xml.etree import ElementTree

from app.core.pitch import Pitch
from app.transpose.pitch import transpose_musicxml

MUSICXML = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>4</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
      </attributes>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
      <note id="n_02">
        <pitch><step>E</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
      <note id="n_03">
        <pitch><step>G</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""


def _pitches(musicxml: str) -> list[tuple[str, int, int]]:
    root = ElementTree.fromstring(musicxml)
    result = []
    for element in root.findall(".//pitch"):
        result.append(
            (
                element.findtext("step", "C"),
                int(element.findtext("alter", "0")),
                int(element.findtext("octave", "4")),
            )
        )
    return result


def test_transposing_up_two_semitones_moves_every_pitch() -> None:
    moved = transpose_musicxml(MUSICXML, 2)
    # D major: the F becomes an F sharp.
    assert _pitches(moved) == [("D", 0, 4), ("F", 1, 4), ("A", 0, 4)]


def test_transposing_down_one_semitone_moves_to_the_key_below() -> None:
    moved = transpose_musicxml(MUSICXML, -1)
    assert _pitches(moved)[0] == ("B", 0, 3)


def test_the_key_signature_follows_the_transposition() -> None:
    moved = transpose_musicxml(MUSICXML, 2)
    root = ElementTree.fromstring(moved)
    assert root.findtext(".//key/fifths") == "2"


def test_transposing_down_three_semitones_moves_to_a_major() -> None:
    # A minor third down from C major is A major: the closest key.
    moved = transpose_musicxml(MUSICXML, -3)
    root = ElementTree.fromstring(moved)
    assert root.findtext(".//key/fifths") == "3"
    assert _pitches(moved) == [("A", 0, 3), ("C", 1, 4), ("E", 0, 4)]


def test_the_note_ids_survive_the_transposition() -> None:
    moved = transpose_musicxml(MUSICXML, 2)
    root = ElementTree.fromstring(moved)
    assert [note.get("id") for note in root.findall(".//note")] == ["n_01", "n_02", "n_03"]


def test_the_durations_are_untouched() -> None:
    moved = transpose_musicxml(MUSICXML, 5)
    root = ElementTree.fromstring(moved)
    assert [note.findtext("duration") for note in root.findall(".//note")] == ["4", "4", "4"]


def test_a_transposition_that_crosses_the_octave_moves_the_octave() -> None:
    moved = transpose_musicxml(MUSICXML, 1)
    assert _pitches(moved)[2] == ("A", -1, 4)


def test_the_printed_accidental_follows_the_pitch() -> None:
    musicxml = MUSICXML.replace(
        "<pitch><step>C</step><octave>4</octave></pitch>",
        "<pitch><step>C</step><alter>1</alter><octave>4</octave></pitch>",
    ).replace("<type>quarter</type>", "<accidental>sharp</accidental><type>quarter</type>")
    moved = transpose_musicxml(musicxml, 1)
    root = ElementTree.fromstring(moved)
    accidental = root.find(".//accidental")
    assert accidental is not None
    assert accidental.text == "flat"


def test_a_transposed_pitch_is_the_right_midi_number() -> None:
    moved = transpose_musicxml(MUSICXML, 2)
    root = ElementTree.fromstring(moved)
    element = root.find(".//pitch")
    pitch = Pitch(
        step=element.findtext("step", "C"),
        alter=int(element.findtext("alter", "0")),
        octave=int(element.findtext("octave", "4")),
    )
    assert pitch.midi == 62
