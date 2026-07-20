# limare-theme-engine

A Python SDK and CLI for building [PlayStation Vita](https://en.wikipedia.org/wiki/PlayStation_Vita)
Custom Themes Manager (CTM) themes from your own graphical assets.

`limare-theme-engine` does not know or generate any visual content. Given an
**edition** — a folder of PNGs you supply, plus a small set of JSON
descriptors — it validates the assets, losslessly optimizes them, generates
a spec-compliant `theme.xml`, and packages everything into a `.zip` that
[Custom Themes Manager](https://www.gamebrew.org/wiki/Custom_Themes_Manager_Vita)
can install.

> **Ce projet ne fournit ni ne génère aucun asset protégé par des droits
> d'auteur ou des marques déposées. Chaque utilisateur est responsable des
> visuels qu'il fournit.**

## What it does

- **Validates**: required files present, PNG format/dimensions/corruption
  checks, well-formed `theme.xml` output.
- **Optimizes**: lossless PNG re-encoding (no visible quality loss).
- **Generates**: `theme.xml` from a Jinja2 template, filled in from your
  `config.json`, `palette.json` and `manifest.json`.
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
# Scaffold a new, empty edition
limare-theme init "My Theme"

# Validate an edition and print a report of any problems
limare-theme validate examples/minimal

# Build an edition into output/<Name>.zip
limare-theme build examples/minimal
```

## Anatomy of an edition

```
my-edition/
├── assets/
│   ├── home_background.png
│   ├── start_screen.png
│   └── ...
├── config.json      # name, version, author, description
├── manifest.json     # declared files + their CTM role
├── palette.json      # theme colours
└── preview.png
```

See `docs/creating-an-edition.md` for the full field reference, and
`examples/minimal`, `examples/synthwave`, `examples/retro` for working,
generic (non-infringing) sample editions.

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
