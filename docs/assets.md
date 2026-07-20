# Assets

Every asset fills a CTM **role**. By default a role is resolved by
matching filenames in `assets/` against the conventions below
(`discovery.py`); writing a `manifest.json` is only needed to override
that (see [Creating an edition](creating-an-edition.md)). Either way, the
engine never generates or invents image content — it only checks what you
give it. Run `limare-theme scan <edition>` any time to see the resolved
role -> file mapping.

## Required roles

These seven roles must be present for `limare-theme build` to succeed,
because they map to fields that a real, installed `theme.xml` always
carries:

| Role | Auto-detected filename(s) | Maps to | Enforced size |
|---|---|---|---|
| `home_background` | `home_background.png`, `background.png`, `home.png` | `m_imageFilePath` (all 10 `BackgroundParam` slots) | **960×544** |
| `home_background_thumbnail` | `home_background_thumb.png`, `home_background_thumbnail.png`, `background_thumb.png` | `m_thumbnailFilePath` | not enforced — see note below |
| `start_screen` | `start_screen.png`, `lockscreen.png`, `lock_screen.png` | `StartScreenProperty/m_filePath` | **960×544** |
| `notice_icon` | `notice_icon.png`, `notice.png` | `m_noNoticeFilePath` / `m_newNoticeFilePath` | **120×110** |
| `preview_home` | `preview_home.png`, `preview_livearea.png` | `m_homePreviewFilePath` | not enforced |
| `preview_start` | `preview_start.png`, `preview_lockscreen.png` | `m_startPreviewFilePath` | not enforced |
| `preview_package` | `preview_package.png`, `preview_thumbnail.png` | `m_packageImageFilePath` | not enforced |

If more than one alias for the same role is present in `assets/` at once
(e.g. both `home_background.png` and `background.png`), validation fails
with an "ambiguous asset" error rather than silently picking one — rename
one of them, or add a `manifest.json` to be explicit.

## Optional roles

| Role | Auto-detected filename | Maps to |
|---|---|---|
| `icon_<key>` (e.g. `icon_music`, `icon_settings`) | `icon_<key>.png` | `m_<key>/m_iconFilePath`, one of Sony's stock app icon slots |
| `bgm` | `bgm.at9`, `theme.at9` | `m_bgmFilePath` (background audio) |
| `base_page` | `base_page.png` | `m_basePageFilePath` |
| `current_page` | `current_page.png` | `m_curPageFilePath` |

Valid `icon_<key>` suffixes: `browser`, `calendar`, `camera`, `email`,
`friend`, `hostCollabo`, `message`, `music`, `near`, `parental`, `party`,
`power`, `ps3Link`, `ps4Link`, `settings`, `trophy`, `video`. Any icon you
don't supply is simply omitted from `theme.xml`, which leaves the system's
default icon in place on-device.

A `.png` in `assets/` that doesn't match any role or alias above is not an
error — it's ignored, with a warning from `validate`/`scan` so you can
catch a typo (e.g. `home_backgroud.png`) instead of it silently doing
nothing.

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
