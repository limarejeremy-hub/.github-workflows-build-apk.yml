# limare-theme-engine

A Python SDK and CLI for building [PlayStation Vita](https://en.wikipedia.org/wiki/PlayStation_Vita)
Custom Themes Manager (CTM) themes from your own graphical assets.

`limare-theme-engine` does not know or generate any visual content. Given an
**edition** — a folder of PNGs you supply, plus a `config.json` — it
auto-detects each asset's role from its filename, validates it, losslessly
optimizes it, generates a spec-compliant `theme.xml`, and packages
everything into a `.zip` that
[Custom Themes Manager](https://www.gamebrew.org/wiki/Custom_Themes_Manager_Vita)
can install. Adding a new theme is purely a matter of dropping assets into
a folder — the engine itself never needs to change.

> **Ce projet ne fournit ni ne génère aucun asset protégé par des droits
> d'auteur ou des marques déposées. Chaque utilisateur est responsable des
> visuels qu'il fournit.**

## What it does

- **Discovers**: auto-detects each asset's CTM role from its filename
  (`home_background.png`, `start_screen.png`, ...) — no manifest to
  hand-write for a standard edition.
- **Validates**: required files present, PNG format/dimensions/corruption
  checks, well-formed `theme.xml` output.
- **Optimizes**: lossless PNG re-encoding (no visible quality loss).
- **Generates**: `theme.xml` from a Jinja2 template, filled in from your
  `config.json` (plus an optional `palette.json` for custom colours).
- **Packages**: assembles the on-device CTM folder layout and zips it.

It never invents, downloads, or draws artwork. If an asset is missing, the
build fails with a clear validation error instead of guessing.

## Installation

```bash
git clone https://github.com/limarejeremy-hub/.github-workflows-build-apk.yml
cd .github-workflows-build-apk.yml
pip install -e ".[dev]"
```

Requires Python 3.10+.

## CLI usage

```bash
# Scaffold a new edition (just config.json + assets/)
limare-theme init "My Theme"

# Preview which file was matched to which CTM role
limare-theme scan "My Theme"

# Validate an edition and print a report of any problems
limare-theme validate examples/aurora

# Build an edition into output/<Name>.zip
limare-theme build examples/aurora
```

## Anatomy of an edition

The zero-config workflow — drop assets, run one command:

```
my-edition/
├── assets/
│   ├── home_background.png
│   ├── home_background_thumb.png
│   ├── start_screen.png
│   ├── notice_icon.png
│   ├── preview_home.png
│   ├── preview_start.png
│   └── preview_package.png
└── config.json      # name, version, author, description
```

`manifest.json` (explicit role mapping), `palette.json` (custom colours)
and `preview.png` (repo listing thumbnail) are all optional add-ons for
when you need more control — see `docs/creating-an-edition.md` for the
full reference. `examples/aurora` demonstrates the zero-config path;
`examples/minimal`, `examples/synthwave`, `examples/retro` show the
explicit-manifest form. All four are generic, non-infringing sample
editions.

## Compatibility

`theme.xml` generation targets the native CTM theme format used by Custom
Themes Manager on HENkaku/Ensō/h-encore(²)-enabled PS Vita and PSTV
consoles (firmware 3.60–3.74). See `docs/compatibility.md` for sourced
details and citations — asset dimensions that aren't backed by a concrete
source are left unenforced by default rather than guessed; you can supply
your own expected `width`/`height` per file in `manifest.json`.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
mkdocs serve  # docs/ site, http://127.0.0.1:8000
```

## License

MIT — see [LICENSE](LICENSE).
