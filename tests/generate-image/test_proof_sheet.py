"""Exercise the review-sheet command with local, synthetic image pairs."""

import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[2] / "skills/blender-loops/scripts/proof_sheet.py"


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


@pytest.fixture
def pair(tmp_path):
    target, actual = tmp_path / "target.png", tmp_path / "actual.png"
    for path, size, base, detail in [(target, (160, 80), "red", "blue"),
                                     (actual, (60, 120), "lime", "yellow")]:
        img = Image.new("RGB", size, base)
        img.paste(detail, (size[0] // 2, size[1] // 2, *size))
        img.save(path)
    return target, actual


def test_native_aspect_and_transparency(pair, tmp_path):
    target, actual = pair
    transparent = Image.new("RGBA", (60, 120), (0, 255, 0, 0))
    transparent.paste("lime", (0, 0, 30, 120))
    transparent.save(actual)
    out = tmp_path / "review" / "sheet.png"
    result = run("--pair", "Visor", target, actual, "--out", out)
    assert result.returncode == 0, result.stderr
    with Image.open(out) as sheet:
        w, h = sheet.size
        assert sheet.format == "PNG"
        assert sheet.getpixel((w // 4, h // 2)) == (255, 0, 0)
        assert sheet.getpixel((3 * w // 4 - 40, h // 2)) == (0, 255, 0)
        # The portrait stays narrow. Transparency shows the same dark surround as the bars.
        dark = sheet.getpixel((3 * w // 4 - 150, h // 2))
        assert max(dark) < 40
        assert sheet.getpixel((3 * w // 4 + 40, h // 2)) == dark


def test_shared_crop_preserves_pair_and_column_order(pair, tmp_path):
    target, actual = pair
    out = tmp_path / "review.png"
    result = run("--pair", "First shot", target, actual, "--pair", "Other shot", actual, target,
                 "--crop", ".5,.5,.5,.5", "--out", out)
    assert result.returncode == 0, result.stderr
    with Image.open(out) as sheet:
        w, h = sheet.size
        blue, yellow = (0, 0, 255), (255, 255, 0)
        assert [sheet.getpixel((w * i // 8, h // 4)) for i in (5, 7)] == [blue, yellow]
        assert [sheet.getpixel((w * i // 8, h * 3 // 4)) for i in (5, 7)] == [yellow, blue]
        assert sheet.getpixel((w // 8 - 30, h // 4)) == (255, 0, 0)


@pytest.mark.parametrize("crop", ["0,0,.8", "nan,0,1,1", "0,0,1,0", ".8,.8,.3,.1"])
def test_invalid_crop_creates_no_output(pair, tmp_path, crop):
    out = tmp_path / "result.png"
    result = run("--pair", "Detail", *pair, "--crop", crop, "--out", out)
    assert result.returncode == 2
    assert "--crop" in result.stderr
    assert not out.exists()


def test_refuses_overwriting_input_and_reports_unreadable_image(pair, tmp_path):
    original = pair[0].read_bytes()
    result = run("--pair", "Detail", *pair, "--out", pair[0])
    assert result.returncode == 2 and "overwrite" in result.stderr
    assert pair[0].read_bytes() == original
    broken, out = tmp_path / "broken.png", tmp_path / "sheet.png"
    broken.write_bytes(b"bad image")
    result = run("--pair", "Detail", pair[0], broken, "--out", out)
    assert result.returncode == 2 and broken.name in result.stderr
    assert not out.exists()
