"""Augmenting the synthetic pages.

The domain gap is the main risk of this project (DEV-ML-03): the real
songbooks are low resolution, compressed, watermarked and skewed. The
augmentation has to look like that, or the model learns the wrong thing.
"""

import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Augmentation:
    """One way of making a page look more real."""

    name: str
    weight: float


#: The augmentations, and how often each of them happens.
AUGMENTATIONS: tuple[Augmentation, ...] = (
    Augmentation("rotation", 1.0),
    Augmentation("perspective", 0.6),
    Augmentation("blur", 0.5),
    Augmentation("noise", 0.5),
    Augmentation("jpeg", 0.7),
    Augmentation("watermark", 0.4),
    Augmentation("resolution", 0.8),
)


def apply(path: Path, target: Path, seed: int = 0) -> bool:
    """Write an augmented copy of a page."""
    import cv2

    generator = random.Random(seed)
    image = cv2.imread(str(path))
    if image is None:
        return False
    result = image
    for augmentation in AUGMENTATIONS:
        if generator.random() > augmentation.weight:
            continue
        if augmentation.name == "rotation":
            result = _rotate(result, generator.uniform(-2.5, 2.5))
        elif augmentation.name == "perspective":
            result = _perspective(result, generator)
        elif augmentation.name == "blur":
            result = cv2.GaussianBlur(result, (3, 3), generator.uniform(0.4, 1.4))
        elif augmentation.name == "noise":
            result = _noise(result, generator)
        elif augmentation.name == "jpeg":
            result = _jpeg(result, generator.uniform(30, 70))
        elif augmentation.name == "watermark":
            result = _watermark(result, generator)
        elif augmentation.name == "resolution":
            result = _resolution(result, generator.uniform(0.4, 0.9))
    target.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(target), result)
    return True


def _rotate(image, angle: float):
    import cv2

    height, width = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1.0)
    return cv2.warpAffine(
        image, matrix, (width, height), borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255)
    )


def _perspective(image, generator: random.Random):
    import cv2
    import numpy as np

    height, width = image.shape[:2]
    shift = generator.uniform(0.01, 0.04)
    source = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
    target = np.float32(
        [
            [width * shift, 0],
            [width * (1 - shift), 0],
            [width, height],
            [0, height],
        ]
    )
    matrix = cv2.getPerspectiveTransform(source, target)
    return cv2.warpPerspective(
        image, matrix, (width, height), borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255)
    )


def _noise(image, generator: random.Random):
    import numpy as np

    noise = np.random.default_rng(generator.randint(0, 10000)).normal(0, 8, image.shape)
    return np.clip(image.astype("float32") + noise, 0, 255).astype("uint8")


def _jpeg(image, quality: float):
    import cv2

    encoded = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), int(quality)])[1]
    return cv2.imdecode(encoded, cv2.IMREAD_COLOR)


def _watermark(image, generator: random.Random):
    import cv2

    overlay = image.copy()
    height, width = image.shape[:2]
    size = int(min(height, width) * generator.uniform(0.3, 0.6))
    origin = (
        generator.randint(0, max(1, width - size)),
        generator.randint(0, max(1, height - size)),
    )
    cv2.rectangle(
        overlay,
        origin,
        (origin[0] + size, origin[1] + size),
        (215, 215, 215),
        -1,
    )
    return cv2.addWeighted(overlay, 0.6, image, 0.4, 0)


def _resolution(image, scale: float):
    import cv2

    height, width = image.shape[:2]
    small = cv2.resize(
        image,
        (max(1, int(width * scale)), max(1, int(height * scale))),
        interpolation=cv2.INTER_AREA,
    )
    return cv2.resize(small, (width, height), interpolation=cv2.INTER_LINEAR)
