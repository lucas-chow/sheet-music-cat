"""The SQLAlchemy models.

One class per table; the score keeps the three layers of PRJ-MUS-06 — the raw
recognition result, the corrected MusicXML and the display settings.
"""

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Score(Base, TimestampMixin):
    """One imported score."""

    __tablename__ = "score"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notation: Mapped[str] = mapped_column(String(16), nullable=False)
    musicxml: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    source_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # The display settings: transposition in semitones, the target key, the
    # view and the accidental preference (PRJ-MUS-06).
    view: Mapped[str] = mapped_column(String(16), nullable=False, default="staff")
    transposition: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    target_key: Mapped[str | None] = mapped_column(String(16), nullable=True)
    accidental_preference: Mapped[str] = mapped_column(String(8), nullable=False, default="auto")
    # The instrument the score is written for. A concert instrument has no
    # transpose element, so the score has to remember it (PRJ-MUS-12).
    instrument: Mapped[str] = mapped_column(String(16), nullable=False, default="piano")

    measure_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    files: Mapped[list["ScoreFile"]] = relationship(
        back_populates="score", cascade="all, delete-orphan"
    )
    annotations: Mapped[list["Annotation"]] = relationship(
        back_populates="score", cascade="all, delete-orphan"
    )
    lyrics: Mapped[list["Lyric"]] = relationship(
        back_populates="score", cascade="all, delete-orphan"
    )


class ScoreFile(Base, TimestampMixin):
    """A file that belongs to a score: the upload, a page, a preprocessed image."""

    __tablename__ = "score_file"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    score_id: Mapped[str] = mapped_column(
        ForeignKey("score.id", ondelete="CASCADE"), nullable=False, index=True
    )
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    path: Mapped[str] = mapped_column(String(512), nullable=False)
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)

    score: Mapped[Score] = relationship(back_populates="files")


class RecognitionJob(Base, TimestampMixin):
    """One recognition run (DEV-JOB-01)."""

    __tablename__ = "recognition_job"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    score_id: Mapped[str | None] = mapped_column(
        ForeignKey("score.id", ondelete="CASCADE"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="QUEUED")
    stage: Mapped[str | None] = mapped_column(String(16), nullable=True)
    progress: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    error_detail: Mapped[str | None] = mapped_column(Text, nullable=True)

    score: Mapped[Score | None] = relationship()


class RawRecognition(Base, TimestampMixin):
    """The raw OCR result — read-only, never overwritten (PRJ-MUS-06)."""

    __tablename__ = "raw_recognition"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    score_id: Mapped[str] = mapped_column(
        ForeignKey("score.id", ondelete="CASCADE"), nullable=False, index=True
    )
    payload: Mapped[str] = mapped_column(Text, nullable=False)

    score: Mapped[Score] = relationship()


class Annotation(Base, TimestampMixin):
    """An annotation, anchored to a measure and a note (PRJ-MUS-05)."""

    __tablename__ = "annotation"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    score_id: Mapped[str] = mapped_column(
        ForeignKey("score.id", ondelete="CASCADE"), nullable=False, index=True
    )
    measure_id: Mapped[str] = mapped_column(String(64), nullable=False)
    note_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    type: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    style: Mapped[str | None] = mapped_column(Text, nullable=True)
    offset_x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    offset_y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    score: Mapped[Score] = relationship(back_populates="annotations")


class Lyric(Base, TimestampMixin):
    """One lyric syllable, bound to a note."""

    __tablename__ = "lyric"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    score_id: Mapped[str] = mapped_column(
        ForeignKey("score.id", ondelete="CASCADE"), nullable=False, index=True
    )
    verse: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    note_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    score: Mapped[Score] = relationship(back_populates="lyrics")
