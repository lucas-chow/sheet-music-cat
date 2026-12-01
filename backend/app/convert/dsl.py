r"""The numbered-notation text format.

The Vision LLM fallback speaks this format: it is plain text, so it can be
checked, diffed and searched before it becomes MusicXML (F9b, `PROJECT.md`
§5.3).

    1=C 4/4
    | 1 1 5 5 | 6 6 5 - | 4 4 3 3 | 2 2 1 - |
    lyric: 一 閃 一 閃 亮 晶 晶 | ...

The symbols:

| Written | Means |
|---|---|
| `1`–`7` | the scale degree; `0` is a rest |
| `_` after a digit | one duration underline — an eighth |
| `__` after a digit | two duration underlines — a sixteenth |
| `'` after a digit | a dot above — an octave up |
| `,` after a digit | a dot below — an octave down |
| `~` after a digit | an augmentation dot |
| `-` after a digit | the extension line — one more beat |
| `|` | a barline; `\|\|` is the final barline |
"""

import re
from fractions import Fraction

from app.convert.numbered import NumberedMeasure, NumberedNote, NumberedScore
from app.core.keys import TONIC_BY_FIFTHS

#: The key written as `1=X`, and the fifths count it means.
FIFTHS_BY_TONIC = {letter: fifths for fifths, letter in TONIC_BY_FIFTHS.items()}


class DslError(ValueError):
    """The text is not a numbered-notation score."""


def parse_dsl(text: str) -> NumberedScore:
    """Read a numbered-notation score from its text."""
    score = NumberedScore()
    measures: list[NumberedMeasure] = []
    counter = 0
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("lyric:"):
            _read_lyrics(line, measures)
            continue
        if "=" in line and "|" not in line:
            _read_header(line, score)
            continue
        counter = _read_measure(line, measures, score, counter)
    score.measures = measures
    return score


def _read_header(line: str, score: NumberedScore) -> None:
    """Read the key and the time signature."""
    for part in line.split():
        if "=" in part:
            _, _, value = part.partition("=")
            if value in FIFTHS_BY_TONIC:
                score.fifths = FIFTHS_BY_TONIC[value]
        elif "/" in part:
            score.time_signature = part


def _read_measure(
    line: str, measures: list[NumberedMeasure], score: NumberedScore, counter: int
) -> int:
    """Read one line of the notation, and return the note counter."""
    current = NumberedMeasure(index=len(measures) + 1)
    for token in re.findall(r"\|\||[^\s|]+|\|", line):
        if token == "|":
            if current.notes:
                measures.append(current)
                current = NumberedMeasure(index=len(measures) + 1)
            continue
        if token == "||":
            current.barline = "final"
            continue
        if token == "-":
            # The extension line stands on its own and extends the note before it.
            if current.notes:
                current.notes[-1].duration += 1
            continue
        counter += 1
        current.notes.append(_read_note(token, counter))
    if current.notes:
        measures.append(current)
    return counter


def _read_note(token: str, counter: int) -> NumberedNote:
    """Read one note."""
    if not token or not token[0].isdigit():
        raise DslError(f"not a note: {token}")
    digit = int(token[0])
    duration = Fraction(1)
    octave = 0
    dots = 0
    extended = False
    index = 1
    while index < len(token):
        mark = token[index]
        if mark == "_":
            duration /= 2
        elif mark == "'":
            octave += 1
        elif mark == ",":
            octave -= 1
        elif mark == "~":
            dots += 1
        elif mark == "-":
            extended = True
        else:
            raise DslError(f"not a symbol: {mark}")
        index += 1
    if extended:
        duration += 1
    return NumberedNote(
        id=f"n_{counter:03d}",
        degree=digit,
        octave=octave,
        duration=duration,
        dots=dots,
    )


def _read_lyrics(line: str, measures: list[NumberedMeasure]) -> None:
    """Read the lyric line, and bind it to the notes."""
    text = line.split(":", 1)[1] if ":" in line else ""
    notes = [note for measure in measures for note in measure.notes]
    for note, token in zip(notes, text.replace("|", " ").split(), strict=False):
        note.lyric = token


def to_dsl(score: NumberedScore) -> str:
    """Write a numbered-notation score as its text."""
    key = _tonic_of(score.fifths)
    lines = [f"1={key} {score.time_signature}"]
    measures: list[str] = []
    for measure in score.measures:
        notes = " ".join(_note_text(note) for note in measure.notes)
        measures.append(f"| {notes}")
    final = "||" if score.measures and score.measures[-1].barline == "final" else "|"
    lines.append(" ".join(measures) + f" {final}")
    lyrics = [note.lyric for measure in score.measures for note in measure.notes if note.lyric]
    if lyrics:
        lines.append("lyric: " + " ".join(lyrics))
    return "\n".join(lines) + "\n"


def _tonic_of(fifths: int) -> str:
    """The tonic of a key, as it is written."""
    return TONIC_BY_FIFTHS.get(fifths, "C")


def _note_text(note: NumberedNote) -> str:
    """One note, as it is written."""
    if note.degree == 0:
        text = "0"
    else:
        text = str(note.degree)
    duration = note.duration
    while duration < 1:
        duration *= 2
        text += "_"
    while duration > 1:
        # A duration longer than a beat is written as extensions.
        duration -= 1
        text += "-"
    if note.octave > 0:
        text += "'" * note.octave
    elif note.octave < 0:
        text += "," * -note.octave
    text += "~" * note.dots
    return text
