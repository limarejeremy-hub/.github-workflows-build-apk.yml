# Compatibility

This page summarizes what documentary research turned up about Custom
Themes Manager (CTM) and the native PS Vita theme format. Where sources
disagree or say nothing concrete, that's stated explicitly rather than
filled in with a guess — see [Assets](assets.md) for how that translates
into what the validator does and doesn't enforce.

## Firmware / CFW range

Custom Themes Manager is a homebrew VPK that needs a jailbroken Vita or
PSTV. It is not tied to one firmware version by itself — it runs on
whatever HENkaku-family exploit chain your console's firmware supports:

| Firmware | Exploit | Notes |
|---|---|---|
| 3.60 | HENkaku / Ensō | The most-documented "golden" firmware for homebrew/plugin compatibility; Ensō makes the jailbreak persistent across reboots. |
| 3.65 – 3.68 | h-encore | Non-persistent per boot unless paired with Ensō on 3.65. |
| 3.65 – 3.73 (3.74 reported working, undocumented officially) | h-encore² | Covers later official firmware updates. |

Since **HENkaku R7**, CTM additionally requires "unsafe homebrew" to be
enabled in the HENkaku/enso settings menu, because installing/removing
themes means writing to the Vita's internal theme database.

In short: any Vita/PSTV on firmware **3.60 through 3.74** with a working
HENkaku-family jailbreak and unsafe homebrew enabled should be able to run
CTM and install themes built by this SDK. This project cannot verify
on-device behaviour itself — test your build on real hardware before
relying on it.

Sources: [GameBrew — Custom Themes Manager Vita](https://www.gamebrew.org/wiki/Custom_Themes_Manager_Vita),
[CFWaifu — Installing h-encore](https://www.cfwaifu.com/h-encore/),
[CFWaifu — Installing h-encore²](https://www.cfwaifu.com/h-encore-2/),
[GBAtemp — h-encore² supports 3.71](https://gbatemp.net/threads/h-encore2-has-been-released-supports-playstation-vita-firmware-3-71.546811/).

## theme.xml structure

The `theme.xml.j2` template ships with this SDK mirrors the structure
found in a real, installed native theme (`format-ver="01.00"`), not an
invented schema: `HomeProperty` (10 `BackgroundParam` slots, home icons,
background music), `InfomationBarProperty` (notice bar colours/icons),
`InfomationProperty` (multi-language title/provider, content version,
previews), and `StartScreenProperty` (lock screen background and colours).

Confirmed, reusable details from that source file:

- `m_contentVer` **must** be in `xx.xx` format or the on-device XML parser
  rejects the theme — `limare-theme validate` warns if `config.json`'s
  `version` doesn't look like that.
- The notice-bar icon (`m_noNoticeFilePath` / `m_newNoticeFilePath`) is
  **120×110px** (from an inline comment in the source file).
- Colour fields mix two encodings in the same document: some are 6-digit
  `RRGGBB` (e.g. `m_fontColor`), others are 8-digit `AARRGGBB` with an
  explicit alpha channel (e.g. `m_barColor`, `m_notifyBgColor`).
  `limare_theme_engine.palette` handles both.

## Asset dimensions

- **960×544** — the Vita LCD's physical resolution; used by this SDK as
  the default expected size for full-bleed backgrounds (`home_background`,
  `start_screen`). Community theme-creation guides consistently target
  this canvas for native themes.
- **960×512** with an 8-bit colour depth, and a **360×192** 8-bit preview,
  are documented for the *separate*, simpler Settings → wallpaper picker
  feature (not the CTM native theme format) — the Vita's top 32px status
  bar covers that gap. This SDK does not apply that spec to CTM roles, to
  avoid conflating two different Sony features.
- **120×110** — notice bar icon, confirmed as above.
- Thumbnail (`home_background_thumbnail`) and preview
  (`preview_home`/`preview_start`/`preview_package`) pixel sizes are
  **not** documented in any source found during research. Community theme
  repositories mention that submissions must "pass validation" without
  publishing the exact numbers. Rather than invent a figure, this SDK
  leaves those roles dimension-unchecked by default; declare `width`/
  `height` explicitly in `manifest.json` if you know your target
  repository's requirement.

Sources: [ConsoleMods Wiki — Creating Custom Themes](https://consolemods.org/wiki/Vita:Creating_Custom_Themes),
[PSDevWiki — Themes](https://www.psdevwiki.com/vita/Themes),
[GBAtemp — Vita wallpaper/lockscreen hints](https://gbatemp.net/threads/helpful-hints-for-making-your-own-vita-wallpaper-or-lockscreen.671882/),
a real `theme.xml` inspected from
[c2t-r/PSVita_CustomTheme_Hu-Tao](https://github.com/c2t-r/PSVita_CustomTheme_Hu-Tao).

## What's left unverified

- The full valid range/meaning of `m_waveType` (Sony's background wave
  animation enum) is not publicly documented; `0` and `24` are both known
  to work from real themes, but the complete set of valid values isn't.
- Whether CTM's parser tolerates an entirely omitted optional tag (icons,
  BGM, `base_page`/`current_page`) the way this SDK emits it has not been
  confirmed against the parser's source — only inferred from the fact
  that different real-world themes omit different optional fields.

If you can verify or correct any of the above against CTM's source or
on-device testing, please open an issue/PR with the finding.
