"""Try three crops of the logo as an icon, and show them together.

Run from the guardian folder:  python tools/icon_crops.py
It writes assets/icon-crops.png. Pick the crop that reads best at 32 px, then
copy its box into tools/make_logo_icons.py.
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "assets", "logo.png")
OUT = os.path.join(BASE, "assets", "icon-crops.png")

# Boxes are fractions of the picture, so the script works at any size.
CANDIDATES = [
    ("A full body", (0.20, 0.12, 0.95, 0.80)),
    ("B head and glass", (0.26, 0.14, 0.70, 0.55)),
    ("C face and glass", (0.28, 0.22, 0.62, 0.52)),
]


def main() -> None:
    logo = Image.open(SRC).convert("RGBA")
    width, height = logo.size
    cell = 260
    sheet = Image.new("RGB", (cell * len(CANDIDATES), cell + 60), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)

    for index, (label, frac) in enumerate(CANDIDATES):
        box = (
            int(frac[0] * width),
            int(frac[1] * height),
            int(frac[2] * width),
            int(frac[3] * height),
        )
        mark = logo.crop(box)
        side = max(mark.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(mark, ((side - mark.size[0]) // 2, (side - mark.size[1]) // 2))

        icon = square.resize((200, 200), Image.LANCZOS)
        plate = Image.new("RGB", (200, 200), (241, 245, 249))
        plate.paste(icon, (0, 0), icon)
        sheet.paste(plate, (index * cell + 30, 20))

        small = square.resize((32, 32), Image.LANCZOS)
        small_plate = Image.new("RGB", (32, 32), (241, 245, 249))
        small_plate.paste(small, (0, 0), small)
        sheet.paste(small_plate.resize((64, 64), Image.NEAREST), (index * cell + 30, 230))

        draw.text((index * cell + 30, 8), label, fill=(15, 23, 42))
        draw.text((index * cell + 30, 300), str(box), fill=(71, 85, 105))

    sheet.save(OUT)
    print(f"wrote {OUT} from {logo.size}")


if __name__ == "__main__":
    main()
