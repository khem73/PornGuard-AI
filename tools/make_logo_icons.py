"""Generate extension and store icons from the full cat mascot logo.

Run from the project root: python tools/make_logo_icons.py
The supplied illustration is preserved in full; only proportional resizing and
transparent square padding are applied.
"""
from __future__ import annotations

import os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "assets", "logo.png")
OUT_DIR = os.path.join(BASE, "extension", "icons")
ASSET_DIR = os.path.join(BASE, "assets")
STORE_DIR = os.path.join(BASE, "store")
EDGE_DIR = os.path.join(BASE, "release", "edge-addons", "assets")


def mascot_square(size: int) -> Image.Image:
    source = Image.open(SRC).convert("RGBA")
    source.thumbnail((int(size * .975), int(size * .975)), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(source, ((size - source.width) // 2, (size - source.height) // 2))
    return canvas


def main() -> None:
    if not os.path.isfile(SRC):
        raise SystemExit(f"missing cat mascot logo: {SRC}")
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(STORE_DIR, exist_ok=True)
    os.makedirs(EDGE_DIR, exist_ok=True)
    for size in (16, 32, 48, 128):
        path = os.path.join(OUT_DIR, f"icon{size}.png")
        mascot_square(size).save(path, "PNG", optimize=True)
        print(f"wrote {path} ({size}x{size})")
    big = mascot_square(512)
    big.save(os.path.join(ASSET_DIR, "icon512.png"), "PNG", optimize=True)
    big.save(os.path.join(STORE_DIR, "icon-512.png"), "PNG", optimize=True)
    mascot_square(300).save(os.path.join(STORE_DIR, "edge-logo-300.png"), "PNG", optimize=True)
    mascot_square(300).save(os.path.join(EDGE_DIR, "edge-logo-300.png"), "PNG", optimize=True)
    print("wrote cat mascot icons for Chromium, Chrome Web Store, and Edge Add-ons")


if __name__ == "__main__":
    main()
