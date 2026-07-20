"""``limare-theme`` command-line interface."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from . import __version__
from .build import BuildError, build_edition
from .validate import validate_edition

_CONFIG_TEMPLATE = {
    "name": "My Theme",
    "version": "01.00",
    "author": "Your Name",
    "description": "A custom PS Vita theme.",
    "wave_type": 0,
    "date_layout": 0,
    "font_shadow": True,
}

_MANIFEST_TEMPLATE = {
    "files": [
        {"path": "assets/home_background.png", "role": "home_background"},
        {"path": "assets/home_background_thumb.png", "role": "home_background_thumbnail"},
        {"path": "assets/start_screen.png", "role": "start_screen"},
        {"path": "assets/notice_icon.png", "role": "notice_icon"},
        {"path": "assets/preview_home.png", "role": "preview_home"},
        {"path": "assets/preview_start.png", "role": "preview_start"},
        {"path": "assets/preview_package.png", "role": "preview_package"},
    ]
}

_PALETTE_TEMPLATE = {
    "colors": {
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
@click.argument("name")
@click.option(
    "-d", "--dest", "dest_dir", type=click.Path(path_type=Path), default=None,
    help="Directory to scaffold into (defaults to ./<name>).",
)
def init(name: str, dest_dir: Path | None) -> None:
    """Scaffold a new, empty edition named NAME."""
    target = dest_dir or Path(name)
    if target.exists() and any(target.iterdir()):
        click.secho(f"Refusing to init into non-empty directory: {target}", fg="red", err=True)
        raise SystemExit(1)

    (target / "assets").mkdir(parents=True, exist_ok=True)

    config = {**_CONFIG_TEMPLATE, "name": name}
    (target / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    (target / "manifest.json").write_text(
        json.dumps(_MANIFEST_TEMPLATE, indent=2) + "\n", encoding="utf-8"
    )
    (target / "palette.json").write_text(
        json.dumps(_PALETTE_TEMPLATE, indent=2) + "\n", encoding="utf-8"
    )

    click.secho(f"Scaffolded new edition at {target}", fg="green")
    click.echo(
        "Next steps:\n"
        f"  1. Add your own PNG assets under {target / 'assets'}\n"
        f"  2. Add a {target / 'preview.png'}\n"
        f"  3. Edit config.json, manifest.json and palette.json to match\n"
        f"  4. Run: limare-theme validate {target}\n"
        f"  5. Run: limare-theme build {target}"
    )


if __name__ == "__main__":
    sys.exit(main())
