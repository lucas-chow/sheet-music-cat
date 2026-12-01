"""Binding the lyrics to the notes.

The lyrics of a recognised score are aligned by the X coordinate of every
character, not by the order the characters come in: a line that starts late,
or a verse that is indented, still belongs to the notes under it (F7).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LyricBox:
    """One character of recognised text, and where it stands."""

    text: str
    x: float
    y: float
    width: float = 0.0

    @property
    def center_x(self) -> float:
        """The middle of the character."""
        return self.x + self.width / 2


@dataclass(frozen=True)
class NotePosition:
    """Where a note stands, so a character can be bound to it."""

    note_id: str
    x: float
    width: float = 0.0

    @property
    def center_x(self) -> float:
        """The middle of the note."""
        return self.x + self.width / 2


@dataclass(frozen=True)
class LyricLine:
    """One line of lyrics, bound to the notes it belongs to."""

    verse: int
    text: str
    note_ids: tuple[str, ...]
    position: int


def align_lyrics(
    boxes: list[LyricBox], notes: list[NotePosition], *, verse: int = 1
) -> list[LyricLine]:
    """Bind the recognised characters to the notes under them.

    Every character goes to the note whose middle is nearest to the middle of
    the character; the characters of one line are gathered into a line, in the
    order they were read.
    """
    if not boxes or not notes:
        return []
    ordered_notes = sorted(notes, key=lambda note: note.x)
    bound: list[tuple[str, str]] = []
    for box in sorted(boxes, key=lambda entry: (entry.y, entry.x)):
        note = min(ordered_notes, key=lambda entry: abs(entry.center_x - box.center_x))
        bound.append((note.note_id, box.text))
    lines: list[LyricLine] = []
    current_note = ""
    current_text = ""
    for note_id, text in bound:
        if current_note and note_id != current_note:
            lines.append(
                LyricLine(
                    verse=verse,
                    text=current_text,
                    note_ids=(current_note,),
                    position=len(lines),
                )
            )
            current_text = ""
        current_note = note_id
        current_text += text
    if current_note:
        lines.append(
            LyricLine(verse=verse, text=current_text, note_ids=(current_note,), position=len(lines))
        )
    return lines
