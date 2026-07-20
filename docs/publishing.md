# Publishing

`limare-theme-engine` only builds the package; distribution is up to you.

## Before you publish

- **Rights**: only publish themes built from assets you own or are
  licensed to redistribute. Never commit or share game/franchise artwork
  through this project or its issue tracker.
- **Test on real hardware** (or at least in an emulator that renders
  LiveArea/CTM themes) before sharing — this SDK validates structure and
  dimensions, it cannot confirm how the Vita's theme renderer will draw
  your specific colours/animation settings.
- **Re-run validation** after any manual edit to the built folder:
  `limare-theme validate path/to/edition`.

## Where themes get shared

The PS Vita homebrew scene mostly distributes custom themes as a zip
users manually place under `ux0:/customtheme/`, or through community
repositories browsable from inside Custom Themes Manager itself (see
[Compatibility](compatibility.md) for pointers). This project does not
upload anywhere on your behalf.

## Versioning your edition

Bump `config.json`'s `version` (format `xx.xx`) whenever you change
assets or colours, so users and repositories can tell releases apart.
