"""Preprocessing a rendered page.

Greyscale, denoise, threshold. The large light-grey watermarks that sit over
the numbered notation are removed by a colour filter, and the page is
deskewed so the horizontal lines are horizontal again (`PROJECT.md` §4.1).
"""

from dataclasses import dataclass
from pathlib import Path

#: Below this level of grey a pixel is treated as watermark rather than ink.
WATERMARK_LEVEL = 200

#: The minimum area, in pixels, of a blob that counts as a mark and not a speck.
MIN_MARK_AREA = 4


@dataclass(frozen=True)
class PreprocessedPage:
    """A page after preprocessing."""

    index: int
    source_path: Path
    path: Path
    width: int
    height: int
    skew_angle: float


def preprocess_page(page_path: Path, target: Path, index: int) -> PreprocessedPage:
    """Preprocess one page and write the result."""
    import cv2

    image = cv2.imread(str(page_path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ValueError(f"the page could not be read: {page_path}")
    denoised = cv2.medianBlur(image, 3)
    threshold = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    cleaned = _remove_watermark(threshold)
    angle = _skew_angle(cleaned)
    deskewed = _rotate(cleaned, angle)
    target.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(target), deskewed)
    height, width = deskewed.shape
    return PreprocessedPage(
        index=index,
        source_path=page_path,
        path=target,
        width=width,
        height=height,
        skew_angle=angle,
    )


def _remove_watermark(image):
    """Take the pale marks off the page, keeping the thin lines and the dots."""
    import cv2

    pale = (image > WATERMARK_LEVEL) & (image < 255)
    result = image.copy()
    result[pale] = 255
    count, _, stats, _ = cv2.connectedComponentsWithStats(result, connectivity=8)
    for label in range(1, count):
        area = stats[label, cv2.CC_STAT_AREA]
        if area < MIN_MARK_AREA:
            result[result == label] = 255
    return result


def _skew_angle(image) -> float:
    """The angle the text lines are off by, in degrees."""
    import cv2
    import numpy as np

    coordinates = np.column_stack(np.where(image < 128))
    if len(coordinates) < 10:
        return 0.0
    angle = cv2.minAreaRect(coordinates.astype(np.float32))[-1]
    if angle > 45:
        angle = 90 - angle
    return float(angle)


def _rotate(image, angle: float):
    """Turn the page by the given angle."""
    import cv2

    if abs(angle) < 0.05:
        return image
    height, width = image.shape
    matrix = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1.0)
    return cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=255,
    )
