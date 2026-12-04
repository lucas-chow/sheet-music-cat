"""Tests for the conversion between the numbered notation and MusicXML."""

from fractions import Fraction

from app.convert.numbered import (
    NumberedMeasure,
    NumberedNote,
    NumberedScore,
    musicxml_to_numbered,
    numbered_to_musicxml,
)
from app.core.pitch import Pitch


def _score() -> NumberedScore:
    """A short score in the numbered notation."""
    return NumberedScore(
        fifths=0,
        time_signature="4/4",
        measures=[
            NumberedMeasure(
                index=1,
                notes=[
                    NumberedNote(id="n_01", degree=1, duration=Fraction(1)),
                    NumberedNote(id="n_02", degree=3, duration=Fraction(1, 2)),
                    NumberedNote(id="n_03", degree=5, duration=Fraction(1, 2)),
                    NumberedNote(id="n_04", degree=1, octave=1, duration=Fraction(1)),
                ],
            ),
            NumberedMeasure(
                index=2,
                notes=[
                    NumberedNote(id="n_05", degree=7, duration=Fraction(1)),
                    NumberedNote(id="n_06", degree=0, duration=Fraction(1)),
                    NumberedNote(id="n_07", degree=6, duration=Fraction(1)),
                    NumberedNote(id="n_08", degree=5, duration=Fraction(1)),
                ],
            ),
        ],
    )


def test_the_musicxml_carries_the_key_and_the_time_signature() -> None:
    musicxml = numbered_to_musicxml(_score())
    assert "<fifths>0</fifths>" in musicxml
    assert "<beats>4</beats>" in musicxml
    assert "<beat-type>4</beat-type>" in musicxml


def test_the_note_ids_survive_the_conversion() -> None:
    musicxml = numbered_to_musicxml(_score())
    assert 'id="n_01"' in musicxml
    assert 'id="n_08"' in musicxml


def test_a_degree_becomes_the_pitch_of_the_key() -> None:
    musicxml = numbered_to_musicxml(_score())
    assert "<step>C</step>" in musicxml
    assert "<step>E</step>" in musicxml


def test_the_round_trip_keeps_the_degrees() -> None:
    original = _score()
    converted = musicxml_to_numbered(numbered_to_musicxml(original))

    assert [note.degree for note in converted.measures[0].notes] == [1, 3, 5, 1]
    assert [note.degree for note in converted.measures[1].notes] == [7, 0, 6, 5]


def test_the_round_trip_keeps_the_octaves() -> None:
    original = _score()
    converted = musicxml_to_numbered(numbered_to_musicxml(original))
    assert converted.measures[0].notes[3].octave == 1


def test_the_round_trip_keeps_the_durations() -> None:
    original = _score()
    converted = musicxml_to_numbered(numbered_to_musicxml(original))
    assert converted.measures[0].notes[1].duration == Fraction(1, 2)
    assert converted.measures[0].notes[0].duration == Fraction(1)


def test_a_rest_stays_a_rest() -> None:
    original = _score()
    converted = musicxml_to_numbered(numbered_to_musicxml(original))
    assert converted.measures[1].notes[1].degree == 0


def test_the_round_trip_keeps_the_key() -> None:
    score = _score()
    score.fifths = -3
    converted = musicxml_to_numbered(numbered_to_musicxml(score))
    assert converted.fifths == -3


def test_a_chromatic_note_keeps_its_accidental() -> None:
    score = NumberedScore(
        fifths=0,
        measures=[
            NumberedMeasure(
                index=1,
                notes=[
                    NumberedNote(id="n_01", degree=4, accidental="#", duration=Fraction(1)),
                ],
            )
        ],
    )
    converted = musicxml_to_numbered(numbered_to_musicxml(score))
    note = converted.measures[0].notes[0]
    assert note.degree == 4
    assert note.accidental == "#"


def test_a_flat_key_spells_its_own_notes() -> None:
    score = NumberedScore(
        fifths=-2,
        measures=[
            NumberedMeasure(
                index=1,
                notes=[NumberedNote(id="n_01", degree=1, duration=Fraction(1))],
            )
        ],
    )
    musicxml = numbered_to_musicxml(score)
    assert "<step>B</step>" in musicxml
    assert "<alter>-1</alter>" in musicxml


def test_the_pitch_of_a_degree_is_the_key_s_pitch() -> None:
    score = NumberedScore(
        fifths=1,
        measures=[
            NumberedMeasure(
                index=1,
                notes=[NumberedNote(id="n_01", degree=7, duration=Fraction(1))],
            )
        ],
    )
    musicxml = numbered_to_musicxml(score)
    assert "<step>F</step>" in musicxml
    assert "<alter>1</alter>" in musicxml


def test_a_chord_symbol_is_written_before_its_note() -> None:
    score = NumberedScore(
        fifths=0,
        measures=[
            NumberedMeasure(
                index=1,
                notes=[
                    NumberedNote(id="n_01", degree=1, duration=Fraction(1), chord="C"),
                ],
            )
        ],
    )
    musicxml = numbered_to_musicxml(score)
    assert musicxml.index("<harmony>") < musicxml.index("<note ")


def test_the_musicxml_is_well_formed() -> None:
    from xml.etree import ElementTree

    root = ElementTree.fromstring(numbered_to_musicxml(_score()))
    assert root.tag == "score-partwise"
    assert len(root.findall(".//measure")) == 2


def test_a_pitch_written_by_hand_is_read_back() -> None:
    musicxml = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>4</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
      </attributes>
      <note id="n_01">
        <pitch><step>E</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""
    converted = musicxml_to_numbered(musicxml)
    note = converted.measures[0].notes[0]
    assert note.degree == 3
    assert note.octave == 0
    assert note.duration == Fraction(1)
    assert Pitch("E", 0, 4).midi == 64
