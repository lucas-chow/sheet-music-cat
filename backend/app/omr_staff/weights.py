"""The model weights of the staff engine.

homr keeps its weights beside its own code, and its code lives inside the
installed package — so the weights are linked there from the mounted models
folder when the engine runs. The weights themselves are fetched once into
`models/homr/` and are never part of an image (DEV-TOOL-12).

The file names carry the commit of the model they were trained on, so they
are read from the engine's own configuration rather than written down here.
"""

import logging
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)

#: The folder inside the models directory that holds the engine's weights.
WEIGHTS_FOLDER = "homr"


def weights_dir(model_dir: Path) -> Path:
    """The folder the engine's weights are kept in."""
    return model_dir / WEIGHTS_FOLDER


def engine_weights() -> list[Path]:
    """The files the engine looks for, and where it expects them.

    An empty list means the engine is not installed, so there is nothing to
    look for.
    """
    try:
        from homr.segmentation.config import segnet_path_onnx, segnet_path_onnx_fp16
        from homr.transformer.configs import default_config
    except ImportError:
        return []
    filepaths = default_config.filepaths
    return [
        Path(segnet_path_onnx),
        Path(segnet_path_onnx_fp16),
        Path(filepaths.encoder_path),
        Path(filepaths.encoder_path_fp16),
        Path(filepaths.decoder_path),
        Path(filepaths.decoder_path_fp16),
    ]


def wanted_weights() -> list[Path]:
    """The weights the engine reads on this machine.

    The engine uses half-precision weights only where a GPU it can use is
    present, so on a machine without one they are not needed.
    """
    try:
        from homr.segmentation.config import segnet_path_onnx, segnet_path_onnx_fp16
        from homr.transformer.configs import default_config
    except ImportError:
        return []
    filepaths = default_config.filepaths
    segmentation_on_gpu, transformer_on_gpu = _engine_flags()
    wanted = [
        Path(segnet_path_onnx_fp16) if segmentation_on_gpu else Path(segnet_path_onnx),
        Path(filepaths.encoder_path_fp16) if transformer_on_gpu else Path(filepaths.encoder_path),
        Path(filepaths.decoder_path),
    ]
    return wanted


def _engine_flags() -> tuple[bool, bool]:
    """Whether the segmentation and the transformer run on the GPU.

    The engine runs its whole transformer on a GPU, but only the
    segmentation on a CoreML one — so the two are told apart here, the way
    the engine tells them apart.
    """
    try:
        from homr.onnx_providers import coreml_available, cuda_available, rocm_available
    except ImportError:
        return False, False
    transformer = cuda_available() or rocm_available()
    return transformer or coreml_available(), transformer


def link_weights(model_dir: Path, targets: list[Path] | None = None) -> list[Path]:
    """Link the mounted weights into the engine's own folder.

    The weights that were linked are returned. A weight that is not there is
    left alone, so the engine says what it is missing.
    """
    source = weights_dir(model_dir)
    if not source.is_dir():
        return []
    wanted = engine_weights() if targets is None else targets
    linked: list[Path] = []
    for target in wanted:
        if not target.parent.is_dir() or target.exists():
            continue
        candidate = source / target.name
        if not candidate.is_file():
            continue
        try:
            target.symlink_to(candidate)
        except OSError as error:
            logger.warning("the engine weight could not be linked: %s", error)
            continue
        linked.append(target)
    return linked


def collect_weights(model_dir: Path, targets: list[Path] | None = None) -> list[Path]:
    """Copy the engine's weights into the models folder.

    The engine downloads them beside its own code; this puts them where the
    mounted volume keeps them, so they survive the image that fetched them.
    """
    target = weights_dir(model_dir)
    target.mkdir(parents=True, exist_ok=True)
    wanted = engine_weights() if targets is None else targets
    collected: list[Path] = []
    for weight in wanted:
        if not weight.is_file():
            continue
        destination = target / weight.name
        shutil.copy2(weight, destination)
        collected.append(destination)
    return collected


def missing_weights(model_dir: Path, targets: list[Path] | None = None) -> list[str]:
    """The weights the engine needs and does not have."""
    wanted = wanted_weights() if targets is None else targets
    if not wanted:
        return []
    linked = {path.name for path in link_weights(model_dir, wanted)}
    return [weight.name for weight in wanted if weight.name not in linked and not weight.exists()]


def download_weights(model_dir: Path) -> list[Path]:
    """Fetch the engine's weights and keep them in the models folder.

    The engine downloads them beside its own code; they are copied into the
    models folder afterwards, so they survive the image that fetched them.
    """
    from homr.main import download_weights as fetch

    segmentation_on_gpu, transformer_on_gpu = _engine_flags()
    fetch(segmentation_on_gpu, transformer_on_gpu, False)
    return collect_weights(model_dir)


def main() -> None:
    """Link the weights, or fetch them when asked to."""
    import argparse

    from app.core.config import settings

    parser = argparse.ArgumentParser(description="the staff engine's model weights")
    parser.add_argument(
        "--download",
        action="store_true",
        help="fetch the weights into the models folder instead of linking them",
    )
    arguments = parser.parse_args()
    if arguments.download:
        fetched = download_weights(settings.model_dir)
        print(f"fetched {len(fetched)} engine weights")
        return
    linked = link_weights(settings.model_dir)
    missing = missing_weights(settings.model_dir)
    if linked:
        print(f"linked {len(linked)} engine weights")
    if missing:
        print("the engine still needs: " + ", ".join(missing))
        print("run 'make omr-models' to fetch them")
    if not linked and not missing:
        print("the engine's weights are in place")


if __name__ == "__main__":
    main()
