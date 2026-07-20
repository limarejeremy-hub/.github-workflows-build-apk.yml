from __future__ import annotations

import zipfile

from limare_theme_engine.package import (
    assemble_theme_tree,
    safe_theme_dirname,
    zip_theme_tree,
)


def test_safe_theme_dirname_strips_unsafe_chars():
    assert safe_theme_dirname("My Cool Theme!") == "My_Cool_Theme"
    assert safe_theme_dirname("  leading-trailing_  ") == "leading-trailing"
    assert safe_theme_dirname("") == "theme"
    assert safe_theme_dirname("already-safe.name") == "already-safe.name"


def test_assemble_theme_tree_flattens_assets(tmp_path):
    edition = tmp_path / "edition"
    (edition / "assets").mkdir(parents=True)
    (edition / "assets" / "bg.png").write_bytes(b"fake-png-bytes")

    files_by_role = {"home_background": {"path": "assets/bg.png"}}
    dest = tmp_path / "theme-tree"
    assemble_theme_tree(edition, files_by_role, "<theme/>", dest)

    assert (dest / "bg.png").read_bytes() == b"fake-png-bytes"
    assert (dest / "theme.xml").read_text() == "<theme/>"


def test_zip_theme_tree_round_trip(tmp_path):
    tree = tmp_path / "tree"
    tree.mkdir()
    (tree / "theme.xml").write_text("<theme/>", encoding="utf-8")
    (tree / "bg.png").write_bytes(b"data")

    output_zip = tmp_path / "out" / "Theme.zip"
    result = zip_theme_tree(tree, output_zip)

    assert result == output_zip
    with zipfile.ZipFile(output_zip) as zf:
        assert set(zf.namelist()) == {"theme.xml", "bg.png"}
        assert zf.read("theme.xml") == b"<theme/>"
