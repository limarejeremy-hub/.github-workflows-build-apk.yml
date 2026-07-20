# Creating an edition

An **edition** is a folder you fully control. Since v2, the only things it
strictly needs are `config.json` and an `assets/` directory — asset roles
are auto-detected from filename conventions, no manifest required. Scaffold
one with:

```bash
limare-theme init "My Theme"
```

This creates:

```
My Theme/
├── assets/
└── config.json
```

Add your artwork to `assets/` using the filenames below, then:

```bash
limare-theme scan "My Theme"      # preview which file fills which role
limare-theme validate "My Theme"  # full validation report
limare-theme build "My Theme"     # -> output/My_Theme.zip
```

## config.json

The one file every edition must have.

| Key | Type | Required | Notes |
|---|---|---|---|
| `name` | string | yes | Theme title, shown on-device. |
| `version` | string | yes | Must look like `xx.xx` (e.g. `"01.00"`) — the on-device XML parser rejects other formats. |
| `author` | string | yes | Shown as the theme's provider. |
| `description` | string | yes | Free text, used in your own docs/repo listing only. |
| `wave_type` | int | no | Background wave animation id (default `0`). Sony's full enum isn't publicly documented; `0` and `24` are both known-working values from real themes. |
| `date_layout` | int | no | Lock screen date layout id (default `0`). |
| `font_shadow` | bool | no | Whether home-screen text gets a drop shadow (default `true`). |

## assets/ — auto-detected roles

Drop PNGs into `assets/` using these filenames and `limare-theme` maps
them to CTM roles automatically — no other file needed. The seven roles
below are required; see [Assets](assets.md) for optional roles (icons,
background music) and the full alias list.

| Filename | Role |
|---|---|
| `home_background.png` | `home_background` |
| `home_background_thumb.png` | `home_background_thumbnail` |
| `start_screen.png` | `start_screen` |
| `notice_icon.png` | `notice_icon` |
| `preview_home.png` | `preview_home` |
| `preview_start.png` | `preview_start` |
| `preview_package.png` | `preview_package` |

Run `limare-theme scan "My Theme"` any time to see exactly which file was
matched to which role, and to catch typos (an unrecognized `.png` in
`assets/` produces a warning instead of silently doing nothing).

Optionally, also add a `preview.png` at the edition root (used for repo
listings, not by CTM itself — recommended but not required).

## manifest.json (optional, explicit override)

Skip this file entirely for the default zero-config workflow above. Write
one only when you need to:

- use filenames that don't match the auto-detected conventions,
- enforce a specific pixel size for a given file, or
- add optional roles like icon overrides (`icon_music`, ...) or `bgm`.

When present, `manifest.json` fully overrides auto-detection:

```json
{
  "files": [
    {"path": "assets/bg.png", "role": "home_background", "width": 960, "height": 544},
    {"path": "assets/icon_music.png", "role": "icon_music", "required": false}
  ]
}
```

Each entry may set:

- `width` / `height` — enforce an exact pixel size for that file (must
  supply both, or neither).
- `required` (default `true`) — set to `false` to declare a role without
  supplying the file yet. A missing optional file is skipped silently and
  won't appear in the generated `theme.xml`; if you do supply it, it's
  still fully validated. This can't be used to opt out of the seven
  innately required CTM roles — those are required by the format itself,
  not by this flag.

## palette.json (optional)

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

Skip this file to use `limare_theme_engine.palette.DEFAULT_COLORS`
entirely, or supply just the keys you want to override — anything you omit
falls back to the default.

## Validating

```bash
limare-theme validate "My Theme"
```

Fix every `[ERROR]` line before building — `limare-theme build` refuses to
run on an edition that fails validation. This includes an incorrectly
formatted `version` (must be `xx.xx`, e.g. `"01.00"`): a real install
failure on hardware (CTM error C2-17052-5) was traced back to exactly
this, so it's a hard error, not just a warning. `[WARNING]` lines (e.g. a
missing `preview.png`) don't block the build but are worth a look.

## Next

Once validation is clean, head to [Building](build.md).
