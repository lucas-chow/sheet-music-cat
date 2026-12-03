"""The music-theory grammar checker.

The rules are in `docs/project/music-rules.md` (PRJ-MUS-08): a measure whose
beats do not add up, a pitch jump of two octaves, an unmatched repeat sign —
each of them is reported, and the offending item is marked low-confidence.

The measure and structure checks read the score with music21; the pitch-jump
check reads the XML, because only there does the note id survive and the
correction interface has to point at the note.
"""

from dataclasses import dataclass

from music21 import converter, stream

from app.core.musicxml import parse_musicxml


@dataclass(frozen=True)
class Issue:
    """One problem the checker found."""

    kind: str
    detail: str
    measure: str | None = None
    note_id: str | None = None


def _measures(musicxml: str) -> list[stream.Measure]:
    """The measures of a score, in order."""
    parsed = converter.parse(musicxml, format="musicxml")
    measures: list[stream.Measure] = []
    for part in parsed.parts:
        measures.extend(part.getElementsByClass(stream.Measure))
    return measures


def _time_signature_of(measure: stream.Measure) -> str:
    """The time signature in force at a measure."""
    signatures = measure.getElementsByClass("TimeSignature")
    if signatures:
        return signatures[0].ratioString
    return "4/4"


def check_measure_beats(musicxml: str) -> list[Issue]:
    """Measures whose length does not match their time signature.

    The first measure (an upbeat) and the last one (an ending) are excused.
    """
    issues: list[Issue] = []
    measures = _measures(musicxml)
    for index, measure in enumerate(measures):
        beats, _, beat_type = _time_signature_of(measure).partition("/")
        try:
            expected = int(beats) * 4 / int(beat_type)
        except (ValueError, ZeroDivisionError):
            continue
        actual = float(sum(note.duration.quarterLength for note in measure.notes))
        if abs(actual - expected) < 0.01:
            continue
        if index == 0 and actual < expected:
            continue
        if index == len(measures) - 1:
            continue
        issues.append(
            Issue(
                kind="beat_count",
                detail=(
                    f"measure {measure.number} holds {actual:g} quarter notes, "
                    f"the time signature {beats}/{beat_type} needs {expected:g}"
                ),
                measure=str(measure.number),
            )
        )
    return issues


def _pitches_in_order(musicxml: str) -> list[tuple[str | None, int]]:
    """Every pitched note of a score, in document order, with its id."""
    root = parse_musicxml(musicxml)
    if root is None:
        return []
    found: list[tuple[str | None, int]] = []
    for element in root.findall(".//note"):
        pitch = element.find("pitch")
        if pitch is None:
            found.append((None, 0))
            continue
        step = pitch.findtext("step", "C")
        alter = int(pitch.findtext("alter", "0"))
        octave = int(pitch.findtext("octave", "4"))
        from app.core.pitch import BASE_PITCH_CLASSES

        midi = (octave + 1) * 12 + (BASE_PITCH_CLASSES[step] + alter) % 12
        found.append((element.get("id"), midi))
    return found


def check_pitch_jumps(musicxml: str) -> list[Issue]:
    """A note that jumps two octaves or more from its neighbour.

    That is usually a stain read as an octave dot.
    """
    issues: list[Issue] = []
    previous_id: str | None = None
    previous_midi = 0
    for note_id, midi in _pitches_in_order(musicxml):
        if note_id is None:
            previous_id = None
            continue
        if previous_id is not None and abs(midi - previous_midi) >= 24:
            issues.append(
                Issue(
                    kind="pitch_jump",
                    detail=(
                        f"the note after {previous_id} jumps {abs(midi - previous_midi)} semitones"
                    ),
                    note_id=note_id,
                )
            )
        previous_id = note_id
        previous_midi = midi
    return issues


def _repeat_direction(barline) -> str | None:
    """Whether a barline opens or closes a repeat, if it does either."""
    if barline is None:
        return None
    direction = getattr(barline, "repeat", None) or getattr(barline, "direction", None)
    return direction if direction in {"start", "end"} else None


def check_structure(musicxml: str) -> list[Issue]:
    """Repeat signs without a partner, and key or time signatures that drift."""
    issues: list[Issue] = []
    measures = _measures(musicxml)
    open_repeats = 0
    for measure in measures:
        if _repeat_direction(measure.leftBarline) == "start":
            open_repeats += 1
        if _repeat_direction(measure.rightBarline) == "end":
            open_repeats -= 1
    if open_repeats > 0:
        issues.append(Issue(kind="structure", detail="a repeat sign has no partner to close it"))
    keys = {measure.keySignature.sharps for measure in measures if measure.keySignature}
    times = {_time_signature_of(measure) for measure in measures}
    if len(keys) > 1:
        issues.append(Issue(kind="structure", detail=f"the key signature changes: {sorted(keys)}"))
    if len(times) > 1:
        issues.append(
            Issue(kind="structure", detail=f"the time signature changes: {sorted(times)}")
        )
    return issues


def check_score(musicxml: str) -> list[Issue]:
    """Every problem the checker finds in a score."""
    return [
        *check_measure_beats(musicxml),
        *check_pitch_jumps(musicxml),
        *check_structure(musicxml),
    ]
