"""What kind of file was uploaded.

The three cases of `PROJECT.md` §4.1: a digitally native staff PDF, a
digitally native numbered PDF, and an image (or an image-only PDF).
"""

from dataclasses import dataclass
from enum import StrEnum


class SourceKind(StrEnum):
    """What the upload turned out to be."""

    STAFF_PDF = "staff_pdf"
    NUMBERED_PDF = "numbered_pdf"
    IMAGE_PDF = "image_pdf"
    IMAGE = "image"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Classification:
    """What the file is, and what to do with it."""

    kind: SourceKind
    page_count: int
    text_characters: int
    vector_paths: int
    embedded_images: int
    has_digit_text_layer: bool

    @property
    def needs_rendering(self) -> bool:
        """Whether the file has to be turned into images first."""
        return self.kind in {
            SourceKind.STAFF_PDF,
            SourceKind.IMAGE_PDF,
            SourceKind.IMAGE,
        }

    @property
    def can_be_parsed_directly(self) -> bool:
        """Whether the numbered notation can be read from the text layer."""
        return self.kind == SourceKind.NUMBERED_PDF


def classify_pdf(document) -> Classification:
    """Classify an open PDF document."""
    text_characters = 0
    vector_paths = 0
    embedded_images = 0
    digit_characters = 0
    for page in document:
        for block in page.get_text("dict").get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "")
                    text_characters += len(text)
                    digit_characters += sum(1 for char in text if "0" <= char <= "7")
        vector_paths += len(page.get_drawings())
        embedded_images += len(page.get_images(full=True))
    kind = _kind_of(text_characters, digit_characters, vector_paths, embedded_images)
    return Classification(
        kind=kind,
        page_count=document.page_count,
        text_characters=text_characters,
        vector_paths=vector_paths,
        embedded_images=embedded_images,
        has_digit_text_layer=digit_characters > 0,
    )


def _kind_of(
    text_characters: int, digit_characters: int, vector_paths: int, embedded_images: int
) -> SourceKind:
    """Decide what a PDF is, from what it holds."""
    if embedded_images and not text_characters:
        return SourceKind.IMAGE_PDF
    if digit_characters and digit_characters * 2 >= text_characters:
        return SourceKind.NUMBERED_PDF
    if text_characters or vector_paths:
        return SourceKind.STAFF_PDF
    return SourceKind.IMAGE_PDF


def classify_image() -> Classification:
    """Classify an image upload."""
    return Classification(
        kind=SourceKind.IMAGE,
        page_count=1,
        text_characters=0,
        vector_paths=0,
        embedded_images=1,
        has_digit_text_layer=False,
    )
