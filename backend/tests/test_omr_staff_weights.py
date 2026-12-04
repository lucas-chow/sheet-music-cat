"""Tests for the model weights of the staff engine."""

from pathlib import Path

from app.omr_staff import weights


def _engine_folder(tmp_path: Path) -> Path:
    """A folder that stands in for the engine's own code."""
    folder = tmp_path / "engine"
    folder.mkdir()
    return folder


def test_the_weights_live_in_their_own_folder(tmp_path: Path) -> None:
    assert weights.weights_dir(tmp_path) == tmp_path / "homr"


def test_a_weight_in_the_models_folder_is_linked(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    target = engine / "segnet.onnx"
    source = weights.weights_dir(tmp_path)
    source.mkdir(parents=True)
    (source / "segnet.onnx").write_bytes(b"weights")
    linked = weights.link_weights(tmp_path, [target])
    assert linked == [target]
    assert target.read_bytes() == b"weights"


def test_a_weight_that_is_missing_is_not_linked(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    linked = weights.link_weights(tmp_path, [engine / "segnet.onnx"])
    assert linked == []


def test_nothing_is_linked_when_the_models_folder_is_not_there(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    assert weights.link_weights(tmp_path, [engine / "segnet.onnx"]) == []


def test_a_weight_that_is_already_there_is_left_alone(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    target = engine / "segnet.onnx"
    target.write_bytes(b"the engine's own copy")
    source = weights.weights_dir(tmp_path)
    source.mkdir(parents=True)
    (source / "segnet.onnx").write_bytes(b"the mounted copy")
    linked = weights.link_weights(tmp_path, [target])
    assert linked == []
    assert target.read_bytes() == b"the engine's own copy"


def test_the_collected_weights_are_copied_into_the_models_folder(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    weight = engine / "segnet.onnx"
    weight.write_bytes(b"weights")
    collected = weights.collect_weights(tmp_path, [weight])
    assert collected == [weights.weights_dir(tmp_path) / "segnet.onnx"]
    assert collected[0].read_bytes() == b"weights"


def test_the_missing_weights_are_named(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    missing = weights.missing_weights(tmp_path, [engine / "segnet.onnx"])
    assert missing == ["segnet.onnx"]


def test_a_weight_that_is_there_is_not_missing(tmp_path: Path) -> None:
    engine = _engine_folder(tmp_path)
    target = engine / "segnet.onnx"
    target.write_bytes(b"weights")
    assert weights.missing_weights(tmp_path, [target]) == []
