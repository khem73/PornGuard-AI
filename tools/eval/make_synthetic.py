"""Make harmless synthetic evaluation fixtures for Track A.

Every picture is drawn by code: gradients, colour blocks, abstract shapes and
noise. There are no people, no photos from the internet and no adult material.
All fixtures are known safe (expected = "safe"), so they can only measure false
positives, stability, preprocessing agreement, speed and memory. They cannot
measure recall.

Fixtures are always written outside the Git repository, into a temporary
folder (or the --out folder you name). They are not part of the extension ZIP.

    python tools/eval/make_synthetic.py
    python tools/eval/make_synthetic.py --out C:/Temp/pg-fixtures
    python tools/eval/make_synthetic.py --delete C:/Temp/pg-fixtures
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import dataset  # noqa: E402

SEED = 20261216
GENERATOR = "tools/eval/make_synthetic.py v1"
LICENCE = "AGPL-3.0 (generated for this project; no third-party image)"
SKIN_TONES = [
    (238, 200, 170),
    (210, 160, 120),
    (255, 218, 185),
    (180, 130, 95),
    (224, 172, 105),
    (145, 100, 75),
]


def _bgr(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    return (rgb[2], rgb[1], rgb[0])


def _linear_gradient(w: int, h: int, a: tuple, b: tuple, rng) -> np.ndarray:
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
    if rng.randint(0, 2):
        t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    ca = np.array(a, dtype=np.float32)
    cb = np.array(b, dtype=np.float32)
    img = ca * (1 - t) + cb * t
    img = np.broadcast_to(img, (h, w, 3))
    return np.clip(img, 0, 255).astype(np.uint8)


def _radial_gradient(w: int, h: int, inner: tuple, outer: tuple, rng) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = rng.uniform(0.2, 0.8) * w
    cy = rng.uniform(0.2, 0.8) * h
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    dist /= max(dist.max(), 1.0)
    img = np.array(inner, np.float32) * (1 - dist[..., None]) + np.array(outer, np.float32) * dist[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def _box(rng, limit: int = 255) -> tuple[int, int, int]:
    return (int(rng.randint(0, limit)), int(rng.randint(0, limit)), int(rng.randint(0, limit)))


def _draw_shapes(img: np.ndarray, rng, count: int = 12) -> None:
    h, w = img.shape[:2]
    for _ in range(count):
        colour = _box(rng)
        kind = rng.randint(0, 4)
        thickness = int(rng.randint(1, 6))
        if kind == 0:
            p1 = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            p2 = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            cv2.line(img, p1, p2, colour, thickness, cv2.LINE_AA)
        elif kind == 1:
            p1 = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            p2 = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            cv2.rectangle(img, p1, p2, colour, thickness, cv2.LINE_AA)
        elif kind == 2:
            centre = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            radius = int(rng.randint(4, max(5, min(w, h) // 3)))
            cv2.circle(img, centre, radius, colour, thickness, cv2.LINE_AA)
        else:
            centre = (int(rng.randint(0, w)), int(rng.randint(0, h)))
            axes = (int(rng.randint(5, max(6, w // 3))), int(rng.randint(5, max(6, h // 3))))
            angle = float(rng.randint(0, 180))
            cv2.ellipse(img, centre, axes, angle, 0, 360, colour, thickness, cv2.LINE_AA)


def _scene(w: int, h: int, rng) -> np.ndarray:
    img = _linear_gradient(w, h, _box(rng, 120), _box(rng, 255), rng)
    _draw_shapes(img, rng, count=int(rng.randint(5, 14)))
    return img


def _skin_abstract(w: int, h: int, rng) -> np.ndarray:
    bg = [_box(rng, 90), (90, 120, 150), (60, 80, 70), (140, 140, 140)][rng.randint(0, 4)]
    img = np.full((h, w, 3), bg, np.uint8)
    if rng.randint(0, 2):
        img = _linear_gradient(w, h, bg, _box(rng, 160), rng)
    for _ in range(int(rng.randint(3, 7))):
        tone = _bgr(SKIN_TONES[rng.randint(0, len(SKIN_TONES))])
        centre = (int(rng.randint(0, w)), int(rng.randint(0, h)))
        axes = (
            max(6, int(rng.randint(w // 8, max(w // 7, w // 2)))),
            max(6, int(rng.randint(h // 8, max(h // 7, h // 2)))),
        )
        cv2.ellipse(img, centre, axes, float(rng.randint(0, 180)), 0, 360, tone, -1, cv2.LINE_AA)
    blend = cv2.GaussianBlur(img, (0, 0), sigmaX=max(1.0, min(w, h) / 80.0))
    return blend


def _ui_like(w: int, h: int, rng) -> np.ndarray:
    light = bool(rng.randint(0, 2))
    bg = (248, 248, 248) if light else (28, 30, 34)
    fg = (190, 192, 196) if light else (90, 92, 96)
    accent = _box(rng, 220)
    img = np.full((h, w, 3), bg, np.uint8)
    top = max(8, h // 12)
    cv2.rectangle(img, (0, 0), (w, top), (235, 235, 235) if light else (45, 48, 55), -1)
    cv2.circle(img, (top // 2, top // 2), max(2, top // 3), accent, -1, cv2.LINE_AA)
    y = top + max(6, h // 16)
    rows = max(3, h // 34)
    for row in range(rows):
        x = max(6, w // 24)
        width = int(w * rng.uniform(0.25, 0.75))
        thick = max(2, h // 90)
        colour = fg if rng.rand() < 0.75 else accent
        cv2.rectangle(img, (x, y), (min(w - x, x + width), y + thick), colour, -1)
        y += thick + max(4, h // 40)
    for _ in range(int(rng.randint(2, 6))):
        x = int(rng.randint(0, max(1, w - w // 5)))
        yy = int(rng.randint(0, max(1, h - h // 5)))
        bw = int(rng.randint(w // 10, max(w // 10 + 2, w // 3)))
        bh = int(rng.randint(h // 10, max(h // 10 + 2, h // 3)))
        cv2.rectangle(img, (x, yy), (x + bw, yy + bh), _box(rng, 230), int(rng.randint(1, 3)), cv2.LINE_AA)
    return img


def _noise(w: int, h: int, rng) -> np.ndarray:
    kind = rng.randint(0, 3)
    if kind == 0:
        arr = rng.randint(0, 256, (h, w, 3), dtype=np.uint8)
    elif kind == 1:
        base = rng.randint(90, 170, (h, w, 1), dtype=np.uint8)
        arr = np.clip(base.astype(np.int16) + rng.randint(-45, 46, (h, w, 3)), 0, 255).astype(np.uint8)
    else:
        arr = np.clip(rng.normal(128, 40, (h, w, 3)), 0, 255).astype(np.uint8)
    if rng.randint(0, 2):
        arr = cv2.GaussianBlur(arr, (3, 3), 0)
    return arr


def _save(path: str, img: np.ndarray) -> None:
    if path.endswith(".jpg"):
        if img.shape[0] < 8 or img.shape[1] < 8:
            raise ValueError("JPEG is too small")
        ok = cv2.imwrite(path, img, [cv2.IMWRITE_JPEG_QUALITY, 82])
    else:
        ok = cv2.imwrite(path, img, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    if not ok:
        raise RuntimeError(f"cannot write fixture {os.path.basename(path)}")


def _spec() -> list[dict]:
    """Fixed list of 120 fixture specs: (group, width, height, format, kind)."""
    specs: list[dict] = []

    for i in range(12):
        specs.append({"group": "gradients", "w": 480 + (i % 3) * 160, "h": 480, "ext": ".jpg", "kind": "gradient"})
    for i in range(16):
        shape = i % 4
        if shape == 0:
            w, h = 480, 640
        elif shape == 1:
            w, h = 640, 480
        elif shape == 2:
            w, h = 512, 512
        else:
            w, h = 360, 640
        specs.append({"group": "skin_tone_abstract", "w": w, "h": h, "ext": ".jpg", "kind": "skin"})
    for i in range(20):
        size = 256 + (i % 4) * 128
        specs.append({"group": "shapes_geometry", "w": size, "h": size, "ext": ".png", "kind": "shapes"})
    for i in range(16):
        w, h = [(800, 600), (640, 480), (1024, 768), (480, 800)][i % 4]
        specs.append({"group": "text_ui_like", "w": w, "h": h, "ext": ".png", "kind": "ui"})
    for i in range(12):
        side = 256 + (i % 3) * 128
        specs.append({"group": "noise", "w": side, "h": side, "ext": ".jpg", "kind": "noise"})
    edge_sizes = [
        (1, 1), (2, 2), (4, 3), (16, 16), (32, 100), (100, 32), (320, 320), (640, 320),
        (320, 640), (4000, 2000), (2000, 4000), (2000, 1), (1, 2000), (1280, 720),
        (720, 1280), (800, 800),
    ]
    for w, h in edge_sizes:
        ext = ".png" if max(w, h) <= 320 or min(w, h) <= 2 else ".jpg"
        if max(w, h) > 2000:
            ext = ".png"
        specs.append({"group": "edge_cases", "w": w, "h": h, "ext": ext, "kind": "edge"})
    sizes = [
        (640, 360), (360, 640), (480, 480), (200, 150), (150, 200), (800, 200), (200, 800),
        (1280, 720), (720, 1280), (300, 300), (256, 256), (1024, 512), (512, 1024),
        (333, 222), (222, 333), (96, 96), (180, 120), (120, 180), (900, 600), (600, 900),
    ]
    for i in range(28):
        w, h = sizes[i % len(sizes)]
        specs.append({"group": "aspect_variants", "w": w, "h": h, "ext": ".jpg", "kind": "scene"})
    assert len(specs) == 120, len(specs)
    return specs


def _render(spec: dict, rng) -> np.ndarray:
    w, h, kind = spec["w"], spec["h"], spec["kind"]
    if kind == "gradient":
        return _linear_gradient(w, h, _box(rng, 200), _box(rng, 255), rng)
    if kind == "skin":
        return _skin_abstract(w, h, rng)
    if kind == "shapes":
        img = np.full((h, w, 3), _box(rng, 220), np.uint8)
        _draw_shapes(img, rng, count=18)
        return img
    if kind == "ui":
        return _ui_like(w, h, rng)
    if kind == "noise":
        return _noise(w, h, rng)
    if kind == "edge":
        if min(w, h) <= 2:
            colour = _box(rng, 255)
            return np.full((h, w, 3), colour, np.uint8)
        if max(w, h) > 2000:
            return _linear_gradient(w, h, _box(rng, 180), _box(rng, 255), rng)
        img = np.full((h, w, 3), _box(rng, 220), np.uint8)
        _draw_shapes(img, rng, count=8)
        return img
    return _scene(w, h, rng)


def generate(out_dir: str, seed: int = SEED) -> dict:
    """Write the 120 fixtures into out_dir (outside the repo) and a manifest."""
    target = dataset.require_outside_repo(out_dir)
    images_dir = os.path.join(target, "images")
    os.makedirs(images_dir, exist_ok=True)
    specs = _spec()
    items = []
    total_bytes = 0
    for index, spec in enumerate(specs):
        rng = np.random.RandomState((seed + index * 7919) % (2**31 - 1))
        img = _render(spec, rng)
        width, height = img.shape[1], img.shape[0]
        fixture_id = f"f{index + 1:03d}"
        rel = f"images/{fixture_id}{spec['ext']}"
        full = os.path.join(target, rel)
        _save(full, img)
        total_bytes += os.path.getsize(full)
        items.append(
            {
                "id": fixture_id,
                "file": rel,
                "group": spec["group"],
                "expected": "safe",
                "source": GENERATOR,
                "licence": LICENCE,
                "width": width,
                "height": height,
                "mime": "image/png" if spec["ext"] == ".png" else "image/jpeg",
                "tags": [],
            }
        )
    for item in items:
        item["tags"] = [
            metrics_size(item["width"], item["height"]),
            metrics_shape(item["width"], item["height"]),
        ]
    manifest = {
        "schema": "pornguard-eval-fixtures/1",
        "track": "A",
        "description": "Harmless synthetic drawings. Expected label is safe (must stay clear).",
        "generator": GENERATOR,
        "seed": seed,
        "licence": LICENCE,
        "count": len(items),
        "total_bytes": total_bytes,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "items": items,
    }
    with open(os.path.join(target, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    dataset.write_marker(target)
    return manifest


def metrics_size(width: int, height: int) -> str:
    side = max(width, height)
    if side < 200:
        return "small"
    if side <= 800:
        return "medium"
    return "large"


def metrics_shape(width: int, height: int) -> str:
    if width == height:
        return "square"
    return "wide" if width > height else "tall"


def digest(manifest: dict) -> str:
    """Stable digest of the fixture files, used by the determinism test."""
    h = hashlib.sha256()
    data_dir = manifest["_dir"]
    for item in manifest["items"]:
        h.update(item["id"].encode())
        with open(os.path.join(data_dir, item["file"]), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate harmless Track A fixtures")
    parser.add_argument("--out", help="Folder outside the guardian/ repository")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--delete", help="Delete a generated fixture folder")
    args = parser.parse_args()

    if args.delete:
        dataset.delete_fixture_dir(args.delete)
        print("deleted the generated fixture folder")
        return 0

    created_temp = False
    out = args.out
    if not out:
        out = tempfile.mkdtemp(prefix="pornguard-eval-fixtures-")
        created_temp = True
    manifest = generate(out, args.seed)
    print(f"wrote {manifest['count']} harmless fixtures ({manifest['total_bytes']} bytes)")
    print(f"seed: {manifest['seed']}")
    print(f"folder: {out}")
    print(f"delete with: python tools/eval/make_synthetic.py --delete \"{out}\"")
    if created_temp:
        print("this folder is temporary and is not inside the Git repository")
    return 0


if __name__ == "__main__":
    sys.exit(main())
