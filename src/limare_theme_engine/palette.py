"""Palette loading and colour conversion for CTM ``theme.xml`` fields.

Sony's native theme format mixes two colour encodings inside the same
``theme.xml`` file (confirmed by inspecting real, installed custom themes):

* 6-digit ``RRGGBB`` (e.g. ``m_fontColor``, ``m_dateColor``)
* 8-digit ``AARRGGBB`` with an explicit alpha channel (e.g. ``m_barColor``,
  ``m_notifyBgColor``)

``palette.json`` only stores plain, human-friendly colours (with an
optional alpha). It is up to :mod:`xml_generator` to ask for the encoding
each individual XML field expects.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_HEX_RE = re.compile(r"^#?([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")

# Semantic colour keys the templates know how to consume. An edition's
# palette.json may define any subset; missing keys fall back to
# DEFAULT_COLORS so a minimal palette still produces a valid theme.xml.
DEFAULT_COLORS: dict[str, str] = {
    "font": "#FFFFFF",
    "font_shadow": "#000000",
    "bar": "#FF1A1A1A",
    "indicator": "#FFFFFFFF",
    "notice_font": "#FFFFFFFF",
    "notice_glow": "#FFFFFF",
    "date": "#FFFFFF",
    "notify_bg": "#64FFFFFF",
    "notify_border": "#20FFFFFF",
    "notify_font": "#FFFFFF",
}


class PaletteError(ValueError):
    """Raised when palette.json is missing, malformed, or has bad colours."""


@dataclass(frozen=True)
class Color:
    """An RGBA colour parsed from a palette entry."""

    r: int
    g: int
    b: int
    a: int = 255

    @classmethod
    def parse(cls, value: str, *, field: str = "") -> Color:
        match = _HEX_RE.match(value.strip())
        if not match:
            where = f" for '{field}'" if field else ""
            raise PaletteError(
                f"Invalid colour{where}: {value!r} (expected #RRGGBB or #AARRGGBB)"
            )
        digits = match.group(1)
        if len(digits) == 6:
            r, g, b = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
            a = 255
        else:
            a, r, g, b = (int(digits[i : i + 2], 16) for i in (0, 2, 4, 6))
        return cls(r, g, b, a)

    def to_rgb_hex(self) -> str:
        """6-digit ``RRGGBB``, as used by fields like ``m_fontColor``."""
        return f"{self.r:02X}{self.g:02X}{self.b:02X}"

    def to_argb_hex(self) -> str:
        """8-digit ``AARRGGBB``, as used by fields like ``m_barColor``."""
        return f"{self.a:02X}{self.r:02X}{self.g:02X}{self.b:02X}"


class Palette:
    """A resolved set of theme colours, keyed by semantic name."""

    def __init__(self, colors: dict[str, str]):
        merged = {**DEFAULT_COLORS, **colors}
        self._parsed: dict[str, Color] = {
            key: Color.parse(value, field=key) for key, value in merged.items()
        }

    @classmethod
    def from_file(cls, path: Path) -> Palette:
        if not path.is_file():
            raise PaletteError(f"palette.json not found: {path}")
        try:
            data: Any = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise PaletteError(f"palette.json is not valid JSON: {exc}") from exc

        if not isinstance(data, dict):
            raise PaletteError("palette.json must contain a JSON object")

        colors = data.get("colors", data)
        if not isinstance(colors, dict):
            raise PaletteError("palette.json 'colors' must be a JSON object")
        return cls(colors)

    def rgb(self, key: str) -> str:
        return self._get(key).to_rgb_hex()

    def argb(self, key: str) -> str:
        return self._get(key).to_argb_hex()

    def _get(self, key: str) -> Color:
        if key not in self._parsed:
            raise PaletteError(f"Unknown palette colour key: {key!r}")
        return self._parsed[key]

    def keys(self) -> list[str]:
        return sorted(self._parsed)
