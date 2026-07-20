# limare-theme-engine

`limare-theme-engine` is a Python SDK and CLI that turns your own PS Vita
theme artwork into an installable [Custom Themes Manager](https://www.gamebrew.org/wiki/Custom_Themes_Manager_Vita)
(CTM) package.

!!! warning "No artwork included or generated"
    This engine does not know or generate any visual content. It assembles,
    validates, optimizes and packages assets **you** provide. The public
    repository only ships generic, neutral example assets (flat colours and
    gradients) — never licensed characters, games, or franchise artwork.
    Every user is responsible for the visuals they supply.

## Pipeline

```
edition/ (your assets + JSON descriptors)
      │
      ▼
  validate   → required files present? PNGs well-formed? dimensions correct?
      │
      ▼
  optimize   → lossless PNG re-encoding, no visible quality loss
      │
      ▼
  xml_generator → render theme.xml from your config + palette + manifest
      │
      ▼
  package    → assemble the on-device CTM folder layout, zip it
      │
      ▼
output/<Name>.zip  (installable via Custom Themes Manager)
```

Continue to [Installation](installation.md) to get started, or jump to
[Creating an edition](creating-an-edition.md) if the SDK is already
installed.
