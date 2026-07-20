# Building

```bash
limare-theme build path/to/edition
```

This runs the full pipeline (validate → optimize → generate `theme.xml` →
package) and writes `output/<Name>.zip`.

## Options

| Flag | Effect |
|---|---|
| `-o, --output DIR` | Write the zip to `DIR` instead of `./output`. |
| `--skip-optimize` | Copy assets through unmodified instead of re-encoding PNGs (faster iteration while testing). |

## What's inside the zip

The archive is flat — `theme.xml` and every declared asset sit at the
**root** of the zip, with no enclosing folder. This matches how CTM reads
a theme folder: it only looks for `theme.xml` at the top level, not in
subdirectories.

```
My_Theme.zip
├── theme.xml
├── home_background.png
├── home_background_thumb.png
├── start_screen.png
├── notice_icon.png
├── preview_home.png
├── preview_start.png
└── preview_package.png
```

## Installing on a Vita

1. Copy the zip's *contents* into a single folder under `ux0:/customtheme/`
   on the console (or unzip it there directly).
2. Open Custom Themes Manager, choose "install from folder", and select it.

See [Compatibility](compatibility.md) for which firmware/CFW setups this
targets.
