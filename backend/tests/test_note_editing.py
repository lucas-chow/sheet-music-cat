"""Tests for the note editing."""

from xml.etree import ElementTree

from app.convert.notes import add_note, delete_note, update_note

SCORE = """<score-partwise version="4.0">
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
    </measure>
  </part>
</score-partwise>"""


def _notes(musicxml: str) -> list[ElementTree.Element]:
    return ElementTree.fromstring(musicxml).findall(".//note")


def test_the_pitch_of_a_note_changes() -> None:
    moved = update_note(SCORE, "n_01", step="G", octave=4)
    pitch = ElementTree.fromstring(moved).find(".//note/pitch")
    assert pitch is not None
    assert pitch.findtext("step") == "G"


def test_the_octave_of_a_note_changes() -> None:
    moved = update_note(SCORE, "n_01", octave=5)
    pitch = ElementTree.fromstring(moved).find(".//note/pitch")
    assert pitch is not None
    assert pitch.findtext("octave") == "5"


def test_the_accidental_of_a_note_changes() -> None:
    moved = update_note(SCORE, "n_01", step="F", alter=1)
    pitch = ElementTree.fromstring(moved).find(".//note/pitch")
    assert pitch is not None
    assert pitch.findtext("alter") == "1"


def test_the_duration_of_a_note_changes_with_its_type() -> None:
    moved = update_note(SCORE, "n_01", duration=0.5)
    note = ElementTree.fromstring(moved).find(".//note")
    assert note is not None
    assert note.findtext("duration") == "2"
    assert note.findtext("type") == "eighth"


def test_the_dots_of_a_note_change() -> None:
    moved = update_note(SCORE, "n_01", dots=1)
    note = ElementTree.fromstring(moved).find(".//note")
    assert note is not None
    assert len(note.findall("dot")) == 1


def test_an_unknown_note_is_left_alone() -> None:
    assert update_note(SCORE, "n_missing", step="G") == SCORE


def test_a_note_is_added_to_a_measure() -> None:
    moved = add_note(SCORE, "1", step="G", octave=4)
    notes = _notes(moved)
    assert len(notes) == 3
    assert notes[-1].findtext("pitch/step") == "G"


def test_a_note_is_added_after_another_one() -> None:
    moved = add_note(SCORE, "1", step="G", octave=4, after_note_id="n_01")
    notes = _notes(moved)
    assert notes[1].findtext("pitch/step") == "G"


def test_an_unknown_measure_is_left_alone() -> None:
    assert add_note(SCORE, "9", step="G", octave=4) == SCORE


def test_a_note_is_removed() -> None:
    moved = delete_note(SCORE, "n_01")
    notes = _notes(moved)
    assert len(notes) == 1
    assert notes[0].get("id") == "n_02"


def test_removing_an_unknown_note_is_left_alone() -> None:
    assert delete_note(SCORE, "n_missing") == SCORE
