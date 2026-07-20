"""End-to-end pipeline: validate -> optimize -> generate theme.xml -> package."""

from __future__ import annotations

import json
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .optimize import optimize_directory
from .package import assemble_theme_tree, safe_theme_dirname, zip_theme_tree
from .palette import Palette
from .validate import EditionValidationError, validate_edition, validate_manifest_files
from .xml_generator import render_theme_xml


@dataclass
class BuildResult:
    output_zip: Path
    theme_name: str
    warnings: list[str]


class BuildError(EditionValidationError):
    pass


@contextmanager
def _workdir() -> Iterator[Path]:
    tmp = Path(tempfile.mkdtemp(prefix="limare-theme-"))
    try:
        yield tmp
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_edition(
    edition_path: Path,
    output_dir: Path,
    *,
    template_dir: Path | None = None,
    skip_optimize: bool = False,
) -> BuildResult:
    """Build a single edition into an installable CTM theme zip.

    Raises :class:`BuildError` if the edition does not validate.
    """
    edition_path = Path(edition_path)
    output_dir = Path(output_dir)

    report = validate_edition(edition_path)
    if not report.is_valid:
        details = "\n".join(f"- {i.message}" for i in report.errors)
        raise BuildError(f"Edition failed validation:\n{details}")

    config = json.loads((edition_path / "config.json").read_text(encoding="utf-8"))
    manifest = json.loads((edition_path / "manifest.json").read_text(encoding="utf-8"))
    palette = Palette.from_file(edition_path / "palette.json")

    # Re-run manifest resolution to get the role -> file-entry mapping
    # (validate_edition() already proved this is error-free).
    inner_report = report.__class__(edition_path=edition_path)
    files_by_role = validate_manifest_files(manifest, edition_path, inner_report)

    theme_xml = render_theme_xml(config, palette, files_by_role, template_dir=template_dir)

    with _workdir() as workdir:
        assets_src = edition_path
        if skip_optimize:
            optimized_root = assets_src
        else:
            optimized_root = workdir / "optimized"
            optimize_directory(assets_src, optimized_root)

        theme_tree = workdir / "theme"
        assemble_theme_tree(optimized_root, files_by_role, theme_xml, theme_tree)

        theme_name = safe_theme_dirname(config["name"])
        output_zip = output_dir / f"{theme_name}.zip"
        zip_theme_tree(theme_tree, output_zip)

    return BuildResult(
        output_zip=output_zip,
        theme_name=config["name"],
        warnings=[w.message for w in report.warnings],
    )
