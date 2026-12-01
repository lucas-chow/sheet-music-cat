"""The SQLAlchemy declarative base and the shared column mixins.

Every model in the project lives in `backend/app/db` (DEV-STRUCT-03).
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    """The current UTC time.

    SQLite stores naive values, so the timezone marker is dropped; the
    microseconds are kept, because two rows written in the same second must
    still order deterministically.
    """
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    """The declarative base every model inherits from."""


class TimestampMixin:
    """Adds the creation and modification times to a model."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=utc_now, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        server_default=func.now(),
        onupdate=utc_now,
        nullable=False,
    )
