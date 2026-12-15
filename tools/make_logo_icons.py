"""Make the PornGuard AI icons from the logo.

Run from the guardian folder:  python tools/make_logo_icons.py

It reads `assets/logo.png`, cuts out the cat mark, makes the white background
transparent and writes the four store sizes into `extension/icons/`.
"""

from __future__ import annotations

import os

from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "assets", "logo.png")
OUT_DIR = os.path.join(BASE, "extension", "icons")
STORE_DIR = os.path.join(BASE, "assets")

# The cat head with the looking glass reads best at 32 px (crop B in
# tools/icon_crops.py). The box is a fraction of the picture.
CROP = (0.26, 0.14, 0.70, 0.55)
WHITE_KEEP = 238  # a pixel this bright is paper, not ink


def cut_mark() -> Image.Image:
    image = Image.open(SRC).convert("RGBA")
    width, height = image.size
    box = (
        int(CROP[0] * width),
        int(CROP[1] * height),
        int(CROP[2] * width),
        int(CROP[3] * height),
    )
    mark = image.crop(box)

    pixels = mark.load()
    width, height = mark.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if r >= WHITE_KEEP and g >= WHITE_KEEP and b >= WHITE_KEEP:
                pixels[x, y] = (r, g, b, 0)
            elif min(r, g, b) >= WHITE_KEEP - 12:
                # A soft edge: keep the colour, drop most of the paper.
                pixels[x, y] = (r, g, b, 90)
    return mark


def main() -> None:
    if not os.path.exists(SRC):
        raise SystemExit(f"missing logo: {SRC}")

    os.makedirs(OUT_DIR, exist_ok=True)
    mark = cut_mark()
    side = max(mark.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(mark, ((side - mark.size[0]) // 2, (side - mark.size[1]) // 2), mark)

    for size in (16, 32, 48, 128):
        icon = canvas.resize((size, size), Image.LANCZOS)
        path = os.path.join(OUT_DIR, f"icon{size}.png")
        icon.save(path, "PNG")
        print(f"wrote {path} ({size}x{size})")

    big = canvas.resize((512, 512), Image.LANCZOS)
    big_path = os.path.join(STORE_DIR, "icon512.png")
    big.save(big_path, "PNG")
    print(f"wrote {big_path} (512x512)")

    preview = os.path.join(STORE_DIR, "icon-preview.png")
    tiles = Image.new("RGBA", (16 + 32 + 48 + 128 + 40, 128), (255, 255, 255, 255))
    x = 0
    for size in (16, 32, 48, 128):
        tiles.paste(canvas.resize((size, size), Image.LANCZOS), (x, 128 - size), canvas.resize((size, size), Image.LANCZOS))
        x += size + 10
    tiles.save(preview, "PNG")
    print(f"wrote {preview}")


if __name__ == "__main__":
    main()
