"""The score routes.

Every route declares a response model, and the DTOs live in the module that
uses them (DEV-API-05).
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_serializer
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.pagination import Page, page_params
from app.convert.notes import add_note as add_note_to
from app.convert.notes import delete_note as delete_note_from
from app.convert.notes import update_note as update_note_in
from app.convert.numbered import musicxml_to_numbered
from app.core.config import settings
from app.core.errors import NotFoundError
from app.core.format import to_utc_iso
from app.core.instruments import instrument_of
from app.core.keys import key_name
from app.core.origin import require_same_origin
from app.core.types import ScoreView
from app.db.session import get_db_session
from app.range.analysis import INSTRUMENT_RANGES, analyse_range, suggest_key
from app.services import exports
from app.services import scores as service
from app.transpose.instrument import instrument_of_score
from app.transpose.instrument import set_instrument as set_instrument_of
from app.transpose.instrument import sounding_pitch as sounding_pitch_of
from app.transpose.key import change_key as change_key_of
from app.transpose.pitch import transpose_musicxml

router = APIRouter(prefix="/scores", tags=["scores"])

Notation = Literal["staff", "numbered"]
View = Literal["staff", "numbered", "side_by_side"]


class ScoreOut(BaseModel):
    """One score in the library."""

    id: str
    title: str | None
    notation: Notation
    view: View
    transposition: int
    target_key: str | None
    accidental_preference: str
    instrument: str
    measure_count: int
    created_at: datetime
    updated_at: datetime
    #: The name of the file the score was uploaded from, if it was uploaded.
    source_filename: str | None = None

    @field_serializer("created_at", "updated_at")
    def _utc(self, value: datetime) -> str:
        return to_utc_iso(value)


class ScoreDetailOut(ScoreOut):
    """One score, with its corrected MusicXML."""

    musicxml: str
    #: How many pages the score has.
    page_count: int = 0


class ViewSettingsIn(BaseModel):
    """The display settings of a score."""

    view: View | None = None
    transposition: int | None = Field(default=None, ge=-24, le=24)
    target_key: str | None = None
    accidental_preference: Literal["auto", "sharp", "flat"] | None = None


class MusicXmlIn(BaseModel):
    """The corrected MusicXML of a score."""

    musicxml: str


class TitleIn(BaseModel):
    """The name the user gives a score."""

    title: str = Field(default="", max_length=255)


class AnnotationOut(BaseModel):
    """One annotation."""

    id: str
    score_id: str
    measure_id: str
    note_id: str | None
    type: Literal["text", "highlight", "fingering", "dynamic", "drawing"]
    content: str
    style: dict | None
    offset_x: float
    offset_y: float


class AnnotationIn(BaseModel):
    """The body of a new annotation."""

    measure_id: str
    note_id: str | None = None
    type: Literal["text", "highlight", "fingering", "dynamic", "drawing"] = "text"
    content: str = ""
    style: dict | None = None
    offset_x: float = 0.0
    offset_y: float = 0.0


class LyricOut(BaseModel):
    """One lyric line."""

    id: str
    verse: int
    note_id: str | None
    text: str
    position: int


class LyricsIn(BaseModel):
    """The lyrics of a score, verse by verse."""

    lines: list[dict] = Field(default_factory=list)


class OcrNoteOut(BaseModel):
    """One note of the raw recognition result."""

    id: str
    degree: int
    octave: int
    duration: float
    confidence: float | None
    bbox: list[int] | None


class OcrWarningOut(BaseModel):
    """One problem the grammar checker reported."""

    kind: str
    detail: str
    measure: str | None = None


class OcrResultOut(BaseModel):
    """The raw recognition result of a score."""

    score_id: str
    notes: list[OcrNoteOut]
    warnings: list[OcrWarningOut] = Field(default_factory=list)


class NumberedNoteOut(BaseModel):
    """One note of the numbered notation."""

    id: str
    degree: int
    octave: int
    duration: float
    dots: int
    accidental: str | None


class NumberedMeasureOut(BaseModel):
    """One measure of the numbered notation."""

    index: int
    barline: str
    notes: list[NumberedNoteOut]


class NumberedScoreOut(BaseModel):
    """A score in the numbered notation."""

    score_id: str
    fifths: int
    time_signature: str
    measures: list[NumberedMeasureOut]


class NoteIn(BaseModel):
    """One note, as it is edited."""

    measure: str | None = None
    step: str | None = None
    alter: int | None = Field(default=None, ge=-2, le=2)
    octave: int | None = Field(default=None, ge=0, le=9)
    duration: float | None = Field(default=None, gt=0)
    dots: int | None = Field(default=None, ge=0, le=3)
    after_note_id: str | None = None


class InstrumentIn(BaseModel):
    """The instrument a score is written for."""

    instrument: Literal["alto_sax", "guitar", "flute", "piano"]


class KeyIn(BaseModel):
    """The key a score is moved into, as a fifths count."""

    fifths: int = Field(ge=-7, le=7)


class ExportIn(BaseModel):
    """The export format that is asked for."""

    format: Literal["musicxml", "midi", "pdf", "png"]


class RangeSuggestionOut(BaseModel):
    """A suggested key for an instrument."""

    instrument: str
    current_lowest: int
    current_highest: int
    semitones: int | None
    fits: bool


def _to_out(score) -> ScoreOut:
    """Build the DTO of a score."""
    return ScoreOut(
        id=score.id,
        title=score.title,
        notation=score.notation,
        view=score.view,
        transposition=score.transposition,
        target_key=score.target_key,
        accidental_preference=score.accidental_preference,
        instrument=score.instrument or instrument_of_score(score.musicxml) or "piano",
        measure_count=score.measure_count,
        created_at=score.created_at,
        updated_at=score.updated_at,
        source_filename=score.source_filename,
    )


@router.get("", response_model=Page[ScoreOut])
async def list_scores(
    params=Depends(page_params),
    session: AsyncSession = Depends(get_db_session),
) -> Page[ScoreOut]:
    """The score library, newest first."""
    scores, total = await service.list_scores(session, page=params.page, page_size=params.page_size)
    return Page[ScoreOut](
        items=[_to_out(score) for score in scores],
        page=params.page,
        page_size=params.page_size,
        total=total,
    )


@router.get("/{score_id}", response_model=ScoreDetailOut)
async def get_score(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """One score, with its corrected MusicXML."""
    score = await service.get_score(session, score_id)
    pages = await service.count_pages(session, score_id)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=score.musicxml, page_count=pages)


@router.put(
    "/{score_id}",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def save_score(
    score_id: str,
    body: MusicXmlIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Save the corrected MusicXML."""
    score = await service.get_score(session, score_id)
    await service.save_musicxml(session, score, body.musicxml)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=score.musicxml)


