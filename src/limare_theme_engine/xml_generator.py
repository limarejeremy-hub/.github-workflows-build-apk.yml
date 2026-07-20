"""Render ``theme.xml`` from an edition's config, palette and manifest.

The template in ``templates/theme.xml.j2`` mirrors the structure of real,
installed CTM custom themes. This module's job is purely mechanical: turn
validated edition data into template variables, render, and confirm the
result parses as well-formed XML. It never fabricates asset references --
optional blocks (icons, BGM) are only populated when the edition actually
supplied that file.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

from .palette import Palette

# Sony's official icon slots (m_<key> / m_iconFilePath), taken from a real
# theme.xml. An edition may override any subset via manifest.json roles
# named "icon_<key>"; unreferenced icons are simply omitted from the XML,
# which leaves the system default icon in place on-device.
ICON_KEYS = (
    "browser",
    "calendar",
    "camera",
    "email",
    "friend",
    "hostCollabo",
    "message",
    "music",
    "near",
    "parental",
    "party",
    "power",
    "ps3Link",
    "ps4Link",
    "settings",
    "trophy",
    "video",
)

# Languages Sony's parser expects under each <m_param> block.
LANGUAGES = (
    "da", "de", "es", "fi", "fr", "it", "nl",
    "no", "pl", "pt", "ru", "sv", "ja",
)

# Resolved relative to the source checkout (src/limare_theme_engine/.. /.. )
# so that `pip install -e .` -- the supported install method -- always
# finds templates/theme.xml.j2 without shipping a duplicate copy.
DEFAULT_TEMPLATE_DIR = Path(__file__).resolve().parent.parent.parent / "templates"


class XmlGenerationError(ValueError):
    pass


def _template_env(template_dir: Path | None = None) -> Environment:
    directory = template_dir or DEFAULT_TEMPLATE_DIR
    if not directory.is_dir():
        raise XmlGenerationError(
            f"Template directory not found: {directory}. "
            "limare-theme-engine currently expects an editable install "
            "(`pip install -e .`) or an explicit --template-dir."
        )
    return Environment(
        loader=FileSystemLoader(str(directory)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )


def build_context(
    config: dict[str, Any],
    palette: Palette,
    files_by_role: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Turn validated edition data into theme.xml.j2 template variables."""

    def path_for(role: str, *, required: bool = True) -> str | None:
        entry = files_by_role.get(role)
        if entry is None:
            if required:
                raise XmlGenerationError(f"Missing required asset role for theme.xml: '{role}'")
            return None
        return Path(entry["path"]).name

    icons = {}
    for key in ICON_KEYS:
        icon_path = path_for(f"icon_{key}", required=False)
        if icon_path is not None:
            icons[key] = icon_path

    return {
        "name": config["name"],
        "version": config["version"],
        "author": config["author"],
        "languages": LANGUAGES,
        "colors": {
            "font": palette.rgb("font"),
            "bar": palette.argb("bar"),
            "indicator": palette.argb("indicator"),
            "notice_font": palette.argb("notice_font"),
            "notice_glow": palette.rgb("notice_glow"),
            "date": palette.rgb("date"),
            "notify_bg": palette.argb("notify_bg"),
            "notify_border": palette.argb("notify_border"),
            "notify_font": palette.rgb("notify_font"),
        },
        "font_shadow": 1 if config.get("font_shadow", True) else 0,
        "wave_type": int(config.get("wave_type", 0)),
        "date_layout": int(config.get("date_layout", 0)),
        "home_background": path_for("home_background"),
        "home_background_thumbnail": path_for("home_background_thumbnail"),
        "start_screen": path_for("start_screen"),
        "notice_icon": path_for("notice_icon"),
        "preview_home": path_for("preview_home"),
        "preview_start": path_for("preview_start"),
        "preview_package": path_for("preview_package"),
        "bgm": path_for("bgm", required=False),
        "base_page": path_for("base_page", required=False),
        "current_page": path_for("current_page", required=False),
        "icons": icons,
    }


def render_theme_xml(
    config: dict[str, Any],
    palette: Palette,
    files_by_role: dict[str, dict[str, Any]],
    *,
    template_dir: Path | None = None,
) -> str:
    context = build_context(config, palette, files_by_role)
    env = _template_env(template_dir)
    template = env.get_template("theme.xml.j2")
    xml_text = template.render(**context)
    _assert_well_formed(xml_text)
    return xml_text


def _assert_well_formed(xml_text: str) -> None:
    try:
        ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise XmlGenerationError(f"Generated theme.xml is not well-formed XML: {exc}") from exc
