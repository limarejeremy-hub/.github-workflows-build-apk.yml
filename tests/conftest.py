from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

CONFIG = {
    "name": "Test Theme",
    "version": "01.00",
    "author": "Test Author",
    "description": "A theme used only in tests.",
    "wave_type": 0,
    "date_layout": 0,
    "font_shadow": True,
}

PALETTE = {
    "colors": {
        "font": "#FFFFFF",
        "bar": "#FF1A1A1A",
    }
}

MANIFEST_FILES = [
    {"path": "assets/home_background.png", "role": "home_background"},
    {"path": "assets/home_background_thumb.png", "role": "home_background_thumbnail"},
    {"path": "assets/start_screen.png", "role": "start_screen"},
    {"path": "assets/notice_icon.png", "role": "notice_icon"},
    {"path": "assets/preview_home.png", "role": "preview_home"},
    {"path": "assets/preview_start.png", "role": "preview_start"},
    {"path": "assets/preview_package.png", "role": "preview_package"},
]

ROLE_SIZES = {
    "home_background": (960, 544),
    "home_background_thumbnail": (226, 128),
    "start_screen": (960, 544),
    "notice_icon": (120, 110),
    "preview_home": (280, 158),
    "preview_start": (280, 158),
    "preview_package": (130, 130),
}


def _write_png(path: Path, size: tuple[int, int], color=(120, 60, 200)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path, format="PNG")


def make_edition(root: Path, *, manifest_files=None) -> Path:
    """Build a minimal, fully valid edition directory under ``root``."""
    files = manifest_files if manifest_files is not None else MANIFEST_FILES
    root.mkdir(parents=True, exist_ok=True)
    (root / "config.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    (root / "manifest.json").write_text(json.dumps({"files": files}), encoding="utf-8")
    (root / "palette.json").write_text(json.dumps(PALETTE), encoding="utf-8")
    _write_png(root / "preview.png", (280, 158))

    for entry in files:
        role = entry["role"]
        if "width" in entry:
            size = (entry["width"], entry["height"])
        else:
            size = ROLE_SIZES.get(role, (64, 64))
        _write_png(root / entry["path"], size)

    return root


def make_zero_config_edition(root: Path) -> Path:
    """A v2-style edition: only config.json + assets/, no manifest/palette/preview."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "config.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    for entry in MANIFEST_FILES:
        _write_png(root / entry["path"], ROLE_SIZES[entry["role"]])
    return root


@pytest.fixture
def valid_edition(tmp_path: Path) -> Path:
    return make_edition(tmp_path / "edition")


@pytest.fixture
def zero_config_edition(tmp_path: Path) -> Path:
    return make_zero_config_edition(tmp_path / "edition")
