"""Tests for the music-theory grammar checker.

A checker that never fails has not been tested (DEV-TEST-08).
"""

from app.grammar.checks import check_measure_beats, check_pitch_jumps, check_structure


def _note(step: str, octave: int = 4, note_id: str = "n_01", length: int = 4) -> str:
    return (
        f'      <note id="{note_id}"><pitch><step>{step}</step><octave>{octave}</octave>'
        f"</pitch><duration>{length}</duration><type>quarter</type></note>"
    )


def _score(measures: list[str], *, fifths: int = 0, beats: str = "4", beat_type: str = "4") -> str:
    """A score with the given measures."""
    body = "\n".join(
        f'    <measure number="{index}">\n'
        f"      <attributes><divisions>4</divisions>"
        f"<key><fifths>{fifths}</fifths></key>"
        f"<time><beats>{beats}</beats><beat-type>{beat_type}</beat-type></time></attributes>\n"
        f"{measure}\n"
        f"    </measure>"
        for index, measure in enumerate(measures, start=1)
    )
    return f"""<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
{body}
  </part>
</score-partwise>"""


def _four_quarter_notes() -> str:
    return "\n".join(_note("C", note_id=f"n_{index}") for index in range(4))


def test_a_measure_with_the_wrong_number_of_beats_is_flagged() -> None:
    score = _score([_four_quarter_notes(), _note("C", note_id="n_09"), _four_quarter_notes()])
    issues = check_measure_beats(score)
    assert issues
    assert issues[0].kind == "beat_count"
    assert issues[0].measure == "2"


def test_a_measure_with_the_right_number_of_beats_is_not_flagged() -> None:
    score = _score([_four_quarter_notes(), _four_quarter_notes()])
    assert check_measure_beats(score) == []


def test_an_upbeat_is_excused() -> None:
    score = _score([_note("C"), _four_quarter_notes()])
    assert check_measure_beats(score) == []


def test_the_last_measure_may_be_short() -> None:
    score = _score([_four_quarter_notes(), _note("C", note_id="n_09")])
    assert check_measure_beats(score) == []


def test_a_two_octave_jump_is_flagged() -> None:
    score = _score([_note("C", 4, "n_01") + "\n" + _note("C", 6, "n_02")])
    issues = check_pitch_jumps(score)
    assert issues
    assert issues[0].kind == "pitch_jump"
    assert issues[0].note_id == "n_02"


def test_a_step_is_not_flagged() -> None:
    score = _score([_note("C", 4, "n_01") + "\n" + _note("D", 4, "n_02")])
    assert check_pitch_jumps(score) == []


def test_an_unmatched_repeat_sign_is_flagged() -> None:
    measure = (
        _four_quarter_notes()
        + '\n      <barline location="left"><bar-style>heavy-light</bar-style>'
        '<repeat direction="forward"/></barline>'
    )
    score = _score([measure, _four_quarter_notes()])
    issues = check_structure(score)
    assert any(issue.kind == "structure" for issue in issues)


def test_a_matched_repeat_sign_is_not_flagged() -> None:
    measure = (
        _four_quarter_notes()
        + '\n      <barline location="left"><bar-style>heavy-light</bar-style>'
        '<repeat direction="forward"/></barline>'
    )
    closing = (
        _four_quarter_notes()
        + '\n      <barline location="right"><bar-style>light-heavy</bar-style>'
        '<repeat direction="backward"/></barline>'
    )
    score = _score([measure, closing])
    assert not [issue for issue in check_structure(score) if "repeat" in issue.detail]


def test_a_clean_score_has_no_issues() -> None:
    score = _score([_four_quarter_notes(), _four_quarter_notes()])
    assert check_structure(score) == []
