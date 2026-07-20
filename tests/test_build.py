from __future__ import annotations

import zipfile

import pytest

from limare_theme_engine.build import BuildError, build_edition


def test_build_edition_produces_installable_zip(valid_edition, tmp_path):
    output_dir = tmp_path / "output"
    result = build_edition(valid_edition, output_dir)

    assert result.output_zip.is_file()
    assert result.output_zip.parent == output_dir
    assert result.theme_name == "Test Theme"

    with zipfile.ZipFile(result.output_zip) as zf:
        names = set(zf.namelist())
        assert "theme.xml" in names
        assert "home_background.png" in names
        assert "start_screen.png" in names
        # theme.xml must sit at the archive root, not under a subfolder
        assert all("/" not in n for n in names)


def test_build_edition_raises_on_invalid_edition(tmp_path):
    empty = tmp_path / "empty-edition"
    empty.mkdir()
    with pytest.raises(BuildError):
        build_edition(empty, tmp_path / "output")


def test_build_edition_skip_optimize(valid_edition, tmp_path):
    output_dir = tmp_path / "output"
    result = build_edition(valid_edition, output_dir, skip_optimize=True)
    assert result.output_zip.is_file()


def test_build_edition_works_with_zero_config_edition(zero_config_edition, tmp_path):
    # No manifest.json, no palette.json, no preview.png -- roles come purely
    # from filename auto-detection and colours fall back to defaults.
    output_dir = tmp_path / "output"
    result = build_edition(zero_config_edition, output_dir)

    assert result.output_zip.is_file()
    with zipfile.ZipFile(result.output_zip) as zf:
        names = set(zf.namelist())
        assert "theme.xml" in names
        assert "home_background.png" in names


def test_build_edition_theme_name_is_sanitised(tmp_path):
    import json

    from conftest import make_edition

    edition = make_edition(tmp_path / "edition")
    config = json.loads((edition / "config.json").read_text())
    config["name"] = "Weird/Name: Theme!!"
    (edition / "config.json").write_text(json.dumps(config))

    result = build_edition(edition, tmp_path / "output")
    assert result.output_zip.name == "Weird_Name_Theme.zip"
