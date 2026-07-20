# Installation

## Requirements

- Python 3.10+
- pip

## From source (editable install)

```bash
git clone https://github.com/limarejeremy-hub/.github-workflows-build-apk.yml
cd .github-workflows-build-apk.yml
pip install -e ".[dev]"
```

The `[dev]` extra pulls in `pytest`, `ruff` and `mkdocs` in addition to the
runtime dependencies (`click`, `Jinja2`, `Pillow`). If you only need the
CLI, drop the extra:

```bash
pip install -e .
```

!!! note "Editable install only, for now"
    `limare-theme-engine` currently locates its `templates/theme.xml.j2`
    relative to the source checkout, so it must be installed with `-e`
    (editable mode). A regular `pip install .` / wheel build is not yet
    supported.

## Verify

```bash
limare-theme --version
limare-theme validate examples/minimal
```

If both commands succeed, you're ready to
[create your own edition](creating-an-edition.md).
