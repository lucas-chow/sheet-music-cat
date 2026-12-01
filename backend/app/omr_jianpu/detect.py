"""Finding the numbered-notation symbols on a page.

The detector is a trained model run through ONNX Runtime; the model reads a
page and returns the symbols it found. The model is not part of the repository
— it is trained in `ml_pipeline/` and mounted into `models/`
(DEV-ML-01, DEV-ML-05).
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

#: The classes the detector returns.
CLASS_DIGIT = 0
CLASS_DOT = 1
CLASS_UNDERLINE = 2
CLASS_BARLINE = 3
CLASS_DASH = 4

CLASS_NAMES = {
    CLASS_DIGIT: "digit",
    CLASS_DOT: "dot",
    CLASS_UNDERLINE: "underline",
    CLASS_BARLINE: "barline",
    CLASS_DASH: "dash",
}


@dataclass(frozen=True)
class Symbol:
    """One symbol the detector found."""

    kind: str
    bbox: tuple[int, int, int, int]
    confidence: float
    text: str = ""

    @property
    def x(self) -> int:
        """The left edge."""
        return self.bbox[0]

    @property
    def y(self) -> int:
        """The top edge."""
        return self.bbox[1]

    @property
    def width(self) -> int:
        """The width."""
        return self.bbox[2]

    @property
    def height(self) -> int:
        """The height."""
        return self.bbox[3]

    @property
    def center_x(self) -> float:
        """The middle of the symbol, horizontally."""
        return self.x + self.width / 2


class Detector(Protocol):
    """What a numbered-notation detector has to do."""

    def detect(self, image_path: Path) -> list[Symbol]:
        """Every symbol on the page."""
        ...


class OnnxDetector:
    """The trained detector, run through ONNX Runtime.

    The model returns the usual layout: one row per symbol, with the box, the
    class and the score.
    """

    def __init__(self, model_path: Path) -> None:
        self.model_path = model_path
        self._session = None

    def _load(self):
        if self._session is None:
            import onnxruntime

            self._session = onnxruntime.InferenceSession(
                str(self.model_path), providers=["CPUExecutionProvider"]
            )
        return self._session

    def detect(self, image_path: Path) -> list[Symbol]:
        """Every symbol on the page."""
        import cv2

        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"the page could not be read: {image_path}")
        height, width = image.shape[:2]
        tensor = _to_tensor(image)
        session = self._load()
        input_name = session.get_inputs()[0].name
        output = session.run(None, {input_name: tensor})[0]
        return _symbols_from_output(output, width, height)


def _to_tensor(image) -> "object":
    """Turn a page into the tensor the model expects."""
    import numpy as np

    resized = _resize(image, 640, 640)
    array = resized[:, :, ::-1].transpose(2, 0, 1).astype("float32") / 255.0
    return np.expand_dims(array, axis=0)


def _resize(image, width: int, height: int):
    """Resize a page, keeping its shape."""
    import cv2

    scale = min(width / image.shape[1], height / image.shape[0])
    new_size = (max(1, int(image.shape[1] * scale)), max(1, int(image.shape[0] * scale)))
    return cv2.resize(image, new_size, interpolation=cv2.INTER_LINEAR)


def _symbols_from_output(output, page_width: int, page_height: int) -> list[Symbol]:
    """Read the model's output into symbols."""
    import numpy as np

    symbols: list[Symbol] = []
    for row in np.asarray(output).reshape(-1, 6):
        x1, y1, x2, y2, class_id, score = row[:6]
        if float(score) < 0.25:
            continue
        symbols.append(
            Symbol(
                kind=CLASS_NAMES.get(int(class_id), "digit"),
                bbox=(
                    int(x1 * page_width),
                    int(y1 * page_height),
                    int((x2 - x1) * page_width),
                    int((y2 - y1) * page_height),
                ),
                confidence=float(score),
            )
        )
    return symbols
