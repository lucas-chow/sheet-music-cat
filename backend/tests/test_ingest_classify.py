"""Tests for the classification of an upload."""

from pathlib import Path

from app.ingest.classify import SourceKind, classify_pdf


def _pdf_with_text(path: Path, text: str) -> None:
    """A PDF with a text layer."""
    import pymupdf

    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(path)
    document.close()


def _pdf_with_a_drawing(path: Path) -> None:
    """A PDF with vector paths and no text."""
    import pymupdf

    document = pymupdf.open()
    page = document.new_page()
    page.draw_line((72, 72), (300, 72))
    document.save(path)
    document.close()


def _pdf_with_an_image(path: Path) -> None:
    """A PDF that holds nothing but an image."""
    import pymupdf

    document = pymupdf.open()
    page = document.new_page()
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 20, 20))
    page.insert_image(pymupdf.Rect(0, 0, 20, 20), pixmap=pixmap)
    document.save(path)
    document.close()


def test_a_pdf_of_digits_is_numbered_notation(tmp_path: Path) -> None:
    import pymupdf

    path = tmp_path / "numbered.pdf"
    _pdf_with_text(path, "1 2 3 4 5 6")
    with pymupdf.open(path) as document:
        classification = classify_pdf(document)
    assert classification.kind == SourceKind.NUMBERED_PDF
    assert classification.can_be_parsed_directly


def test_a_pdf_with_a_drawing_is_staff_notation(tmp_path: Path) -> None:
    import pymupdf

    path = tmp_path / "staff.pdf"
    _pdf_with_a_drawing(path)
    with pymupdf.open(path) as document:
        classification = classify_pdf(document)
    assert classification.kind == SourceKind.STAFF_PDF
    assert classification.needs_rendering


def test_a_pdf_of_an_image_is_an_image_pdf(tmp_path: Path) -> None:
    import pymupdf

    path = tmp_path / "scan.pdf"
    _pdf_with_an_image(path)
    with pymupdf.open(path) as document:
        classification = classify_pdf(document)
    assert classification.kind == SourceKind.IMAGE_PDF
    assert classification.needs_rendering


def test_the_page_count_is_read(tmp_path: Path) -> None:
    import pymupdf

    path = tmp_path / "two-pages.pdf"
    document = pymupdf.open()
    first = document.new_page()
    first.insert_text((72, 72), "1 2 3")
    document.new_page()
    document.save(path)
    document.close()
    with pymupdf.open(path) as document:
        assert classify_pdf(document).page_count == 2
