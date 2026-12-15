"""Make the Microsoft Edge store pictures from the logo.

Run from the guardian folder:  python tools/make_store_assets.py

It writes:
  store/edge-logo-300.png     the store logo, 300 x 300 (Edge requirement)
  store/promo-440x280.png     the small promo tile (optional, ranks better)

Both use the same cat mark as the extension icons.
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = os.path.join(BASE, "assets", "icon512.png")
STORE = os.path.join(BASE, "store")

BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REGULAR = r"C:\Windows\Fonts\segoeui.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def rounded(size: tuple[int, int], radius: int, color) -> Image.Image:
    """A rounded square with smooth corners."""
    scale = 4
    big = Image.new("RGBA", (size[0] * scale, size[1] * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big)
    draw.rounded_rectangle(
        (0, 0, size[0] * scale - 1, size[1] * scale - 1),
        radius=radius * scale,
        fill=color,
    )
    return big.resize(size, Image.LANCZOS)


def store_logo() -> None:
    """300 x 300, on white, so it reads on a light and on a dark store page."""
    side = 300
    canvas = rounded((side, side), 64, (255, 255, 255, 255))

    ring = ImageDraw.Draw(canvas)
    ring.rounded_rectangle(
        (2, 2, side - 3, side - 3), radius=62, outline=(139, 92, 246, 255), width=6
    )

    mark = Image.open(MARK).convert("RGBA")
    target = 248
    mark = mark.resize((target, target), Image.LANCZOS)
    canvas.paste(mark, ((side - target) // 2, (side - target) // 2), mark)

    out = os.path.join(STORE, "edge-logo-300.png")
    canvas.save(out)
    print(f"wrote {out} (300x300)")


def promo_tile() -> None:
    """440 x 280: the brand colour, the mark, the name and one line."""
    width, height = 440, 280
    canvas = rounded((width, height), 22, (26, 16, 64, 255))

    # A soft purple glow in the top-left corner, like the block page.
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for i in range(60, 0, -1):
        alpha = int(110 * (i / 60) ** 2)
        gdraw.ellipse(
            (40 - i * 3, -40 - i * 3, 40 + i * 5, -40 + i * 5),
            fill=(124, 58, 237, alpha),
        )
    canvas = Image.alpha_composite(canvas, glow)

    mark = Image.open(MARK).convert("RGBA")
    size = 150
    mark = mark.resize((size, size), Image.LANCZOS)
    canvas.paste(mark, (30, (height - size) // 2), mark)

    draw = ImageDraw.Draw(canvas)
    title = font(BOLD, 36)
    line = font(REGULAR, 19)
    draw.text((200, 92), "PornGuard", font=title, fill=(248, 250, 252, 255))
    draw.text((200 + draw.textlength("PornGuard", font=title), 92), " AI",
              font=title, fill=(139, 92, 246, 255))
    draw.text((200, 140), "Porn and soft porn", font=line, fill=(203, 213, 225, 255))
    draw.text((200, 166), "blocked on your device.", font=line, fill=(203, 213, 225, 255))

    out = os.path.join(STORE, "promo-440x280.png")
    canvas.save(out)
    print(f"wrote {out} (440x280)")


def main() -> None:
    if not os.path.exists(MARK):
        raise SystemExit(f"missing mark: {MARK}")
    os.makedirs(STORE, exist_ok=True)
    store_logo()
    promo_tile()


if __name__ == "__main__":
    main()
