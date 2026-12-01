"""Uploading a score and starting its recognition.

The file is validated, kept under `data/`, and handed to a job
(DEV-SEC-04, DEV-JOB-02).
"""

import hashlib
from pathlib import Path

from app.core.config import settings
from app.core.errors import ApiError, ErrorCode
from app.core.types import Notation

#: The file types the upload accepts.
ALLOWED_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg"}

#: The largest upload, in bytes.
MAX_UPLOAD_BYTES = settings.max_upload_mb * 1024 * 1024


def validate_upload(filename: str, size: int) -> Path:
    """Check an upload and return the suffix it should be kept under."""
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ApiError(
            415,
            f"Only PDF, PNG and JPG uploads are accepted, not {suffix or 'that file'}",
            ErrorCode.UNSUPPORTED_FILE,
        )
    if size > MAX_UPLOAD_BYTES:
        raise ApiError(
            413,
            f"The file is larger than the {settings.max_upload_mb} MB limit",
            ErrorCode.FILE_TOO_LARGE,
        )
    return suffix


def store_upload(score_id: str, data: bytes, suffix: Path) -> Path:
    """Keep the upload under `data/uploads`, and return its path."""
    target = settings.data_dir / "uploads" / score_id
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"source{suffix}"
    path.write_bytes(data)
    return path


def content_hash(data: bytes) -> str:
    """The hash of an upload, used to recognise the same score twice."""
    return hashlib.sha256(data).hexdigest()


def notation_of(suffix: Path) -> Notation:
    """The notation an upload is assumed to hold.

    A PDF is read by the classification step; an image is staff notation until
    the correction interface says otherwise.
    """
    return Notation.STAFF
