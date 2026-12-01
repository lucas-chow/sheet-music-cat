"""The SQLAlchemy declarative base and the shared column mixins.

Every model in the project lives in `backend/app/db` (DEV-STRUCT-03).
"""

from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """The declarative base every model inherits from."""


class TimestampMixin:
    """Adds the creation and modification times to a model."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
