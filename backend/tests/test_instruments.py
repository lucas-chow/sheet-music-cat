"""Tests for the transposing instruments."""

from xml.etree import ElementTree

from app.core.instruments import INSTRUMENTS
from app.transpose.instrument import (
    instrument_of_score,
    set_instrument,
    sounding_pitch,
    written_pitch,
)

SCORE = """<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>4</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
        <clef><sign>G</sign><line>2</line></clef>
      </attributes>
      <note id="n_01">
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>quarter</type>
      </note>
    </measure>
  </part>
</score-partwise>"""


def test_the_alto_sax_sounds_a_major_sixth_below_the_written_pitch() -> None:
    alto_sax = INSTRUMENTS["alto_sax"]
    assert alto_sax.transpose_semitones == -9
    assert alto_sax.transpose_diatonic == -5


def test_the_guitar_is_written_an_octave_above_the_sounding_pitch() -> None:
    guitar = INSTRUMENTS["guitar"]
    assert guitar.octave_change == -1


def test_the_transpose_element_is_written_into_the_attributes() -> None:
    moved = set_instrument(SCORE, "alto_sax")
    root = ElementTree.fromstring(moved)
    transpose = root.find(".//transpose")
    assert transpose is not None
    assert transpose.findtext("chromatic") == "-9"
    assert transpose.findtext("diatonic") == "-5"


def test_a_concert_instrument_has_no_transpose() -> None:
    moved = set_instrument(SCORE, "piano")
    assert ElementTree.fromstring(moved).find(".//transpose") is None


def test_the_transpose_sits_after_the_clef() -> None:
    moved = set_instrument(SCORE, "alto_sax")
    root = ElementTree.fromstring(moved)
    tags = [child.tag for child in root.find(".//attributes")]
    # The MusicXML order is clef, staff details, transpose, directive.
    assert tags.index("clef") < tags.index("transpose")


def test_the_sounding_pitch_is_below_the_written_pitch() -> None:
    alto_sax = INSTRUMENTS["alto_sax"]
    sounding = sounding_pitch(SCORE, alto_sax)
    pitch = ElementTree.fromstring(sounding).find(".//pitch")
    assert pitch is not None
    # C4 written sounds as E flat 3, and it is spelled that way.
    assert pitch.findtext("step") == "E"
    assert pitch.findtext("alter") == "-1"
    assert pitch.findtext("octave") == "3"


def test_the_written_pitch_comes_back() -> None:
    alto_sax = INSTRUMENTS["alto_sax"]
    sounding = sounding_pitch(SCORE, alto_sax)
    written = written_pitch(sounding, alto_sax)
    pitch = ElementTree.fromstring(written).find(".//pitch")
    assert pitch is not None
    assert pitch.findtext("step") == "C"
    assert pitch.findtext("octave") == "4"


def test_a_concert_instrument_sounds_as_it_is_written() -> None:
    piano = INSTRUMENTS["piano"]
    assert sounding_pitch(SCORE, piano) == SCORE


def test_the_instrument_of_a_score_is_read_back() -> None:
    assert instrument_of_score(set_instrument(SCORE, "alto_sax")) == "alto_sax"
    assert instrument_of_score(set_instrument(SCORE, "guitar")) == "guitar"
    assert instrument_of_score(SCORE) is None
