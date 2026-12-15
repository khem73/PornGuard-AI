"""Draw the Guardian extension icons.

Run from the project root:  python tools/make_icons.py
Writes icons/icon16.png, icon32.png, icon48.png and icon128.png.
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "extension", "icons")
ASSET_DIR = os.path.join(BASE, "assets")
SIZE = 512
NAVY = (16, 24, 40, 255)
TEAL = (20, 184, 166, 255)


def shield_points(w: int, h: int) -> list[tuple[float, float]]:
    """A simple shield: flat top, straight sides, round point at the bottom."""
    left = w * 0.22
    right = w * 0.78
    top = h * 0.16
    shoulder = h * 0.58
    bottom = h * 0.88
    mid = w * 0.5
    return [
        (left, top),
        (right, top),
        (right, shoulder),
        (mid, bottom),
        (left, shoulder),
    ]


def draw_icon() -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    d.rounded_rectangle(
        [0, 0, SIZE - 1, SIZE - 1], radius=int(SIZE * 0.22), fill=NAVY
    )
    d.polygon(shield_points(SIZE, SIZE), fill=TEAL)

    # White check mark inside the shield.
    d.line(
        [
            (SIZE * 0.38, SIZE * 0.47),
            (SIZE * 0.47, SIZE * 0.58),
            (SIZE * 0.63, SIZE * 0.37),
        ],
        fill=(255, 255, 255, 255),
        width=int(SIZE * 0.075),
        joint="curve",
    )
    return img


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    base = draw_icon()
    for size in (16, 32, 48, 128):
        out = base.resize((size, size), Image.LANCZOS)
        path = os.path.join(OUT_DIR, f"icon{size}.png")
        out.save(path, "PNG")
        print(f"wrote {path} ({size}x{size})")
    # The 512 px copy is for the store listing, not for the package.
    os.makedirs(ASSET_DIR, exist_ok=True)
    big = os.path.join(ASSET_DIR, "icon512.png")
    base.save(big, "PNG")
    print(f"wrote {big} (512x512)")


if __name__ == "__main__":
    main()
