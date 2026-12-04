"""Tests for the note ids of a score."""

from app.convert.note_ids import with_note_ids

MUSICXML = """<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>1</divisions><key><fifths>0</fifths></key></attributes>
      <note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note><pitch><step>D</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
    <measure number="2">
      <note><pitch><step>E</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
  </part>
</score-partwise>"""


def test_every_note_gets_an_id() -> None:
    from xml.etree import ElementTree

    root = ElementTree.fromstring(with_note_ids(MUSICXML))
    notes = root.findall(".//note")
    assert len(notes) == 3
    assert all(note.get("id") for note in notes)


def test_the_ids_are_different_from_each_other() -> None:
    from xml.etree import ElementTree

    root = ElementTree.fromstring(with_note_ids(MUSICXML))
    ids = [note.get("id") for note in root.findall(".//note")]
    assert len(set(ids)) == len(ids)


def test_the_same_score_gives_the_same_ids() -> None:
    from xml.etree import ElementTree

    first = ElementTree.fromstring(with_note_ids(MUSICXML)).findall(".//note")
    second = ElementTree.fromstring(with_note_ids(MUSICXML)).findall(".//note")
    assert [note.get("id") for note in first] == [note.get("id") for note in second]


def test_an_id_that_is_there_is_kept() -> None:
    from xml.etree import ElementTree

    with_id = MUSICXML.replace(
        "<note><pitch><step>C</step>",
        '<note id="n_01"><pitch><step>C</step>',
    )
    root = ElementTree.fromstring(with_note_ids(with_id))
    assert root.findall(".//note")[0].get("id") == "n_01"


def test_a_score_with_no_musicxml_is_left_alone() -> None:
    assert with_note_ids("") == ""


def test_the_annotations_of_a_score_still_find_their_note() -> None:
    from app.convert.notes import update_note

    stamped = with_note_ids(MUSICXML)
    from xml.etree import ElementTree

    root = ElementTree.fromstring(stamped)
    note_id = root.findall(".//note")[0].get("id")
    changed = update_note(stamped, note_id, octave=5, duration=1, dots=0)
    updated = ElementTree.fromstring(changed).findall(".//note")[0]
    assert updated.get("id") == note_id
    assert updated.findtext("pitch/octave") == "5"
