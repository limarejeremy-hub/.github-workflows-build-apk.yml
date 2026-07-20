# Assets

Every asset is declared in `manifest.json` with a `path` and a `role`. The
engine never generates or invents image content — it only checks what you
give it.

## Required roles

These seven roles must be present for `limare-theme build` to succeed,
because they map to fields that a real, installed `theme.xml` always
carries:

| Role | Typical filename | Maps to | Enforced size |
|---|---|---|---|
| `home_background` | `home_background.png` | `m_imageFilePath` (all 10 `BackgroundParam` slots) | **960×544** |
| `home_background_thumbnail` | `..._thumb.png` | `m_thumbnailFilePath` | not enforced — see note below |
| `start_screen` | `start_screen.png` | `StartScreenProperty/m_filePath` | **960×544** |
| `notice_icon` | `notice_icon.png` | `m_noNoticeFilePath` / `m_newNoticeFilePath` | **120×110** |
| `preview_home` | `preview_home.png` | `m_homePreviewFilePath` | not enforced |
| `preview_start` | `preview_start.png` | `m_startPreviewFilePath` | not enforced |
| `preview_package` | `preview_package.png` | `m_packageImageFilePath` | not enforced |

## Optional roles

| Role | Maps to |
|---|---|
| `icon_<key>` (e.g. `icon_music`, `icon_settings`) | `m_<key>/m_iconFilePath`, one of Sony's stock app icon slots |
| `bgm` | `m_bgmFilePath` (background audio, `.at9`) |
| `base_page` | `m_basePageFilePath` |
| `current_page` | `m_curPageFilePath` |

Valid `icon_<key>` suffixes: `browser`, `calendar`, `camera`, `email`,
`friend`, `hostCollabo`, `message`, `music`, `near`, `parental`, `party`,
`power`, `ps3Link`, `ps4Link`, `settings`, `trophy`, `video`. Any icon you
don't supply is simply omitted from `theme.xml`, which leaves the system's
default icon in place on-device.

## Why some dimensions aren't enforced

Only `home_background`, `start_screen`, and `notice_icon` have a
built-in expected size, because those are the only ones backed by a
concrete source (the Vita's physical LCD resolution for the two
full-bleed backgrounds, and an inline comment found in a real, installed
`theme.xml` for the notice icon — see [Compatibility](compatibility.md)
for citations). Community sources disagree or are silent on the exact
thumbnail/preview pixel sizes CTM's validator expects, so guessing a
number here would be indistinguishable from inventing one.

If you know the exact size your target CTM/repository version expects,
declare it explicitly per file in `manifest.json`:

```json
{"path": "assets/home_background_thumb.png", "role": "home_background_thumbnail", "width": 226, "height": 128}
```

and the validator will enforce it.

## PNG requirements

All assets must be genuine PNG files (correct signature, decodable,
matching the declared format) — corrupted or renamed files are rejected
during validation, before any build is attempted.
