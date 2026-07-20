# Changelog

## 0.2.0

**New editions need nothing but `assets/` + `config.json`.**

- Added `discovery.py`: asset roles are now auto-detected from filename
  conventions (`home_background.png`, `start_screen.png`, ...) when no
  `manifest.json` is present, instead of requiring one to be hand-written.
- `manifest.json` is now optional. It still works exactly as before and
  takes priority when present (e.g. for non-standard filenames, custom
  dimensions, or icon overrides).
- `palette.json` is now optional; an edition without one builds with
  `palette.DEFAULT_COLORS`.
- `preview.png` is now optional (warns, doesn't block the build).
- Added `limare-theme scan <edition>`: prints the resolved role -> file
  mapping without building, so you can check auto-detection before running
  a full build.
- `limare-theme init` now scaffolds only `config.json` + `assets/`, and
  prints the exact filenames to drop into `assets/`.
- Added the `aurora` example: a real edition built from nothing but
  `assets/` + `config.json`, proving the zero-config path end to end.
- Fixed a bug where lossless PNG optimization corrupted palette-mode
  ("P" mode / indexed-colour) images to solid black.
- Fixed `manifest.json`'s per-file `"required": false` being parsed but
  never actually honoured.

## 0.1.0

Initial release: `validate` / `build` / `init` CLI, `theme.xml` generation
from a Jinja2 template mirroring a real CTM theme, lossless PNG
optimisation, three example editions (`minimal`, `synthwave`, `retro`).
