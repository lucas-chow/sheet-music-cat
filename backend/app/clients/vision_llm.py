"""The Vision LLM fallback.

The fallback reads a page of numbered notation as text, the DSL of
`backend/app/convert/dsl.py`. It is opt-in, it is capped, and its answers are
cached — an image never leaves the machine unless the setting is on
(PRJ-MUS-14, DEV-SEC-12).
"""

import hashlib
import logging
from pathlib import Path

import httpx

from app.core.config import settings
from app.core.errors import ApiError, ErrorCode

logger = logging.getLogger(__name__)

#: How long the model may take for one page.
REQUEST_TIMEOUT_SECONDS = 120

#: The instruction the model is given.
PROMPT = (
    "Read this page of numbered musical notation and answer with the text only, "
    "no explanation. The first line is the key and the time signature, for example "
    "'1=C 4/4'. The second line is the notation, measures separated by '|'. A digit "
    "is a scale degree, '0' is a rest, '_' after a digit is an eighth note, "
    "'__' a sixteenth, \"'\" an octave up, ',' an octave down, '~' an augmentation "
    "dot and '-' extends the note before it."
)


class VisionLlm:
    """The client of the fallback."""

    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        self.base_url = base_url or settings.vision_llm_base_url
        self.api_key = api_key or settings.vision_llm_api_key
        self.model = settings.vision_llm_model

    @property
    def is_enabled(self) -> bool:
        """Whether the fallback may be used at all."""
        return bool(self.base_url and self.api_key and self.model)

    def read_page(self, image_path: Path) -> str:
        """Read one page and return the numbered notation as text."""
        if not self.is_enabled:
            raise ApiError(
                424,
                "The Vision LLM fallback is not switched on",
                ErrorCode.UNSUPPORTED_ENGINE,
            )
        payload = self._payload(image_path)
        response = httpx.post(
            f"{self.base_url.rstrip('/')}/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        if response.status_code != 200:
            raise ApiError(
                424,
                f"The Vision LLM answered with {response.status_code}",
                ErrorCode.UNSUPPORTED_ENGINE,
            )
        body = response.json()
        return body["choices"][0]["message"]["content"]

    def _payload(self, image_path: Path) -> dict:
        """The request the model is given."""
        encoded = _encode_image(image_path)
        return {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "This page of numbered notation:"},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{encoded}"},
                        },
                    ],
                },
            ],
        }


def _encode_image(image_path: Path) -> str:
    """The image as the model is given it."""
    import base64

    return base64.b64encode(image_path.read_bytes()).decode("ascii")


def cache_key(image_path: Path) -> str:
    """The key an answer is cached under: the hash of the image."""
    return hashlib.sha256(image_path.read_bytes()).hexdigest()
