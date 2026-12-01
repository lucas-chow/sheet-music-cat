"""The ingest pipeline: an upload becomes pages ready for recognition."""

from dataclasses import dataclass
from pathlib import Path

from app.ingest.classify import Classification, SourceKind, classify_image, classify_pdf
from app.ingest.preprocess import PreprocessedPage, preprocess_page
from app.ingest.render import RenderedPage, copy_image, render_pdf


@dataclass(frozen=True)
class PreparedScore:
    """What an upload turned into."""

    classification: Classification
    rendered: list[RenderedPage]
    pages: list[PreprocessedPage]


def prepare_score(source: Path, work_dir: Path) -> PreparedScore:
    """Classify, render and preprocess an upload.

    The work directory holds the rendered and the preprocessed pages; the
    correction interface shows the preprocessed ones, and the bboxes share
    their coordinate system (PRJ-MUS-07).
    """
    classification = classify(source)
    if classification.kind == SourceKind.IMAGE:
        rendered = copy_image(source, work_dir / "rendered")
    else:
        rendered = render_pdf(source, work_dir / "rendered")
    pages = [
        preprocess_page(page.path, work_dir / "preprocessed" / page.path.name, page.index)
        for page in rendered
    ]
    return PreparedScore(classification=classification, rendered=rendered, pages=pages)


def classify(source: Path) -> Classification:
    """What kind of file this is."""
    if source.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        return classify_image()
    import pymupdf

    with pymupdf.open(source) as document:
        return classify_pdf(document)
