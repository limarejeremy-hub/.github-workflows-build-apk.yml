# Creating an edition

An **edition** is a folder you fully control. Scaffold one with:

```bash
limare-theme init "My Theme"
```

This creates:

```
My Theme/
├── assets/
├── config.json
├── manifest.json
└── palette.json
```

You still need to add a `preview.png` and your own artwork under `assets/`.

## config.json

| Key | Type | Required | Notes |
|---|---|---|---|
| `name` | string | yes | Theme title, shown on-device. |
| `version` | string | yes | Must look like `xx.xx` (e.g. `"01.00"`) — the on-device XML parser rejects other formats. |
| `author` | string | yes | Shown as the theme's provider. |
| `description` | string | yes | Free text, used in your own docs/repo listing only. |
| `wave_type` | int | no | Background wave animation id (default `0`). Sony's full enum isn't publicly documented; `0` and `24` are both known-working values from real themes. |
| `date_layout` | int | no | Lock screen date layout id (default `0`). |
| `font_shadow` | bool | no | Whether home-screen text gets a drop shadow (default `true`). |

## manifest.json

Declares every file you're supplying and the CTM **role** it fills:

```json
{
  "files": [
    {"path": "assets/home_background.png", "role": "home_background"},
    {"path": "assets/home_background_thumb.png", "role": "home_background_thumbnail"},
    {"path": "assets/start_screen.png", "role": "start_screen"},
    {"path": "assets/notice_icon.png", "role": "notice_icon"},
    {"path": "assets/preview_home.png", "role": "preview_home"},
    {"path": "assets/preview_start.png", "role": "preview_start"},
    {"path": "assets/preview_package.png", "role": "preview_package"}
  ]
}
```

Each entry may optionally set:

- `width` / `height` — have the validator enforce an exact pixel size for
  that file (must supply both, or neither).
- `required` (default `true`) — set to `false` to declare a role without
  supplying the file yet (e.g. an icon override you haven't drawn). A
  missing optional file is skipped silently and simply won't appear in
  the generated `theme.xml`; if you do supply the file, it's still fully
  validated. Note this can't be used to opt out of the seven innately
  required CTM roles (`home_background`, `start_screen`, ...) — those are
  required by the format itself, not by this flag.

See [Assets](assets.md) for the full role list, defaults, and which
dimensions are actually sourced vs. left up to you.

## palette.json

Semantic colour names, as `#RRGGBB` or `#AARRGGBB`:

```json
{
  "colors": {
    "font": "#FFFFFF",
    "bar": "#FF1A1A1A",
    "notify_bg": "#64FFFFFF"
  }
}
```

Any key you omit falls back to a neutral default (see
`limare_theme_engine.palette.DEFAULT_COLORS`) so a minimal palette still
produces a valid `theme.xml`.

## Validating

```bash
limare-theme validate "My Theme"
```

Fix every `[ERROR]` line before building — `limare-theme build` refuses to
run on an edition that fails validation. `[WARNING]` lines (e.g. an
unconventional `version` string) don't block the build but are worth a
look.

## Next

Once validation is clean, head to [Building](build.md).
