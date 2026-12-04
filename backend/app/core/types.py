"""Shared domain types.

The names here are the ones in `docs/project/domain-glossary.md`
(DEV-NAME-03).
"""

from enum import StrEnum


class JobStatus(StrEnum):
    """The state of a recognition run (DEV-JOB-01)."""

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class JobStage(StrEnum):
    """The stage a recognition run is in."""

    INGEST = "ingest"
    RECOGNISE = "recognise"
    ASSEMBLE = "assemble"
    VALIDATE = "validate"
    SAVE = "save"


class Notation(StrEnum):
    """The notation a score is written in."""

    STAFF = "staff"
    NUMBERED = "numbered"


class ScoreView(StrEnum):
    """How the score is displayed."""

    STAFF = "staff"
    NUMBERED = "numbered"
    SIDE_BY_SIDE = "side_by_side"
