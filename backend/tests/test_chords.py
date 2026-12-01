"""Tests for the chord symbols and the key change."""

from xml.etree import ElementTree

from app.core.chords import parse_chord, transpose_chord
from app.transpose.key import change_key, transpose_chords

WITH_CHORD = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>4</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
      </attributes>
      <harmony><root><root-step>C</root-step></root><kind>major</kind></harmony>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""


def test_a_simple_chord_is_read_apart() -> None:
    chord = parse_chord("C")
    assert chord.root == "C"
    assert chord.quality == ""
    assert not chord.is_no_chord


def test_a_minor_chord_keeps_its_quality() -> None:
    assert parse_chord("Cm").quality == "m"


def test_an_advanced_quality_is_kept_whole() -> None:
    assert parse_chord("Cmaj7(#11)").quality == "maj7(#11)"
    assert parse_chord("C7(sus4)").quality == "7(sus4)"
    assert parse_chord("Cadd9").quality == "add9"


def test_a_slash_chord_has_a_bass() -> None:
    chord = parse_chord("C/E")
    assert chord.root == "C"
    assert chord.bass == "E"


def test_a_bracketed_chord_is_an_alternative() -> None:
    chord = parse_chord("(E)")
    assert chord.is_alternative
    assert chord.root == "E"


def test_no_chord_is_recognised() -> None:
    assert parse_chord("N.C.").is_no_chord


def test_a_transposed_chord_moves_its_root_and_keeps_its_quality() -> None:
    assert transpose_chord(parse_chord("Cmaj7(#11)"), 2, 2) == "Dmaj7(#11)"
    assert transpose_chord(parse_chord("C7(sus4)"), 2, 2) == "D7(sus4)"


def test_a_transposed_slash_chord_moves_both_ends() -> None:
    assert transpose_chord(parse_chord("C/E"), 2, 2) == "D/F#"


def test_no_chord_stays_no_chord() -> None:
    assert transpose_chord(parse_chord("N.C."), 3, 0) == "N.C."


def test_a_bracketed_chord_stays_bracketed() -> None:
    assert transpose_chord(parse_chord("(E)"), 2, 2) == "(F#)"


def test_the_chords_of_a_score_move_with_the_notes() -> None:
    moved = transpose_chords(WITH_CHORD, 2, 2)
    root = ElementTree.fromstring(moved).find(".//harmony/root/root-step")
    assert root is not None
    assert root.text == "D"


def test_changing_the_key_keeps_a_note_that_belongs_to_it() -> None:
    moved = change_key(WITH_CHORD, -3)
    root = ElementTree.fromstring(moved)
    assert root.findtext(".//key/fifths") == "-3"
    pitch = root.find(".//pitch")
    assert pitch is not None
    # C is natural in E flat major.
    assert pitch.findtext("step") == "C"
    assert pitch.find("alter") is None


def test_changing_the_key_respells_a_chromatic_note() -> None:
    sharp = WITH_CHORD.replace(
        "<step>C</step><octave>4</octave>", "<step>F</step><alter>1</alter><octave>4</octave>"
    )
    moved = change_key(sharp, -3)
    pitch = ElementTree.fromstring(moved).find(".//pitch")
    assert pitch is not None
    # F sharp becomes G flat in E flat major.
    assert pitch.findtext("step") == "G"
    assert pitch.findtext("alter") == "-1"


def test_changing_the_key_keeps_the_pitch() -> None:
    before = ElementTree.fromstring(WITH_CHORD).find(".//pitch")
    after = ElementTree.fromstring(change_key(WITH_CHORD, -3)).find(".//pitch")
    assert before is not None and after is not None
    assert before.findtext("octave") == after.findtext("octave")
