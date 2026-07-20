from __future__ import annotations

import pytest
from PIL import Image

from limare_theme_engine.discovery import DiscoveryError, discover_manifest
from limare_theme_engine.validate import REQUIRED_ROLES

REQUIRED_ASSET_FILES = {
    "home_background": "home_background.png",
    "home_background_thumbnail": "home_background_thumb.png",
    "start_screen": "start_screen.png",
    "notice_icon": "notice_icon.png",
    "preview_home": "preview_home.png",
    "preview_start": "preview_start.png",
    "preview_package": "preview_package.png",
}


def _touch(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (4, 4)).save(path)


def test_discover_manifest_matches_canonical_filenames(tmp_path):
    for filename in REQUIRED_ASSET_FILES.values():
        _touch(tmp_path / "assets" / filename)

    manifest, warnings = discover_manifest(tmp_path)

    roles = {entry["role"]: entry["path"] for entry in manifest["files"]}
    assert set(roles) == set(REQUIRED_ROLES)
    assert roles["home_background"] == "assets/home_background.png"
    assert warnings == []


def test_discover_manifest_matches_alias_filename(tmp_path):
    for filename in REQUIRED_ASSET_FILES.values():
        _touch(tmp_path / "assets" / filename)
    # "background.png" is a documented alias for home_background
    (tmp_path / "assets" / "home_background.png").unlink()
    _touch(tmp_path / "assets" / "background.png")

    manifest, warnings = discover_manifest(tmp_path)
    roles = {entry["role"]: entry["path"] for entry in manifest["files"]}
    assert roles["home_background"] == "assets/background.png"


def test_discover_manifest_flags_ambiguous_alias_collision(tmp_path):
    _touch(tmp_path / "assets" / "home_background.png")
    _touch(tmp_path / "assets" / "background.png")

    with pytest.raises(DiscoveryError, match="Ambiguous"):
        discover_manifest(tmp_path)


def test_discover_manifest_warns_about_unrecognized_files(tmp_path):
    for filename in REQUIRED_ASSET_FILES.values():
        _touch(tmp_path / "assets" / filename)
    _touch(tmp_path / "assets" / "my_typo_file.png")

    _, warnings = discover_manifest(tmp_path)
    assert len(warnings) == 1
    assert "my_typo_file.png" in warnings[0]


def test_discover_manifest_detects_icon_override(tmp_path):
    for filename in REQUIRED_ASSET_FILES.values():
        _touch(tmp_path / "assets" / filename)
    _touch(tmp_path / "assets" / "icon_music.png")

    manifest, warnings = discover_manifest(tmp_path)
    roles = {entry["role"]: entry for entry in manifest["files"]}
    assert roles["icon_music"]["path"] == "assets/icon_music.png"
    assert roles["icon_music"]["required"] is False
    assert warnings == []


def test_discover_manifest_required_flags_match_required_roles(tmp_path):
    for filename in REQUIRED_ASSET_FILES.values():
        _touch(tmp_path / "assets" / filename)

    manifest, _ = discover_manifest(tmp_path)
    for entry in manifest["files"]:
        assert entry["required"] is (entry["role"] in REQUIRED_ROLES)


def test_discover_manifest_missing_assets_dir_returns_empty(tmp_path):
    manifest, warnings = discover_manifest(tmp_path)
    assert manifest == {"files": []}
    assert warnings == []


def test_discover_manifest_empty_assets_dir_returns_empty(tmp_path):
    (tmp_path / "assets").mkdir()
    manifest, warnings = discover_manifest(tmp_path)
    assert manifest == {"files": []}
    assert warnings == []
