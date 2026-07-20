from __future__ import annotations

from pathlib import Path

import pytest

from limare_theme_engine.build import build_edition
from limare_theme_engine.validate import validate_edition

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"
EXAMPLE_NAMES = ["minimal", "synthwave", "retro", "aurora"]


@pytest.mark.parametrize("example", EXAMPLE_NAMES)
def test_example_edition_validates(example):
    report = validate_edition(EXAMPLES_DIR / example)
    assert report.is_valid, report


@pytest.mark.parametrize("example", EXAMPLE_NAMES)
def test_example_edition_builds(example, tmp_path):
    result = build_edition(EXAMPLES_DIR / example, tmp_path / "output")
    assert result.output_zip.is_file()


def test_aurora_is_a_genuine_zero_config_edition():
    # Regression guard for the v2 "assets/ + config.json only" workflow:
    # if someone adds a manifest.json/palette.json/preview.png here later,
    # this example stops proving auto-detection actually works.
    aurora = EXAMPLES_DIR / "aurora"
    assert not (aurora / "manifest.json").exists()
    assert not (aurora / "palette.json").exists()
    assert not (aurora / "preview.png").exists()
    assert (aurora / "config.json").is_file()
    assert (aurora / "assets").is_dir()
