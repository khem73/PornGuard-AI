"""One Python copy of the browser preprocessing in extension/offscreen.js.

The browser canvas is the reference path. This module copies its maths for a
fast Python path, and tools/eval/preprocess_check.py verifies it against the
real Edge canvas tensor. If that check fails, the Python path is not valid.

offscreen.js does this, in order:
  1. decode the image with createImageBitmap (width x height);
  2. side = max(width, height);
  3. targetWidth  = round(width  * 320 / side), at least 1;
     targetHeight = round(height * 320 / side), at least 1;
  4. fill a 320 x 320 canvas with black;
  5. drawImage(bitmap, 0, 0, targetWidth, targetHeight) with imageSmoothingQuality "low";
  6. getImageData (RGBA), then toTensorFromRGBA writes B, G, R channels divided by 255.

OpenCV reads BGR, so step 5 is cv2.resize(..., INTER_LINEAR) and step 6 is a
plain transpose to CHW / 255. No pad-then-resize: the picture is resized to its
target size first and then placed in the top-left corner of the black square.
That order is what keeps this path close to Edge.
"""

from __future__ import annotations

import math

import cv2
import numpy as np

INPUT = 320


def preprocess_array(image_bgr: np.ndarray) -> tuple[np.ndarray, int, int]:
    """Return (1, 3, 320, 320) float32 tensor, width, height for a BGR array."""
    if image_bgr is None or image_bgr.size == 0:
        raise ValueError("empty image")
    height, width = image_bgr.shape[:2]
    side = max(width, height) or 1
    target_w = max(1, int(math.floor(width * INPUT / side + 0.5)))
    target_h = max(1, int(math.floor(height * INPUT / side + 0.5)))
    canvas = np.zeros((INPUT, INPUT, 3), np.uint8)
    resized = cv2.resize(image_bgr, (target_w, target_h), interpolation=cv2.INTER_LINEAR)
    canvas[:target_h, :target_w] = resized
    tensor = np.ascontiguousarray(
        canvas.transpose(2, 0, 1)[None].astype(np.float32) / 255.0
    )
    return tensor, width, height


def browser_preprocess(path: str) -> tuple[np.ndarray, int, int]:
    """Load an image file and apply the browser preprocessing maths."""
    image = cv2.imread(path, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"cannot decode image: {path}")
    return preprocess_array(image)


def tensor_from_bytes(raw: bytes) -> np.ndarray:
    """Rebuild the (1, 3, 320, 320) Edge tensor from the probe bytes."""
    return np.frombuffer(raw, dtype=np.float32).reshape(1, 3, INPUT, INPUT)
