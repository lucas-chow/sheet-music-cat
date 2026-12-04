"""The ids of the notes in a score.

The annotation layer and the lyrics bind to a note by its id, so every note
needs one. A score that came from an engine carries none — the engine writes
the music, not the bookkeeping — so the ids are written on the way in.

The ids are derived from the position of the note in the score, so they are
the same every time the same score is read, and they stay the same when the
score is transposed or re-engraved.
"""

from xml.etree import ElementTree

from app.core.musicxml import parse_musicxml

#: The prefix of a written id, so an engine's id and a written one never
#: look alike.
ID_PREFIX = "s"


def with_note_ids(musicxml: str) -> str:
    """The score, with an id on every note that has none.

    A note that already carries an id keeps it: the ids a user has bound
    lyrics and annotations to must not move.
    """
    root = parse_musicxml(musicxml)
    if root is None:
        return musicxml
    for part_index, part in enumerate(root.findall(".//part")):
        for measure_index, measure in enumerate(part.findall("measure")):
            for note_index, note in enumerate(measure.findall("note")):
                if note.get("id"):
                    continue
                note.set("id", _make_id(part_index, measure_index, note_index))
    return ElementTree.tostring(root, encoding="unicode")


def _make_id(part_index: int, measure_index: int, note_index: int) -> str:
    """The id of one note, from where it sits in the score."""
    return f"{ID_PREFIX}_p{part_index}_m{measure_index}_n{note_index}"
