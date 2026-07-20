"""Auto-detect asset roles from filenames, so an edition needs nothing but
``assets/`` and ``config.json``.

``manifest.json`` (see :mod:`validate`) is still fully supported and always
wins when present -- this module only kicks in when it's absent, and it
never invents which *file* fills a role: it just recognizes the filename
conventions used throughout this project's own examples (``home_background.png``,
``start_screen.png``, ...) plus a short list of common synonyms. Anything it
can't confidently match is left for the user to name explicitly via
``manifest.json`` rather than guessed.
"""

from __future__ import annotations

from pathlib import Path

from .xml_generator import ICON_KEYS

# role -> accepted filenames (case-insensitive), most conventional first.
# The first entry is what `limare-theme init` and the docs recommend.
ROLE_ALIASES: dict[str, tuple[str, ...]] = {
    "home_background": ("home_background.png", "background.png", "home.png"),
    "home_background_thumbnail": (
        "home_background_thumb.png",
        "home_background_thumbnail.png",
        "background_thumb.png",
    ),
    "start_screen": ("start_screen.png", "lockscreen.png", "lock_screen.png"),
    "notice_icon": ("notice_icon.png", "notice.png"),
    "preview_home": ("preview_home.png", "preview_livearea.png"),
    "preview_start": ("preview_start.png", "preview_lockscreen.png"),
    "preview_package": ("preview_package.png", "preview_thumbnail.png"),
    "bgm": ("bgm.at9", "theme.at9"),
    "base_page": ("base_page.png",),
    "current_page": ("current_page.png",),
    **{f"icon_{key}": (f"icon_{key}.png",) for key in ICON_KEYS},
}

# Roles auto-discovery will treat as optional (missing is fine, silently
# skipped) versus required (missing is a validation error). Mirrors
# validate.REQUIRED_ROLES / xml_generator's required=False path_for() calls.
OPTIONAL_ROLES = {"bgm", "base_page", "current_page", *(f"icon_{k}" for k in ICON_KEYS)}


class DiscoveryError(ValueError):
    pass


def discover_manifest(edition_path: Path) -> tuple[dict, list[str]]:
    """Scan ``edition_path/assets`` and synthesize a manifest.json-shaped dict.

    Returns ``(manifest, warnings)``. Raises :class:`DiscoveryError` if two
    files in ``assets/`` both match aliases for the same role -- ambiguity
    is never silently resolved.
    """
    assets_dir = edition_path / "assets"
    if not assets_dir.is_dir():
        return {"files": []}, []

    files_on_disk = {p.name: p for p in assets_dir.iterdir() if p.is_file()}
    lower_lookup: dict[str, str] = {}
    for name in files_on_disk:
        lower_lookup.setdefault(name.lower(), name)

    files: list[dict] = []
    matched_names: set[str] = set()
    for role, aliases in ROLE_ALIASES.items():
        matches = [lower_lookup[a] for a in aliases if a in lower_lookup]
        if len(matches) > 1:
            raise DiscoveryError(
                f"Ambiguous asset for role '{role}': found both "
                f"{' and '.join(sorted(matches))} in assets/. Remove one, or "
                "add a manifest.json to disambiguate explicitly."
            )
        if not matches:
            continue
        actual_name = files_on_disk[matches[0]].name
        matched_names.add(actual_name)
        files.append(
            {
                "path": f"assets/{actual_name}",
                "role": role,
                "required": role not in OPTIONAL_ROLES,
            }
        )

    unrecognized = sorted(set(files_on_disk) - matched_names)
    warnings = [
        f"assets/{name} doesn't match any known role naming convention and "
        "was ignored (see docs/assets.md, or add a manifest.json entry for it)"
        for name in unrecognized
    ]
    return {"files": files}, warnings
