from __future__ import annotations

import pytest

from limare_theme_engine.palette import Color, Palette, PaletteError


def test_color_parse_rgb():
    c = Color.parse("#FF00AA")
    assert (c.r, c.g, c.b, c.a) == (0xFF, 0x00, 0xAA, 255)
    assert c.to_rgb_hex() == "FF00AA"
    assert c.to_argb_hex() == "FFFF00AA"


def test_color_parse_argb():
    c = Color.parse("64FFFFFF")
    assert (c.a, c.r, c.g, c.b) == (0x64, 0xFF, 0xFF, 0xFF)
    assert c.to_argb_hex() == "64FFFFFF"


def test_color_parse_invalid():
    with pytest.raises(PaletteError):
        Color.parse("not-a-color")


def test_palette_defaults_fill_missing_keys():
    palette = Palette({"font": "#112233"})
    assert palette.rgb("font") == "112233"
    # bar wasn't supplied, should fall back to DEFAULT_COLORS
    assert palette.argb("bar") is not None


def test_palette_unknown_key_raises():
    palette = Palette({})
    with pytest.raises(PaletteError):
        palette.rgb("not_a_real_key")


def test_palette_from_file(tmp_path):
    path = tmp_path / "palette.json"
    path.write_text('{"colors": {"font": "#ABCDEF"}}', encoding="utf-8")
    palette = Palette.from_file(path)
    assert palette.rgb("font") == "ABCDEF"


def test_palette_from_file_missing(tmp_path):
    with pytest.raises(PaletteError):
        Palette.from_file(tmp_path / "missing.json")


def test_palette_from_file_bad_json(tmp_path):
    path = tmp_path / "palette.json"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(PaletteError):
        Palette.from_file(path)
