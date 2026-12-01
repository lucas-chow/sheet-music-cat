"""Rendering an upload into pages.

A PDF is rendered at 300 DPI, whatever it holds: the staff OMR needs an
image, and the correction interface shows the preprocessed image (PRJ-MUS-07).
"""

from dataclasses import dataclass
from pathlib import Path

RENDER_DPI = 300


@dataclass(frozen=True)
class RenderedPage:
    """One page of an upload, ready for recognition."""

    index: int
    path: Path
    width: int
    height: int


def render_pdf(source: Path, target: Path) -> list[RenderedPage]:
    """Render every page of a PDF into PNG files."""
    import pymupdf

    target.mkdir(parents=True, exist_ok=True)
    pages: list[RenderedPage] = []
    with pymupdf.open(source) as document:
        for index, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(dpi=RENDER_DPI)
            path = target / f"page_{index:03d}.png"
            pixmap.save(path)
            pages.append(
                RenderedPage(index=index, path=path, width=pixmap.width, height=pixmap.height)
            )
    return pages


def copy_image(source: Path, target: Path) -> list[RenderedPage]:
    """Take an image upload as the single page it is."""
    target.mkdir(parents=True, exist_ok=True)
    path = target / "page_001.png"
    path.write_bytes(source.read_bytes())
    width, height = _image_size(path)
    return [RenderedPage(index=1, path=path, width=width, height=height)]


def _image_size(path: Path) -> tuple[int, int]:
    """The size of an image file."""
    import cv2

    image = cv2.imread(str(path))
    if image is None:
        return 0, 0
    return image.shape[1], image.shape[0]
