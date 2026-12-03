"""Turning the symbols on a page into notes.

The rules of `PROJECT.md` §4.3, Route A:

- a dot above a digit lifts it an octave; a dot below lowers it;
- the underlines under a digit are its duration — one is an eighth, two a
  sixteenth;
- the dash after a digit extends it by one beat;
- `0` is a rest;
- the barlines cut the page into measures.
"""

from fractions import Fraction

from app.convert.numbered import NumberedMeasure, NumberedNote
from app.omr_numbered.detect import Symbol

#: How far a symbol may reach from a digit to belong to it.
NEAR_PIXELS = 24

#: The duration of a digit with no underline.
BASE_DURATION = Fraction(1)


def assemble(symbols: list[Symbol], *, start_index: int = 1) -> list[NumberedMeasure]:
    """Assemble the symbols of one page into measures."""
    digits = [symbol for symbol in symbols if symbol.kind == "digit"]
    barlines = [symbol for symbol in symbols if symbol.kind == "barline"]
    measures: list[NumberedMeasure] = []
    for row in _rows(digits):
        for segment in _split_at_barlines(row, barlines):
            if not segment:
                continue
            measure = NumberedMeasure(index=start_index + len(measures))
            measure.notes = [_note_from(digit, symbols) for digit in segment]
            measures.append(measure)
    return measures


def _rows(digits: list[Symbol]) -> list[list[Symbol]]:
    """The rows of the page, top to bottom."""
    rows: list[list[Symbol]] = []
    for digit in sorted(digits, key=lambda symbol: (symbol.y, symbol.x)):
        for row in rows:
            if _same_row(row[0], digit):
                row.append(digit)
                break
        else:
            rows.append([digit])
    return rows


def _same_row(first: Symbol, digit: Symbol) -> bool:
    """Whether two symbols stand on the same line."""
    overlap = min(first.y + first.height, digit.y + digit.height) - max(first.y, digit.y)
    span = max(first.y + first.height, digit.y + digit.height) - min(first.y, digit.y)
    return overlap > span * 0.5


def _split_at_barlines(digits: list[Symbol], barlines: list[Symbol]) -> list[list[Symbol]]:
    """Cut a row into measures at the barlines."""
    segments: list[list[Symbol]] = [[]]
    for digit in sorted(digits, key=lambda symbol: symbol.x):
        if _barline_between(segments[-1], digit, barlines):
            segments.append([])
        segments[-1].append(digit)
    return segments


def _barline_between(digits: list[Symbol], digit: Symbol, barlines: list[Symbol]) -> bool:
    """Whether a barline stands between the previous digit and this one."""
    last_x = digits[-1].x if digits else digit.x
    return any(last_x < barline.center_x < digit.center_x for barline in barlines)


def _note_from(digit: Symbol, symbols: list[Symbol]) -> NumberedNote:
    """Build one note from a digit and the symbols around it."""
    return NumberedNote(
        id=f"n_{digit.x:05d}_{digit.y:05d}",
        degree=_degree_of(digit),
        octave=_octave_of(digit, symbols),
        duration=_duration_of(digit, symbols),
        dots=_dots_of(digit, symbols),
        confidence=digit.confidence,
        bbox=digit.bbox,
    )


def _degree_of(digit: Symbol) -> int:
    """The scale degree a digit stands for; `0` is a rest."""
    if not digit.text:
        return 0
    try:
        return int(digit.text)
    except ValueError:
        return 0


def _octave_of(digit: Symbol, symbols: list[Symbol]) -> int:
    """The octave the dot above or below the digit asks for."""
    for symbol in symbols:
        if symbol.kind != "dot" or not _overlaps_horizontally(digit, symbol):
            continue
        if symbol.y + symbol.height <= digit.y:
            return 1
        if symbol.y >= digit.y + digit.height:
            return -1
    return 0


def _duration_of(digit: Symbol, symbols: list[Symbol]) -> Fraction:
    """The duration of a digit: its underlines, plus the dash that extends it."""
    underlines = sum(
        1
        for symbol in symbols
        if symbol.kind == "underline"
        and _overlaps_horizontally(digit, symbol)
        and symbol.y >= digit.y + digit.height
    )
    duration = BASE_DURATION / Fraction(2) ** underlines
    if _is_extended(digit, symbols):
        duration += BASE_DURATION
    return duration


def _dots_of(digit: Symbol, symbols: list[Symbol]) -> int:
    """The augmentation dots beside the digit.

    An augmentation dot stands to the right of the digit, on its own line —
    the octave dots sit above and below it, on the digit's own column.
    """
    count = 0
    for symbol in symbols:
        if symbol.kind != "dot":
            continue
        if not digit.x + digit.width <= symbol.x <= digit.x + digit.width + NEAR_PIXELS:
            continue
        if symbol.y <= digit.y + digit.height and symbol.y + symbol.height >= digit.y:
            count += 1
    return count


def _is_extended(digit: Symbol, symbols: list[Symbol]) -> bool:
    """Whether a dash follows the digit."""
    for symbol in symbols:
        if symbol.kind != "dash":
            continue
        if digit.x + digit.width <= symbol.x <= digit.x + digit.width + NEAR_PIXELS * 2:
            return True
    return False


def _overlaps_horizontally(digit: Symbol, symbol: Symbol) -> bool:
    """Whether two symbols share the same column."""
    left = max(digit.x, symbol.x)
    right = min(digit.x + digit.width, symbol.x + symbol.width)
    return right - left > min(digit.width, symbol.width) / 2
