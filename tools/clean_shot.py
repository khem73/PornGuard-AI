"""Make a store screenshot from a preview capture.

Two jobs:
1. Remove the Freebuff panel badge from the top-left corner. The badge is an
   overlay of our own browser panel, not part of the page. The script copies
   the background from just to the right of the badge over it, so the page
   pixels stay untouched.
2. Crop to the store shape and resize to the exact store size, for example
   1280 x 800 for the Chrome Web Store. The crop is even on both sides, so
   nothing is stretched.

Usage: python tools/clean_shot.py <in.png> <out.png> [width height]
"""

import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
target = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else None

BADGE = (0, 0, 155, 74)   # top-left corner, in capture pixels

img = Image.open(src).convert("RGB")

# 1. Patch the badge with the background to its right.
width = BADGE[2] - BADGE[0]
patch = img.crop((BADGE[2], BADGE[1], BADGE[2] + width, BADGE[3]))
img.paste(patch, (BADGE[0], BADGE[1]))

# 2. Crop to the target shape, then resize to the exact size.
if target:
    want = target[0] / target[1]
    w, h = img.size
    if abs(w / h - want) > 0.001:
        if want > w / h:                      # too tall: cut top and bottom
            new_h = round(w / want)
            top = (h - new_h) // 2
            img = img.crop((0, top, w, top + new_h))
        else:                                 # too wide: cut both sides
            new_w = round(h * want)
            left = (w - new_w) // 2
            img = img.crop((left, 0, left + new_w, h))
    img = img.resize(target, Image.LANCZOS)

img.save(dst)
print(f"wrote {dst} {img.size[0]}x{img.size[1]}")
