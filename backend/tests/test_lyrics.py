"""Tests for the binding of the lyrics to the notes."""

from app.convert.lyrics import LyricBox, NotePosition, align_lyrics


def _notes() -> list[NotePosition]:
    return [
        NotePosition("n_01", x=100, width=20),
        NotePosition("n_02", x=200, width=20),
        NotePosition("n_03", x=300, width=20),
    ]


def test_a_character_goes_to_the_note_under_it() -> None:
    boxes = [LyricBox("一", x=100, y=10, width=20)]
    lines = align_lyrics(boxes, _notes())
    assert len(lines) == 1
    assert lines[0].text == "一"
    assert lines[0].note_ids == ("n_01",)


def test_the_characters_of_one_note_make_one_line() -> None:
    boxes = [
        LyricBox("一", x=100, y=10, width=20),
        LyricBox("閃", x=200, y=10, width=20),
    ]
    lines = align_lyrics(boxes, _notes())
    assert [line.text for line in lines] == ["一", "閃"]
    assert [line.note_ids[0] for line in lines] == ["n_01", "n_02"]


def test_the_alignment_is_by_the_x_coordinate_not_by_the_order() -> None:
    # The second character stands over the first note: the order of the
    # characters is not what decides.
    boxes = [
        LyricBox("閃", x=100, y=10, width=20),
        LyricBox("一", x=200, y=10, width=20),
    ]
    lines = align_lyrics(boxes, _notes())
    assert lines[0].note_ids == ("n_01",)
    assert lines[1].note_ids == ("n_02",)


def test_the_nearest_note_wins() -> None:
    boxes = [LyricBox("一", x=290, y=10, width=20)]
    lines = align_lyrics(boxes, _notes())
    assert lines[0].note_ids == ("n_03",)


def test_an_indented_line_still_finds_its_notes() -> None:
    boxes = [LyricBox("一", x=290, y=10, width=20)]
    lines = align_lyrics(boxes, _notes())
    assert lines[0].text == "一"


def test_nothing_in_gives_nothing_out() -> None:
    assert align_lyrics([], _notes()) == []
    assert align_lyrics([LyricBox("一", x=100, y=10)], []) == []


def test_the_verse_is_kept() -> None:
    lines = align_lyrics([LyricBox("一", x=100, y=10, width=20)], _notes(), verse=2)
    assert lines[0].verse == 2
