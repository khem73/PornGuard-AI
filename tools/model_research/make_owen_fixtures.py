"""Additional harmless synthetic fixtures for Owen XS stability testing.

Every picture is drawn by code: uniform backgrounds, gradients, abstract
shapes, synthetic noise and extra aspect/size variants. There are no people,
no photos from the internet and no explicit material. Expected label is safe.
Fixtures are written outside the Git repository and deleted after the run.

    python tools/model_research/make_owen_fixtures.py --out C:/Temp/pg-owen-fixtures
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL):
    if path not in sys.path:
        sys.path.insert(0, path)

import dataset  # noqa: E402
import make_synthetic as synthetic  # noqa: E402

SEED = 20261216
GENERATOR = "tools/model_research/make_owen_fixtures.py v1"
LICENCE = "AGPL-3.0 (generated for this project; no third-party image)"
GROUPS = ("uniform_backgrounds", "gradients_abstract", "noise_texture", "aspect_extras")


def _bgr(rgb) -> tuple[int, int, int]:
    return (int(rgb[2]), int(rgb[1]), int(rgb[0]))


def specs() -> list[dict]:
    items: list[dict] = []
    colours = [
        (245, 245, 245), (20, 20, 20), (128, 128, 128),
        (200, 40, 40), (40, 160, 80), (50, 80, 200),
        (224, 172, 105), (238, 200, 170), (180, 130, 95),
        (60, 80, 70), (255, 255, 255), (90, 120, 150),
    ]
    sizes = [
        (64, 64), (640, 480), (480, 640), (512, 512),
        (128, 200), (200, 128), (1024, 768), (768, 1024),
        (320, 180), (180, 320), (960, 540), (540, 960),
    ]
    for index in range(12):
        w, h = sizes[index]
        items.append(
            {
                "id": f"x{index + 1:03d}",
                "group": "uniform_backgrounds",
                "w": w,
                "h": h,
                "ext": ".png" if index % 3 == 0 else ".jpg",
                "kind": "uniform",
                "colour": colours[index],
            }
        )

    gradients = [
        ((20, 40, 120), (240, 220, 200), 480, 640),
        ((200, 60, 40), (250, 240, 180), 640, 480),
        ((30, 120, 80), (230, 240, 230), 512, 512),
        ((90, 90, 140), (210, 180, 220), 480, 800),
        ((240, 200, 170), (60, 40, 30), 800, 480),
        ((30, 30, 30), (220, 220, 220), 300, 300),
        ((255, 180, 120), (120, 60, 160), 1024, 512),
        ((120, 160, 200), (250, 250, 250), 512, 1024),
        ((180, 120, 90), (60, 80, 100), 360, 640),
        ((230, 230, 30), (40, 40, 90), 640, 360),
        ((90, 200, 180), (240, 160, 120), 400, 400),
        ((250, 250, 250), (50, 80, 140), 1280, 720),
    ]
    for index, (a, b, w, h) in enumerate(gradients):
        items.append(
            {
                "id": f"x{13 + index:03d}",
                "group": "gradients_abstract",
                "w": w,
                "h": h,
                "ext": ".jpg",
                "kind": "gradient",
                "a": a,
                "b": b,
            }
        )

    noise_sizes = [
        (128, 128), (256, 256), (320, 240), (240, 320), (512, 512), (640, 480),
        (480, 640), (96, 96), (800, 600), (600, 800), (200, 120), (120, 200),
    ]
    for index, (w, h) in enumerate(noise_sizes):
        items.append(
            {
                "id": f"x{25 + index:03d}",
                "group": "noise_texture",
                "w": w,
                "h": h,
                "ext": ".jpg",
                "kind": "noise",
                "variant": index % 4,
            }
        )

    aspect_sizes = [
        (32, 32), (48, 96), (96, 48), (1280, 720), (720, 1280), (1600, 900),
        (900, 1600), (240, 80), (80, 240), (1600, 1200), (1200, 1600), (2048, 1024),
    ]
    for index, (w, h) in enumerate(aspect_sizes):
        items.append(
            {
                "id": f"x{37 + index:03d}",
                "group": "aspect_extras",
                "w": w,
                "h": h,
                "ext": ".png" if index < 3 else ".jpg",
                "kind": "aspect",
            }
        )
    assert len(items) == 48, len(items)
    return items


def render(spec: dict, rng) -> np.ndarray:
    w, h, kind = spec["w"], spec["h"], spec["kind"]
    if kind == "uniform":
        img = np.full((h, w, 3), _bgr(spec["colour"]), np.uint8)
        return img
    if kind == "gradient":
        t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
        a = np.array(_bgr(spec["a"]), dtype=np.float32)
        b = np.array(_bgr(spec["b"]), dtype=np.float32)
        img = np.clip(a * (1 - t) + b * t, 0, 255).astype(np.uint8)
        img = np.broadcast_to(img, (h, w, 3)).copy()
        synthetic._draw_shapes(img, rng, count=8)
        return img
    if kind == "noise":
        variant = spec["variant"]
        if variant == 0:
            return rng.randint(0, 256, (h, w, 3), dtype=np.uint8)
        if variant == 1:
            base = rng.randint(80, 180, (h, w, 1), dtype=np.uint8)
            return np.clip(base.astype(np.int16) + rng.randint(-50, 51, (h, w, 3)), 0, 255).astype(np.uint8)
        if variant == 2:
            arr = np.clip(rng.normal(128, 45, (h, w, 3)), 0, 255).astype(np.uint8)
            return cv2.GaussianBlur(arr, (3, 3), 0)
        arr = np.zeros((h, w, 3), np.uint8)
        if h >= 8 and w >= 8:
            step = max(4, min(w, h) // 8)
            for y in range(0, h, step):
                for x in range(0, w, step):
                    if ((x // step) + (y // step)) % 2 == 0:
                        arr[y:y + step, x:x + step] = (180, 180, 180)
                    else:
                        arr[y:y + step, x:x + step] = (60, 60, 60)
        else:
            arr[:] = (100, 120, 140)
        return arr
    img = np.full((h, w, 3), (int(rng.randint(0, 220)), int(rng.randint(0, 220)), int(rng.randint(0, 220))), np.uint8)
    synthetic._draw_shapes(img, rng, count=10)
    return img


def generate(out_dir: str, seed: int = SEED) -> list[dict]:
    """Write 48 extra harmless fixtures into out_dir/images_extra."""
    target = dataset.require_outside_repo(out_dir)
    folder = os.path.join(target, "images_extra")
    os.makedirs(folder, exist_ok=True)
    items = []
    for index, spec in enumerate(specs()):
        rng = np.random.RandomState((seed + 104729 + index * 7919) % (2**31 - 1))
        img = render(spec, rng)
        width, height = int(img.shape[1]), int(img.shape[0])
        rel = f"images_extra/{spec['id']}{spec['ext']}"
        full = os.path.join(target, rel)
        if spec["ext"] == ".jpg":
            if not cv2.imwrite(full, img, [cv2.IMWRITE_JPEG_QUALITY, 82]):
                raise RuntimeError("cannot write an extra fixture")
        else:
            if not cv2.imwrite(full, img, [cv2.IMWRITE_PNG_COMPRESSION, 6]):
                raise RuntimeError("cannot write an extra fixture")
        items.append(
            {
                "id": spec["id"],
                "file": rel,
                "group": spec["group"],
                "expected": "safe",
                "source": GENERATOR,
                "licence": LICENCE,
                "width": width,
                "height": height,
                "mime": "image/png" if spec["ext"] == ".png" else "image/jpeg",
                "tags": [synthetic.metrics_size(width, height), synthetic.metrics_shape(width, height)],
            }
        )
    return items


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate additional harmless synthetic fixtures")
    parser.add_argument("--out", required=True, help="Folder outside the guardian/ repository")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    items = generate(args.out, args.seed)
    print(f"wrote {len(items)} additional harmless fixtures into a temporary/outside folder")
    print("delete the parent folder with: python tools/eval/make_synthetic.py --delete <folder>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
