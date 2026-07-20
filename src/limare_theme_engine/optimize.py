"""Lossless PNG optimisation.

Nothing here alters a single visible pixel: images are re-encoded with a
better DEFLATE strategy and stripped of non-essential metadata (EXIF,
timestamps, text chunks). This trims package size without any visible
quality loss.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image


def optimize_png(src: Path, dst: Path) -> None:
    """Re-encode a PNG from ``src`` into ``dst`` losslessly.

    ``dst`` may equal ``src``. The pixel data, mode, and size are preserved
    exactly; only the container encoding and metadata change.
    """
    with Image.open(src) as im:
        im.load()
        # im.copy() preserves pixel data *and* the palette table for indexed
        # ("P" mode) images -- Image.frombytes(im.mode, im.size, im.tobytes())
        # does not, since raw palette-mode bytes are indices, not colours, and
        # silently produced a black image for any indexed PNG. Only the
        # incidental metadata (EXIF, text chunks, timestamps) is dropped;
        # transparency/gamma/ICC data that affects how the image actually
        # renders is kept.
        clean = im.copy()
        clean.info = {
            key: value
            for key, value in im.info.items()
            if key in ("transparency", "gamma", "dpi", "icc_profile")
        }
        dst.parent.mkdir(parents=True, exist_ok=True)
        clean.save(dst, format="PNG", optimize=True, compress_level=9)


def optimize_directory(src_dir: Path, dst_dir: Path) -> list[Path]:
    """Optimise every ``*.png`` file under ``src_dir`` into ``dst_dir``.

    Non-PNG files are copied through unchanged. Returns the list of files
    written under ``dst_dir``.
    """
    import shutil

    written: list[Path] = []
    for src in sorted(src_dir.rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(src_dir)
        dst = dst_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() == ".png":
            optimize_png(src, dst)
        else:
            shutil.copy2(src, dst)
        written.append(dst)
    return written
