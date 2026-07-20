"""``limare-theme`` command-line interface."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from . import __version__
from .build import BuildError, build_edition
from .discovery import ROLE_ALIASES
from .validate import REQUIRED_ROLES, validate_edition

_CONFIG_TEMPLATE = {
    "name": "My Theme",
    "version": "01.00",
    "author": "Your Name",
    "description": "A custom PS Vita theme.",
    "wave_type": 0,
    "date_layout": 0,
    "font_shadow": True,
}


@click.group()
@click.version_option(__version__, prog_name="limare-theme")
def main() -> None:
    """limare-theme-engine: build PS Vita CTM themes from your own assets."""


@main.command()
@click.argument("edition_path", type=click.Path(path_type=Path))
@click.option(
    "-o", "--output", "output_dir", type=click.Path(path_type=Path), default=Path("output"),
    show_default=True, help="Directory the built .zip is written to.",
)
@click.option("--skip-optimize", is_flag=True, help="Skip lossless PNG re-encoding.")
def build(edition_path: Path, output_dir: Path, skip_optimize: bool) -> None:
    """Build EDITION_PATH into an installable CTM theme .zip."""
    try:
        result = build_edition(edition_path, output_dir, skip_optimize=skip_optimize)
    except BuildError as exc:
        click.secho(str(exc), fg="red", err=True)
        raise SystemExit(1) from exc

    for warning in result.warnings:
        click.secho(f"[WARNING] {warning}", fg="yellow", err=True)
    click.secho(f"Built '{result.theme_name}' -> {result.output_zip}", fg="green")


@main.command()
@click.argument("edition_path", type=click.Path(path_type=Path))
def validate(edition_path: Path) -> None:
    """Validate EDITION_PATH and print a report."""
    report = validate_edition(edition_path)
    click.echo(str(report))
    if not report.is_valid:
        raise SystemExit(1)


@main.command()
@click.argument("edition_path", type=click.Path(path_type=Path))
def scan(edition_path: Path) -> None:
    """Show which file fills each CTM role for EDITION_PATH, without building."""
    edition_path = Path(edition_path)
    manifest_path = edition_path / "manifest.json"
    mode = "explicit manifest.json" if manifest_path.is_file() else "auto-detected from assets/"
    click.echo(f"Role resolution for {edition_path} ({mode}):")

    report = validate_edition(edition_path)
    if report.files_by_role:
        for role in sorted(report.files_by_role):
            click.echo(f"  {role:28s} -> {report.files_by_role[role]['path']}")
    else:
        click.echo("  (no roles resolved)")

    for issue in report.issues:
        color = "red" if issue.level == "error" else "yellow"
        click.secho(f"[{issue.level.upper()}] {issue.message}", fg=color, err=True)

    if not report.is_valid:
        raise SystemExit(1)


@main.command()
@click.argument("name")
@click.option(
    "-d", "--dest", "dest_dir", type=click.Path(path_type=Path), default=None,
    help="Directory to scaffold into (defaults to ./<name>).",
)
def init(name: str, dest_dir: Path | None) -> None:
    """Scaffold a new edition named NAME (config.json + assets/ only).

    No manifest.json or palette.json is created: drop PNGs into assets/
    using the naming conventions below and limare-theme will detect their
    roles automatically. Both files remain fully supported if you want
    explicit control instead -- see docs/creating-an-edition.md.
    """
    target = dest_dir or Path(name)
    if target.exists() and any(target.iterdir()):
        click.secho(f"Refusing to init into non-empty directory: {target}", fg="red", err=True)
        raise SystemExit(1)

    (target / "assets").mkdir(parents=True, exist_ok=True)

    config = {**_CONFIG_TEMPLATE, "name": name}
    (target / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    click.secho(f"Scaffolded new edition at {target}", fg="green")
    click.echo(
        f"\nAdd these PNGs to {target / 'assets'} (filenames matter, roles are automatic):\n"
    )
    for role in REQUIRED_ROLES:
        click.echo(f"  {ROLE_ALIASES[role][0]:28s} (role: {role})")
    click.echo(
        f"\nOptionally also add {target / 'preview.png'} (repo listing thumbnail), "
        "a palette.json for custom colours, or icon_<name>.png overrides "
        "(see docs/assets.md).\n"
        f"Then run:\n"
        f"  limare-theme scan {target}\n"
        f"  limare-theme validate {target}\n"
        f"  limare-theme build {target}"
    )


if __name__ == "__main__":
    sys.exit(main())