@router.put(
    "/{score_id}/title",
    response_model=ScoreOut,
    dependencies=[Depends(require_same_origin)],
)
async def rename_score(
    score_id: str,
    body: TitleIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreOut:
    """Give the score the name the user wants."""
    score = await service.get_score(session, score_id)
    await service.save_title(session, score, body.title)
    return _to_out(score)


@router.put(
    "/{score_id}/view",
    response_model=ScoreOut,
    dependencies=[Depends(require_same_origin)],
)
async def save_view_settings(
    score_id: str,
    body: ViewSettingsIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreOut:
    """Save the display settings of a score."""
    score = await service.get_score(session, score_id)
    await service.save_view_settings(
        session,
        score,
        view=ScoreView(body.view) if body.view else None,
        transposition=body.transposition,
        target_key=body.target_key,
        accidental_preference=body.accidental_preference,
    )
    return _to_out(score)


@router.post(
    "/{score_id}/transpose",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def transpose_score(
    score_id: str,
    body: ViewSettingsIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Transpose a score and save the result."""
    score = await service.get_score(session, score_id)
    shift = body.transposition or 0
    moved = transpose_musicxml(score.musicxml, shift, score.accidental_preference)
    await service.save_musicxml(session, score, moved)
    # The transposition is where the score sits, not how far it moved this
    # time — so a reset can move it back.
    await service.save_view_settings(session, score, transposition=score.transposition + shift)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.get("/{score_id}/pages/{page_number}")
async def get_page_image(
    score_id: str,
    page_number: int,
    session: AsyncSession = Depends(get_db_session),
) -> FileResponse:
    """One prepared page of a score, as the correction interface shows it."""
    await service.get_score(session, score_id)
    page = await service.get_page(session, score_id, page_number)
    path = settings.data_dir / page.path
    if not path.exists():
        raise NotFoundError(f"The page is not there any more: {page_number}")
    return FileResponse(path, media_type="image/png")


@router.get("/{score_id}/source")
async def get_source_file(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> FileResponse:
    """The file the score was uploaded from, as it was.

    The correction interface shows this beside the page it read, so the user
    can see what was uploaded against what was recognised.
    """
    score = await service.get_score(session, score_id)
    path = await service.get_source(session, score)
    return FileResponse(path, media_type=_media_type_of(path))


def _media_type_of(path: Path) -> str:
    """The media type of an uploaded file."""
    return {
        ".pdf": "application/pdf",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }.get(path.suffix.lower(), "application/octet-stream")


@router.get("/{score_id}/ocr", response_model=OcrResultOut)
async def get_ocr_result(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> OcrResultOut:
    """The raw recognition result of a score, with its bboxes and confidences."""
    await service.get_score(session, score_id)
    payload = await service.get_raw_recognition(session, score_id)
    if payload is None:
        return OcrResultOut(score_id=score_id, notes=[])
    notes = [
        OcrNoteOut(
            id=note.get("id", ""),
            degree=note.get("degree", 0),
            octave=note.get("octave", 0),
            duration=note.get("duration", 0),
            confidence=note.get("confidence"),
            bbox=note.get("bbox"),
        )
        for note in payload.get("notes", [])
    ]
    warnings = [
        OcrWarningOut(
            kind=_warning_kind(warning.get("kind")),
            detail=warning.get("detail", ""),
            measure=warning.get("measure"),
        )
        for warning in payload.get("warnings", [])
    ]
    return OcrResultOut(score_id=score_id, notes=notes, warnings=warnings)


def _warning_kind(kind: str | None) -> str:
    """The kind of a warning, when it is one the interface knows.

    The checker has three kinds; anything else is shown as a matter of
    structure, so the interface never shows a key it has no words for.
    """
    if kind in {"beat_count", "pitch_jump", "structure"}:
        return kind
    return "structure"


@router.post(
    "/{score_id}/key",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def change_key(
    score_id: str,
    body: KeyIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Move a score into another key, respelling the notes."""
    score = await service.get_score(session, score_id)
    moved = change_key_of(score.musicxml, body.fifths, score.accidental_preference)
    await service.save_musicxml(session, score, moved)
    await service.save_view_settings(session, score, target_key=key_name(body.fifths))
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.post(
    "/{score_id}/instrument",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def set_instrument(
    score_id: str,
    body: InstrumentIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Set the instrument a score is written for."""
    score = await service.get_score(session, score_id)
    moved = set_instrument_of(score.musicxml, body.instrument)
    await service.save_musicxml(session, score, moved)
    score.instrument = body.instrument
    await session.flush()
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.get("/{score_id}/sound", response_model=ScoreDetailOut)
async def get_sounding_pitch(
    score_id: str,
    instrument: str = "alto_sax",
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """The score as it sounds, rather than as it is written."""
    score = await service.get_score(session, score_id)
    sounding = sounding_pitch_of(score.musicxml, instrument_of(instrument))
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=sounding)


@router.post(
    "/{score_id}/notes",
    response_model=ScoreDetailOut,
    status_code=201,
    dependencies=[Depends(require_same_origin)],
)
async def add_note(
    score_id: str,
    body: NoteIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Add a note to a measure."""
    score = await service.get_score(session, score_id)
    moved = add_note_to(
        score.musicxml,
        body.measure,
        step=body.step,
        octave=body.octave,
        duration=body.duration,
        alter=body.alter,
        after_note_id=body.after_note_id,
    )
    await service.save_musicxml(session, score, moved)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.patch(
    "/{score_id}/notes/{note_id}",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def update_note(
    score_id: str,
    note_id: str,
    body: NoteIn,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Change a note."""
    score = await service.get_score(session, score_id)
    moved = update_note_in(
        score.musicxml,
        note_id,
        step=body.step,
        alter=body.alter,
        octave=body.octave,
        duration=body.duration,
        dots=body.dots,
    )
    await service.save_musicxml(session, score, moved)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.delete(
    "/{score_id}/notes/{note_id}",
    response_model=ScoreDetailOut,
    dependencies=[Depends(require_same_origin)],
)
async def delete_note(
    score_id: str,
    note_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> ScoreDetailOut:
    """Remove a note."""
    score = await service.get_score(session, score_id)
    moved = delete_note_from(score.musicxml, note_id)
    await service.save_musicxml(session, score, moved)
    return ScoreDetailOut(**_to_out(score).model_dump(), musicxml=moved)


@router.get("/{score_id}/numbered", response_model=NumberedScoreOut)
async def get_numbered_score(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> NumberedScoreOut:
    """The score as numbered notation, for the numbered view."""
    score = await service.get_score(session, score_id)
    numbered = musicxml_to_numbered(score.musicxml)
    return NumberedScoreOut(
        score_id=score_id,
        fifths=numbered.fifths,
        time_signature=numbered.time_signature,
        measures=[
            NumberedMeasureOut(
                index=measure.index,
                barline=measure.barline,
                notes=[
                    NumberedNoteOut(
                        id=note.id,
                        degree=note.degree,
                        octave=note.octave,
                        duration=float(note.duration),
                        dots=note.dots,
                        accidental=note.accidental,
                    )
                    for note in measure.notes
                ],
            )
            for measure in numbered.measures
        ],
    )


@router.post("/{score_id}/export", dependencies=[Depends(require_same_origin)])
async def export_score(
    score_id: str,
    body: ExportIn,
    session: AsyncSession = Depends(get_db_session),
) -> FileResponse:
    """Export a score, and send the file."""
    score = await service.get_score(session, score_id)
    path = await asyncio.to_thread(exports.export_score, score.id, score.musicxml, body.format)
    return FileResponse(
        path,
        media_type=exports.media_type_of(body.format),
        filename=f"{score.id}{path.suffix}",
    )


@router.get("/{score_id}/range-suggestion", response_model=RangeSuggestionOut)
async def get_range_suggestion(
    score_id: str,
    instrument: str = "alto_sax",
    session: AsyncSession = Depends(get_db_session),
) -> RangeSuggestionOut:
    """A key that brings the score into the range of an instrument."""
    score = await service.get_score(session, score_id)
    known = INSTRUMENT_RANGES.get(instrument)
    if known is None:
        known = INSTRUMENT_RANGES["piano"]
    score_range = analyse_range(score.musicxml)
    semitones = suggest_key(score_range, known)
    return RangeSuggestionOut(
        instrument=known.name,
        current_lowest=score_range.lowest_midi,
        current_highest=score_range.highest_midi,
        semitones=semitones,
        fits=score_range.fits(known),
    )


@router.get("/{score_id}/annotations", response_model=list[AnnotationOut])
async def list_annotations(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> list[AnnotationOut]:
    """Every annotation of a score."""
    await service.get_score(session, score_id)
    annotations = await service.list_annotations(session, score_id)
    return [
        AnnotationOut(
            id=annotation.id,
            score_id=annotation.score_id,
            measure_id=annotation.measure_id,
            note_id=annotation.note_id,
            type=annotation.type,
            content=annotation.content,
            style=None,
            offset_x=annotation.offset_x,
            offset_y=annotation.offset_y,
        )
        for annotation in annotations
    ]


@router.post(
    "/{score_id}/annotations",
    response_model=AnnotationOut,
    status_code=201,
    dependencies=[Depends(require_same_origin)],
)
async def create_annotation(
    score_id: str,
    body: AnnotationIn,
    session: AsyncSession = Depends(get_db_session),
) -> AnnotationOut:
    """Add an annotation, anchored to a measure and a note."""
    await service.get_score(session, score_id)
    annotation = await service.add_annotation(
        session,
        score_id,
        measure_id=body.measure_id,
        note_id=body.note_id,
        annotation_type=body.type,
        content=body.content,
        style=body.style,
        offset_x=body.offset_x,
        offset_y=body.offset_y,
    )
    return AnnotationOut(
        id=annotation.id,
        score_id=annotation.score_id,
        measure_id=annotation.measure_id,
        note_id=annotation.note_id,
        type=annotation.type,
        content=annotation.content,
        style=body.style,
        offset_x=annotation.offset_x,
        offset_y=annotation.offset_y,
    )


@router.delete(
    "/{score_id}/annotations/{annotation_id}",
    status_code=204,
    dependencies=[Depends(require_same_origin)],
)
async def delete_annotation(
    score_id: str,
    annotation_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    """Delete one annotation."""
    await service.get_score(session, score_id)
    await service.delete_annotation(session, annotation_id)
    return Response(status_code=204)


@router.get("/{score_id}/lyrics", response_model=list[LyricOut])
async def list_lyrics(
    score_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> list[LyricOut]:
    """The lyrics of a score, verse by verse."""
    await service.get_score(session, score_id)
    lyrics = await service.list_lyrics(session, score_id)
    return [
        LyricOut(
            id=lyric.id,
            verse=lyric.verse,
            note_id=lyric.note_id,
            text=lyric.text,
            position=lyric.position,
        )
        for lyric in lyrics
    ]


@router.put(
    "/{score_id}/lyrics",
    response_model=list[LyricOut],
    dependencies=[Depends(require_same_origin)],
)
async def save_lyrics(
    score_id: str,
    body: LyricsIn,
    session: AsyncSession = Depends(get_db_session),
) -> list[LyricOut]:
    """Replace the lyrics of a score."""
    await service.get_score(session, score_id)
    lyrics = await service.replace_lyrics(session, score_id, body.lines)
    return [
        LyricOut(
            id=lyric.id,
            verse=lyric.verse,
            note_id=lyric.note_id,
            text=lyric.text,
            position=lyric.position,
        )
        for lyric in lyrics
    ]
