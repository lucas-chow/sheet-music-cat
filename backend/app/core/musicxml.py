"""Reading the MusicXML of a score.

A score whose recognition has not run yet holds no MusicXML at all, and a
document that cannot be read is a mistake worth reporting rather than
crashing on (DEV-ERR-02).
"""

from xml.etree import ElementTree

from app.core.errors import ApiError, ErrorCode


def parse_musicxml(musicxml: str) -> ElementTree.Element | None:
    """The root element of a score's MusicXML, or None when it holds none.

    Raises `ApiError` when the document is there but cannot be read.
    """
    if not musicxml.strip():
        return None
    try:
        return ElementTree.fromstring(musicxml)
    except ElementTree.ParseError as error:
        raise ApiError(
            422,
            f"The MusicXML could not be read: {error}",
            ErrorCode.VALIDATION_ERROR,
        ) from error
