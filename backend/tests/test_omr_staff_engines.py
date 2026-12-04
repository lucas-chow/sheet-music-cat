"""Tests for the staff notation engines."""

from pathlib import Path

from app.core.errors import UnsupportedEngineError
from app.omr_staff import engines

MUSICXML = """<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>1</divisions><key><fifths>0</fifths></key></attributes>
      <note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
  </part>
</score-partwise>"""


def _fake_engine(tmp_path: Path, name: str = "homr") -> Path:
    """A script that behaves like an engine: it reads the image and writes a score."""
    script = tmp_path / name
    script.write_text(
        "#!/bin/sh\n"
        'for argument in "$@"; do\n'
        '  case "$argument" in *.png) image="$argument";; esac\n'
        "done\n"
        'stem="${image%.png}"\n'
        f"cat > \"$stem.musicxml\" <<'{name}EOF'\n{MUSICXML}{name}EOF\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def test_an_engine_that_is_not_known_is_refused() -> None:
    try:
        engines.recognise("nothing", Path("page.png"), Path("."))
    except UnsupportedEngineError:
        return
    raise AssertionError("the engine should have been refused")


def test_an_engine_that_is_not_installed_says_so(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(engines.shutil, "which", lambda name: None)
    try:
        engines.recognise("homr", Path("page.png"), Path("."))
    except UnsupportedEngineError as error:
        assert "not installed" in str(error)
        return
    raise AssertionError("the missing engine should have been reported")


def test_the_musicxml_the_engine_wrote_is_returned(tmp_path: Path, monkeypatch) -> None:
    _fake_engine(tmp_path)
    monkeypatch.setattr(engines.shutil, "which", lambda name: str(tmp_path / name))
    image = tmp_path / "page.png"
    image.write_bytes(b"not really a picture")
    output = tmp_path / "out"
    musicxml = engines.recognise("homr", image, output)
    assert "score-partwise" in musicxml


def test_the_image_is_copied_into_the_output_folder(tmp_path: Path, monkeypatch) -> None:
    _fake_engine(tmp_path)
    monkeypatch.setattr(engines.shutil, "which", lambda name: str(tmp_path / name))
    image = tmp_path / "page.png"
    image.write_bytes(b"not really a picture")
    output = tmp_path / "out"
    engines.recognise("homr", image, output)
    assert (output / "page.png").is_file()


def test_the_engine_is_run_inside_the_output_folder(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "homr"
    script.write_text("#!/bin/sh\npwd > where.txt\n", encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(engines.shutil, "which", lambda name: str(script))
    image = tmp_path / "page.png"
    image.write_bytes(b"not really a picture")
    output = tmp_path / "out"
    try:
        engines.recognise("homr", image, output)
    except RuntimeError:
        pass
    assert (output / "where.txt").read_text(encoding="utf-8").strip() == str(output.resolve())


def test_an_engine_that_fails_says_why(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "homr"
    script.write_text("#!/bin/sh\necho 'it went wrong' >&2\nexit 1\n", encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(engines.shutil, "which", lambda name: str(script))
    image = tmp_path / "page.png"
    image.write_bytes(b"not really a picture")
    try:
        engines.recognise("homr", image, tmp_path / "out")
    except RuntimeError as error:
        assert "it went wrong" in str(error)
        return
    raise AssertionError("the failure should have been reported")


def test_an_engine_that_writes_nothing_is_reported(tmp_path: Path, monkeypatch) -> None:
    script = tmp_path / "homr"
    script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setattr(engines.shutil, "which", lambda name: str(script))
    image = tmp_path / "page.png"
    image.write_bytes(b"not really a picture")
    try:
        engines.recognise("homr", image, tmp_path / "out")
    except RuntimeError as error:
        assert "no MusicXML" in str(error)
        return
    raise AssertionError("the missing score should have been reported")
