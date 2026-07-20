from __future__ import annotations

from PIL import Image, PngImagePlugin

from limare_theme_engine.optimize import optimize_directory, optimize_png


def test_optimize_png_preserves_rgb_pixels(tmp_path):
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    Image.new("RGB", (8, 8), (12, 34, 56)).save(src)

    optimize_png(src, dst)

    with Image.open(dst) as im:
        assert im.size == (8, 8)
        assert im.convert("RGB").getpixel((0, 0)) == (12, 34, 56)


def test_optimize_png_preserves_palette_mode_colours(tmp_path):
    # Regression test: Image.frombytes(im.mode, im.size, im.tobytes()) on a
    # "P" (indexed/palette) image copies raw palette *indices* without the
    # palette table itself, silently turning every pixel black. Many
    # pixel-art theme assets are exported in palette mode, so this must
    # round-trip exactly.
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    im = Image.new("P", (4, 4))
    im.putpalette([255, 0, 0, 0, 255, 0, 0, 0, 255] + [0] * (256 * 3 - 9))
    im.putpixel((0, 0), 0)  # red
    im.putpixel((1, 0), 1)  # green
    im.putpixel((2, 0), 2)  # blue
    im.save(src)

    optimize_png(src, dst)

    before = Image.open(src).convert("RGB")
    after = Image.open(dst).convert("RGB")
    for x in range(3):
        assert after.getpixel((x, 0)) == before.getpixel((x, 0))


def test_optimize_png_preserves_alpha_channel(tmp_path):
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    Image.new("RGBA", (2, 2), (10, 20, 30, 128)).save(src)

    optimize_png(src, dst)

    with Image.open(dst) as im:
        assert im.getpixel((0, 0)) == (10, 20, 30, 128)


def test_optimize_png_strips_text_metadata(tmp_path):
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    info = PngImagePlugin.PngInfo()
    info.add_text("Comment", "some editor left this behind")
    Image.new("RGB", (4, 4), (1, 2, 3)).save(src, pnginfo=info)

    optimize_png(src, dst)

    with Image.open(dst) as im:
        assert "Comment" not in im.text


def test_optimize_directory_mirrors_tree_and_copies_non_png(tmp_path):
    src_dir = tmp_path / "src"
    dst_dir = tmp_path / "dst"
    (src_dir / "assets").mkdir(parents=True)
    Image.new("RGB", (4, 4), (1, 2, 3)).save(src_dir / "assets" / "a.png")
    (src_dir / "config.json").write_text("{}", encoding="utf-8")

    written = optimize_directory(src_dir, dst_dir)

    assert (dst_dir / "assets" / "a.png").is_file()
    assert (dst_dir / "config.json").read_text(encoding="utf-8") == "{}"
    assert set(written) == {dst_dir / "assets" / "a.png", dst_dir / "config.json"}
    with Image.open(dst_dir / "assets" / "a.png") as im:
        assert im.convert("RGB").getpixel((0, 0)) == (1, 2, 3)
