"""Assemble the CTM on-device folder layout and zip it up.

A CTM theme is installed by unzipping a folder containing a flat set of
asset files plus ``theme.xml`` directly at its root -- CTM only looks for
``theme.xml`` in the top level of a theme folder, not in subdirectories.
"""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_theme_dirname(name: str) -> str:
    """Turn an edition's display name into a filesystem/zip-safe folder name."""
    cleaned = _SAFE_NAME_RE.sub("_", name.strip()).strip("_")
    return cleaned or "theme"


def assemble_theme_tree(
    edition_path: Path,
    files_by_role: dict[str, dict[str, Any]],
    theme_xml: str,
    dest_dir: Path,
) -> Path:
    """Copy every declared asset (optimised or not) flat into ``dest_dir``
    and write ``theme.xml`` alongside them.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    for entry in files_by_role.values():
        src = edition_path / entry["path"]
        dst = dest_dir / Path(entry["path"]).name
        shutil.copy2(src, dst)
    (dest_dir / "theme.xml").write_text(theme_xml, encoding="utf-8")
    return dest_dir


def zip_theme_tree(theme_tree: Path, output_zip: Path) -> Path:
    """Zip the contents of ``theme_tree`` so its files sit at the archive root."""
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    if output_zip.exists():
        output_zip.unlink()
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(theme_tree.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, file_path.relative_to(theme_tree))
    return output_zip
