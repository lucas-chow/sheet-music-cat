"""Tests for the preprocessing of a page."""

from pathlib import Path

import numpy as np

from app.ingest.preprocess import preprocess_page


def _page_with_lines(angle: float = 0.0, width: int = 800, height: int = 600) -> np.ndarray:
    """A page of horizontal lines, tilted by the given angle."""
    import cv2

    page = np.full((height, width), 255, dtype="uint8")
    for y in range(80, height - 80, 40):
        cv2.line(page, (60, y), (width - 60, y), 0, 3)
    if angle:
        matrix = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1.0)
        page = cv2.warpAffine(
            page, matrix, (width, height), borderMode=cv2.BORDER_CONSTANT, borderValue=255
        )
    return page


def _write(page: np.ndarray, path: Path) -> Path:
    import cv2

    cv2.imwrite(str(path), page)
    return path


def test_a_straight_page_is_not_tilted(tmp_path: Path) -> None:
    source = _write(_page_with_lines(), tmp_path / "page.png")
    prepared = preprocess_page(source, tmp_path / "out.png", 1)
    assert abs(prepared.skew_angle) < 0.3


def test_a_tilted_page_is_found_tilted(tmp_path: Path) -> None:
    source = _write(_page_with_lines(angle=2.0), tmp_path / "tilted.png")
    prepared = preprocess_page(source, tmp_path / "out.png", 1)
    # The angle is the correction, so it undoes the tilt.
    assert abs(prepared.skew_angle + 2.0) < 0.6


def test_the_page_is_written_and_measured(tmp_path: Path) -> None:
    source = _write(_page_with_lines(), tmp_path / "page.png")
    prepared = preprocess_page(source, tmp_path / "out" / "page.png", 1)
    assert prepared.path.exists()
    assert prepared.width == 800
    assert prepared.height == 600


def test_a_page_that_cannot_be_read_is_refused(tmp_path: Path) -> None:
    import pytest

    with pytest.raises(ValueError):
        preprocess_page(tmp_path / "missing.png", tmp_path / "out.png", 1)
