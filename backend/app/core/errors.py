"""Typed errors, rendered at the HTTP boundary.

Services raise these; only the route layer knows HTTP (DEV-ERR-01).
"""

from enum import StrEnum


class ErrorCode(StrEnum):
    """The machine-readable codes a client may branch on (DEV-API-10)."""

    VALIDATION_ERROR = "VALIDATION_ERROR"
    UNSUPPORTED_FILE = "UNSUPPORTED_FILE"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    DUPLICATE_SCORE = "DUPLICATE_SCORE"
    NOT_FOUND = "NOT_FOUND"
    RECOGNITION_FAILED = "RECOGNITION_FAILED"
    GRAMMAR_VIOLATION = "GRAMMAR_VIOLATION"
    UNSUPPORTED_ENGINE = "UNSUPPORTED_ENGINE"
    UNTRUSTED_ORIGIN = "UNTRUSTED_ORIGIN"


class ApiError(Exception):
    """An error with an HTTP status and a machine-readable code."""

    def __init__(self, status_code: int, detail: str, code: ErrorCode | str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = str(code)


class NotFoundError(ApiError):
    """A score, job or annotation does not exist."""

    def __init__(self, detail: str = "Not found") -> None:
        super().__init__(404, detail, ErrorCode.NOT_FOUND)


class RecognitionError(ApiError):
    """The pipeline ran and produced no usable result."""

    def __init__(self, detail: str, stage: str | None = None) -> None:
        super().__init__(424, detail, ErrorCode.RECOGNITION_FAILED)
        self.stage = stage


class GrammarError(ApiError):
    """The submitted MusicXML fails a music-theory check."""

    def __init__(self, detail: str) -> None:
        super().__init__(422, detail, ErrorCode.GRAMMAR_VIOLATION)


class UnsupportedEngineError(ApiError):
    """The requested OMR engine is not installed."""

    def __init__(self, engine: str) -> None:
        super().__init__(424, f"OMR engine not available: {engine}", ErrorCode.UNSUPPORTED_ENGINE)
