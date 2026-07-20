"""Validation of an *edition* directory before it is built into a theme.

The only files an edition strictly needs are ``config.json`` and an
``assets/`` directory: asset roles are auto-detected from filename
conventions by :mod:`discovery` (``home_background.png``, ``start_screen.png``,
...). ``manifest.json`` (explicit role mapping), ``palette.json`` (custom
colours) and ``preview.png`` (repo listing thumbnail) are all optional --
when present they're validated and used as documented; when absent, sane
defaults apply instead of erroring. This module never invents or generates
image content -- it only checks that what the user provided is complete,
well-formed and matches the dimensions either declared explicitly or, for a
small set of roles where the PS Vita's CTM format is well documented, the
engine's sourced defaults (see ``ROLE_DEFAULTS`` below).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError

from .discovery import DiscoveryError, discover_manifest
from .palette import Palette, PaletteError

REQUIRED_EDITION_FILES = ("config.json",)

REQUIRED_CONFIG_KEYS = ("name", "version", "author", "description")

# Roles whose on-device pixel dimensions are backed by a concrete source
# (either an official Sony/PlayStation document or a comment found inside a
# real, installed theme.xml). Anything not listed here is *not* dimension
# checked unless the edition's own manifest.json specifies width/height
# explicitly -- we do not guess. See docs/compatibility.md for citations.
ROLE_DEFAULTS: dict[str, tuple[int, int]] = {
    # Full-bleed home background (m_imageFilePath), sized to the Vita's
    # physical LCD resolution.
    "home_background": (960, 544),
    # Full-bleed start/lock screen background (StartScreenProperty.m_filePath).
    "start_screen": (960, 544),
    # Info-bar notice icon (m_noNoticeFilePath / m_newNoticeFilePath) --
    # dimensions taken verbatim from an inline comment in a real theme.xml.
    "notice_icon": (120, 110),
}

# Roles that must be present for limare-theme to be able to produce an
# installable theme at all -- every field theme.xml always carries in a
# real, installed CTM theme. Everything else declared in manifest.json is
# additive (icons, bgm, base/current page overrides, ...).
REQUIRED_ROLES = (
    "home_background",
    "home_background_thumbnail",
    "start_screen",
    "notice_icon",
    "preview_home",
    "preview_start",
    "preview_package",
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


@dataclass
class ValidationIssue:
    level: str  # "error" | "warning"
    message: str


@dataclass
class ValidationReport:
    edition_path: Path
    issues: list[ValidationIssue] = field(default_factory=list)
    # Populated by validate_edition() from manifest.json: role -> resolved
    # file entry. Downstream stages (build.py) reuse this instead of
    # re-parsing and re-validating every asset a second time.
    files_by_role: dict[str, dict[str, Any]] = field(default_factory=dict)

    def error(self, message: str) -> None:
        self.issues.append(ValidationIssue("error", message))

    def warning(self, message: str) -> None:
        self.issues.append(ValidationIssue("warning", message))

    @property
    def errors(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.level == "warning"]

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def __str__(self) -> str:
        lines = [f"Validation report for {self.edition_path}"]
        if not self.issues:
            lines.append("  OK - no issues found")
        for issue in self.issues:
            lines.append(f"  [{issue.level.upper()}] {issue.message}")
        return "\n".join(lines)


class EditionValidationError(ValueError):
    """Raised when validation fails hard enough that building must stop."""


def _load_json(path: Path, report: ValidationReport) -> dict[str, Any] | None:
    if not path.is_file():
        report.error(f"Missing required file: {path.name}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.error(f"{path.name} is not valid JSON: {exc}")
        return None
    if not isinstance(data, dict):
        report.error(f"{path.name} must contain a JSON object")
        return None
    return data


def _check_png(path: Path, report: ValidationReport, *, context: str) -> tuple[int, int] | None:
    if not path.is_file():
        report.error(f"{context}: file not found: {path}")
        return None
    try:
        with path.open("rb") as fh:
            magic = fh.read(8)
        if magic != PNG_MAGIC:
            report.error(f"{context}: not a valid PNG file (bad signature): {path}")
            return None
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            width, height = im.size
            if im.format != "PNG":
                report.error(f"{context}: expected PNG, got {im.format}: {path}")
                return None
    except (UnidentifiedImageError, OSError) as exc:
        report.error(f"{context}: corrupted or unreadable image ({exc}): {path}")
        return None
    return width, height


def validate_manifest_files(
    manifest: dict[str, Any],
    edition_path: Path,
    report: ValidationReport,
    *,
    source: str = "manifest.json",
) -> dict[str, dict[str, Any]]:
    """Validate each file entry declared in ``manifest`` (explicit or auto-detected).

    ``source`` only affects wording in error/warning messages, so
    auto-detected editions (no manifest.json on disk) don't get told to fix
    a file that doesn't exist. Returns a mapping of role -> resolved file
    entry (with the edition-root relative path) for use by the build/xml
    stages.
    """
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        report.error(f"{source} must contain a non-empty 'files' list")
        return {}

    by_role: dict[str, dict[str, Any]] = {}
    for i, entry in enumerate(entries):
        if not isinstance(entry, dict):
            report.error(f"{source} files[{i}] must be an object")
            continue
        rel_path = entry.get("path")
        role = entry.get("role")
        if not rel_path or not isinstance(rel_path, str):
            report.error(f"{source} files[{i}] is missing a string 'path'")
            continue
        if not role or not isinstance(role, str):
            report.error(f"{source} files[{i}] ({rel_path}) is missing a string 'role'")
            continue

        asset_path = edition_path / rel_path
        required = entry.get("required", True)

        if not required and not asset_path.is_file():
            # Declared but intentionally not supplied yet (e.g. an icon
            # override the artist hasn't drawn) -- not an error, and it
            # doesn't become part of the theme.
            continue

        dims = _check_png(asset_path, report, context=f"asset '{role}'")

        expected = None
        if "width" in entry or "height" in entry:
            if "width" not in entry or "height" not in entry:
                report.error(
                    f"{source} files[{i}] ({rel_path}) must set both "
                    "'width' and 'height', or neither"
                )
            else:
                expected = (int(entry["width"]), int(entry["height"]))
        elif role in ROLE_DEFAULTS:
            expected = ROLE_DEFAULTS[role]

        if dims is not None and expected is not None and dims != expected:
            report.error(
                f"asset '{role}' ({rel_path}) is {dims[0]}x{dims[1]}px, "
                f"expected {expected[0]}x{expected[1]}px"
            )

        if role in by_role:
            report.error(f"{source} declares role '{role}' more than once")
        by_role[role] = {**entry, "path": rel_path, "required": required}

    for role in REQUIRED_ROLES:
        if role in by_role:
            continue
        if source == "manifest.json":
            report.error(f"manifest.json is missing required role: '{role}'")
        else:
            report.error(
                f"Missing required asset for role '{role}': no file matching a "
                "known naming convention was found in assets/ (see docs/assets.md), "
                "and there is no manifest.json to declare it explicitly"
            )

    return by_role


def validate_edition(edition_path: Path) -> ValidationReport:
    """Run every check against an edition directory and return a report."""
    edition_path = Path(edition_path)
    report = ValidationReport(edition_path=edition_path)

    if not edition_path.is_dir():
        report.error(f"Edition path does not exist or is not a directory: {edition_path}")
        return report

    for filename in REQUIRED_EDITION_FILES:
        if not (edition_path / filename).is_file():
            report.error(f"Missing required file: {filename}")

    config = _load_json(edition_path / "config.json", report)
    if config is not None:
        for key in REQUIRED_CONFIG_KEYS:
            if not config.get(key):
                report.error(f"config.json is missing required key: '{key}'")
        version = config.get("version")
        if version is not None and not _looks_like_version(str(version)):
            # Documented in a real, installed theme.xml's own inline comment
            # ("must be xx.xx format or else PSV XML parser will fail" --
            # see docs/compatibility.md) and matches a real-world install
            # failure (CTM error C2-17052-5) traced back to a "1.0"-style
            # m_contentVer. Blocks the build rather than just warning.
            report.error(
                f"config.json 'version' ({version!r}) must look like 'xx.xx' "
                "(e.g. '01.00') -- the on-device XML parser rejects other "
                "formats and CTM will fail to install the theme"
            )

    manifest_path = edition_path / "manifest.json"
    if manifest_path.is_file():
        manifest = _load_json(manifest_path, report)
        if manifest is not None:
            report.files_by_role = validate_manifest_files(manifest, edition_path, report)
    else:
        try:
            manifest, discovery_warnings = discover_manifest(edition_path)
        except DiscoveryError as exc:
            report.error(str(exc))
        else:
            for message in discovery_warnings:
                report.warning(message)
            report.files_by_role = validate_manifest_files(
                manifest, edition_path, report, source="assets/ (auto-detected)"
            )

    palette_path = edition_path / "palette.json"
    if palette_path.is_file():
        try:
            Palette.from_file(palette_path)
        except PaletteError as exc:
            report.error(f"palette.json: {exc}")

    preview_path = edition_path / "preview.png"
    if preview_path.is_file():
        _check_png(preview_path, report, context="preview.png")
    else:
        report.warning(
            "No preview.png at the edition root -- recommended for repository "
            "listings, though not required to build a theme."
        )

    assets_dir = edition_path / "assets"
    if not assets_dir.is_dir():
        report.error("Missing required directory: assets/")

    return report


def _looks_like_version(value: str) -> bool:
    parts = value.split(".")
    return len(parts) == 2 and all(p.isdigit() and len(p) == 2 for p in parts)
