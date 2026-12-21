"""Independent preprocessing reference for NotSoSafety Nano v0.10-preview.

This module does NOT import or copy the production JavaScript preprocessing.
It implements the documented contract independently:
- Resize preserving aspect ratio so the longest side is 256.
- Letterbox onto a 256x256 canvas with grey padding (128,128,128).
- High-quality resampling.
- RGB channel order, NCHW layout.
- Normalize: (pixel/255 - 0.5) / 0.5.

It returns a numpy float32 array of shape (1,3,256,256) and a small
properties dict. The hash of the flattened float32 bytes is recorded for
golden comparison.
"""

from __future__ import annotations

import hashlib
import io
from typing import Tuple

import numpy as np
from PIL import Image

INPUT_SIZE = 256
PADDING = (128, 128, 128)


def load_image(path_or_bytes) -> Image.Image:
    if isinstance(path_or_bytes, (bytes, bytearray)):
        img = Image.open(io.BytesIO(path_or_bytes))
    else:
        img = Image.open(path_or_bytes)
    # Respect EXIF orientation.
    try:
        from PIL import ImageOps

        img = ImageOps.exif_transpose(img)
    except Exception:
        pass
    if img.mode not in ("RGB", "RGBA", "L", "P"):
        img = img.convert("RGB")
    return img


def preprocess(img: Image.Image) -> Tuple[np.ndarray, dict]:
    if img.mode in ("RGBA", "P"):
        # Flatten transparency onto grey background for deterministic input.
        if img.mode == "P":
            img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, PADDING)
        if img.mode == "RGBA":
            bg.paste(img, mask=img.split()[-1])
            img = bg
        else:
            img = img.convert("RGB")
    elif img.mode == "L":
        img = img.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")

    width, height = img.size
    scale = INPUT_SIZE / max(width, height)
    nw = max(1, int(round(width * scale)))
    nh = max(1, int(round(height * scale)))
    resized = img.resize((nw, nh), Image.LANCZOS)

    canvas = Image.new("RGB", (INPUT_SIZE, INPUT_SIZE), PADDING)
    ox = (INPUT_SIZE - nw) // 2
    oy = (INPUT_SIZE - nh) // 2
    canvas.paste(resized, (ox, oy))

    arr = np.asarray(canvas, dtype=np.float32)  # HWC, 0..255
    # HWC -> CHW
    chw = np.transpose(arr, (2, 0, 1))  # 3,H,W
    norm = (chw / 255.0 - 0.5) / 0.5
    tensor = norm.reshape(1, 3, INPUT_SIZE, INPUT_SIZE).astype(np.float32)

    props = {
        "sourceWidth": width,
        "sourceHeight": height,
        "scale": scale,
        "resizedWidth": nw,
        "resizedHeight": nh,
        "offsetX": ox,
        "offsetY": oy,
        "padding": PADDING,
        "tensorShape": list(tensor.shape),
        "tensorDtype": str(tensor.dtype),
        "min": float(tensor.min()),
        "max": float(tensor.max()),
    }
    raw = tensor.tobytes()
    props["tensorSha256"] = hashlib.sha256(raw).hexdigest()
    return tensor, props
