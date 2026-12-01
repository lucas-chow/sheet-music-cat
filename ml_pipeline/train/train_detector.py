"""Training the numbered-notation detector.

The detector finds the symbols on a page; the geometry that turns them into
notes lives in the application, not here (DEV-STRUCT-06).

The training runs on the DGX Spark; the export is ONNX, so the same artefact
runs on the Mac mini (DEV-ML-05, DEV-ML-06).
"""

import argparse
from pathlib import Path

#: The classes the detector learns, in the order the labels use them.
CLASSES = ["digit", "dot", "underline", "barline", "dash"]

#: The name of the exported model.
MODEL_NAME = "numbered_detector"


def write_dataset_yaml(target: Path, data_root: Path) -> Path:
    """Write the dataset description the trainer reads."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "\n".join(
            [
                f"path: {data_root}",
                "train: images/train",
                "val: images/val",
                f"nc: {len(CLASSES)}",
                f"names: {CLASSES}",
                "",
            ]
        )
    )
    return target


def to_yolo_label(symbol: dict, width: int, height: int) -> str:
    """One symbol as a YOLO label row: the class and the normalised box."""
    class_id = CLASSES.index(symbol["kind"])
    x = symbol["x"] + symbol["width"] / 2
    y = symbol["y"] + symbol["height"] / 2
    return (
        f"{class_id} {x / width:.6f} {y / height:.6f} "
        f"{symbol['width'] / width:.6f} {symbol['height'] / height:.6f}"
    )


def train(dataset: Path, output: Path, *, epochs: int = 100, batch: int = 16) -> Path:
    """Train the detector and export it as ONNX."""
    from ultralytics import YOLO

    model = YOLO("yolo11n.pt")
    model.train(
        data=str(dataset),
        epochs=epochs,
        batch=batch,
        project=str(output.parent),
        name=output.name,
    )
    exported = model.export(format="onnx")
    return Path(exported)


def main() -> None:
    """Train the detector."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True, help="the dataset yaml")
    parser.add_argument("--output", type=Path, required=True, help="where the run goes")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--batch", type=int, default=16)
    arguments = parser.parse_args()

    written = train(
        arguments.dataset, arguments.output, epochs=arguments.epochs, batch=arguments.batch
    )
    print(f"exported {written}")


if __name__ == "__main__":
    main()
