from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest
from conftest import CONFIG, PALETTE

from limare_theme_engine.palette import Palette
from limare_theme_engine.xml_generator import (
    XmlGenerationError,
    build_context,
    render_theme_xml,
)

FILES_BY_ROLE = {
    "home_background": {"path": "assets/home_background.png"},
    "home_background_thumbnail": {"path": "assets/home_background_thumb.png"},
    "start_screen": {"path": "assets/start_screen.png"},
    "notice_icon": {"path": "assets/notice_icon.png"},
    "preview_home": {"path": "assets/preview_home.png"},
    "preview_start": {"path": "assets/preview_start.png"},
    "preview_package": {"path": "assets/preview_package.png"},
}


def test_build_context_maps_roles_to_filenames():
    palette = Palette(PALETTE["colors"])
    ctx = build_context(CONFIG, palette, FILES_BY_ROLE)
    assert ctx["home_background"] == "home_background.png"
    assert ctx["start_screen"] == "start_screen.png"
    assert ctx["bgm"] is None
    assert ctx["icons"] == {}


def test_build_context_missing_required_role_raises():
    palette = Palette(PALETTE["colors"])
    incomplete = {k: v for k, v in FILES_BY_ROLE.items() if k != "start_screen"}
    with pytest.raises(XmlGenerationError):
        build_context(CONFIG, palette, incomplete)


def test_build_context_includes_supplied_icon():
    palette = Palette(PALETTE["colors"])
    files = {**FILES_BY_ROLE, "icon_music": {"path": "assets/icon_music.png"}}
    ctx = build_context(CONFIG, palette, files)
    assert ctx["icons"] == {"music": "icon_music.png"}


def test_render_theme_xml_is_well_formed():
    palette = Palette(PALETTE["colors"])
    xml_text = render_theme_xml(CONFIG, palette, FILES_BY_ROLE)
    root = ET.fromstring(xml_text)
    assert root.tag == "theme"
    assert root.attrib["format-ver"] == "01.00"
    bg_params = root.findall("./HomeProperty/m_bgParam/BackgroundParam")
    assert len(bg_params) == 10
    for bg in bg_params:
        assert bg.findtext("m_imageFilePath") == "home_background.png"
    assert root.findtext("./StartScreenProperty/m_filePath") == "start_screen.png"
    assert root.findtext("./InfomationProperty/m_title/m_default") == CONFIG["name"]


def test_render_theme_xml_omits_bgm_when_absent():
    palette = Palette(PALETTE["colors"])
    xml_text = render_theme_xml(CONFIG, palette, FILES_BY_ROLE)
    assert "m_bgmFilePath" not in xml_text


def test_render_theme_xml_includes_bgm_when_present():
    palette = Palette(PALETTE["colors"])
    files = {**FILES_BY_ROLE, "bgm": {"path": "assets/theme.at9"}}
    xml_text = render_theme_xml(CONFIG, palette, files)
    assert "<m_bgmFilePath>theme.at9</m_bgmFilePath>" in xml_text
