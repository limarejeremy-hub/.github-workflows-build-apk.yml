from __future__ import annotations

import json

from conftest import MANIFEST_FILES, make_edition

from limare_theme_engine.validate import validate_edition


def test_valid_edition_has_no_errors(valid_edition):
    report = validate_edition(valid_edition)
    assert report.is_valid, report


def test_missing_edition_dir(tmp_path):
    report = validate_edition(tmp_path / "does-not-exist")
    assert not report.is_valid


def test_missing_config_json_is_an_error(tmp_path):
    edition = make_edition(tmp_path / "edition")
    (edition / "config.json").unlink()
    report = validate_edition(edition)
    assert not report.is_valid
    assert any("config.json" in i.message for i in report.errors)


def test_missing_palette_json_falls_back_to_defaults(tmp_path):
    # palette.json is optional in v2 -- an edition without one still
    # produces a fully valid theme.xml, using DEFAULT_COLORS.
    edition = make_edition(tmp_path / "edition")
    (edition / "palette.json").unlink()
    report = validate_edition(edition)
    assert report.is_valid, report


def test_missing_preview_png_warns_but_is_not_an_error(tmp_path):
    edition = make_edition(tmp_path / "edition")
    (edition / "preview.png").unlink()
    report = validate_edition(edition)
    assert report.is_valid, report
    assert any("preview.png" in i.message for i in report.warnings)


def test_missing_config_key(tmp_path):
    edition = make_edition(tmp_path / "edition")
    config = json.loads((edition / "config.json").read_text())
    del config["author"]
    (edition / "config.json").write_text(json.dumps(config))
    report = validate_edition(edition)
    assert not report.is_valid
    assert any("author" in i.message for i in report.errors)


def test_wrong_dimensions_fail(tmp_path):
    # home_background has no per-file override, so it falls back to the
    # sourced ROLE_DEFAULTS expectation of 960x544 -- writing a 100x100
    # image after the fact should trip that check.
    edition = make_edition(tmp_path / "edition")
    from PIL import Image

    Image.new("RGB", (100, 100), (1, 2, 3)).save(edition / "assets" / "home_background.png")
    report = validate_edition(edition)
    assert not report.is_valid
    assert any("home_background" in i.message and "100x100" in i.message for i in report.errors)


def test_explicit_manifest_dimensions_are_enforced(tmp_path):
    files = [dict(f) for f in MANIFEST_FILES]
    for entry in files:
        if entry["role"] == "home_background_thumbnail":
            entry["width"] = 300
            entry["height"] = 300
    edition = make_edition(tmp_path / "edition", manifest_files=files)
    # thumbnail was generated at the declared 300x300, so this must pass
    report = validate_edition(edition)
    assert report.is_valid, report

    # now shrink the actual file so it no longer matches the manifest's
    # declared expectation
    from PIL import Image

    Image.new("RGB", (10, 10), (1, 2, 3)).save(
        edition / "assets" / "home_background_thumb.png"
    )
    report = validate_edition(edition)
    assert not report.is_valid


def test_corrupted_png_detected(tmp_path):
    edition = make_edition(tmp_path / "edition")
    (edition / "assets" / "home_background.png").write_bytes(b"\x89PNG\r\n\x1a\nnotarealpng")
    report = validate_edition(edition)
    assert not report.is_valid


def test_bad_json_detected(tmp_path):
    edition = make_edition(tmp_path / "edition")
    (edition / "manifest.json").write_text("{not valid json", encoding="utf-8")
    report = validate_edition(edition)
    assert not report.is_valid


def test_missing_required_role(tmp_path):
    files = [f for f in MANIFEST_FILES if f["role"] != "notice_icon"]
    edition = make_edition(tmp_path / "edition", manifest_files=files)
    report = validate_edition(edition)
    assert not report.is_valid
    assert any("notice_icon" in i.message for i in report.errors)


def test_optional_file_declared_but_missing_is_not_an_error(tmp_path):
    edition = make_edition(tmp_path / "edition")
    manifest = json.loads((edition / "manifest.json").read_text())
    manifest["files"].append(
        {"path": "assets/icon_music.png", "role": "icon_music", "required": False}
    )
    (edition / "manifest.json").write_text(json.dumps(manifest))

    report = validate_edition(edition)
    assert report.is_valid, report


def test_optional_file_declared_and_present_is_still_validated(tmp_path):
    edition = make_edition(tmp_path / "edition")
    manifest = json.loads((edition / "manifest.json").read_text())
    manifest["files"].append(
        {"path": "assets/icon_music.png", "role": "icon_music", "required": False}
    )
    (edition / "manifest.json").write_text(json.dumps(manifest))
    (edition / "assets" / "icon_music.png").write_bytes(b"not a real png")

    report = validate_edition(edition)
    assert not report.is_valid
    assert any("icon_music" in i.message for i in report.errors)


def test_required_role_cannot_be_opted_out_via_manifest(tmp_path):
    # notice_icon is one of the innately-required CTM roles; marking it
    # required: false in manifest.json only makes the *file* optional, it
    # doesn't remove the role from what theme.xml generation needs.
    files = [dict(f) for f in MANIFEST_FILES]
    for entry in files:
        if entry["role"] == "notice_icon":
            entry["required"] = False
    edition = make_edition(tmp_path / "edition", manifest_files=files)
    (edition / "assets" / "notice_icon.png").unlink()

    report = validate_edition(edition)
    assert not report.is_valid
    assert any("notice_icon" in i.message for i in report.errors)


def test_bad_version_format_is_a_blocking_error(tmp_path):
    # Regression test: a "1.0"-style (non "xx.xx") version broke CTM
    # install on real hardware (error C2-17052-5), so this must be a hard
    # error, not just a warning.
    edition = make_edition(tmp_path / "edition")
    config = json.loads((edition / "config.json").read_text())
    config["version"] = "1.0"
    (edition / "config.json").write_text(json.dumps(config))
    report = validate_edition(edition)
    assert not report.is_valid
    assert any("version" in i.message for i in report.errors)


def test_good_version_format_passes(tmp_path):
    edition = make_edition(tmp_path / "edition")
    config = json.loads((edition / "config.json").read_text())
    config["version"] = "01.00"
    (edition / "config.json").write_text(json.dumps(config))
    report = validate_edition(edition)
    assert report.is_valid, report
