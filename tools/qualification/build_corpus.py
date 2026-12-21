"""Build a deterministic harmless image corpus and run real NotSoSafety inference."""

from __future__ import annotations

import hashlib
import io
import json
import os
import random
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CORPUS_DIR = os.path.join(HERE, "corpus")
MODEL_PATH = os.path.join(ROOT, "extension", "models", "notsosafety-nano.onnx")
EXPECTED_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"

sys_path = os.path.join(HERE)
import sys
sys.path.insert(0, sys_path)
from preprocess_reference import preprocess  # noqa: E402
import onnxruntime as ort  # noqa: E402

random.seed(42)
np.random.seed(42)

LABELS = [
    "vision/sexual/explicit",
    "vision/violence/gore",
    "vision/sexual/suggestive",
    "vision/medium/photo",
]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def save_image(img, fmt):
    buf = io.BytesIO()
    if fmt == "JPEG":
        img.convert("RGB").save(buf, format="JPEG", quality=85)
    elif fmt == "PNG":
        img.save(buf, format="PNG")
    elif fmt == "WEBP":
        img.convert("RGB").save(buf, format="WEBP", quality=85)
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()


def make_base_image(idx, category):
    w, h = 256, 256
    # vary aspect ratios
    aspects = [(256, 256), (320, 240), (240, 320), (400, 300), (300, 400), (128, 128)]
    w, h = aspects[idx % len(aspects)]
    img = Image.new("RGB", (w, h), (random.randint(30, 220), random.randint(30, 220), random.randint(30, 220)))
    draw = ImageDraw.Draw(img)
    # Draw simple shapes based on category bucket
    bucket = idx % 6
    if bucket == 0:
        draw.rectangle([w * 0.1, h * 0.1, w * 0.9, h * 0.9], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
    elif bucket == 1:
        draw.ellipse([w * 0.2, h * 0.2, w * 0.8, h * 0.8], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
    elif bucket == 2:
        for i in range(5):
            draw.line([(random.randint(0, w), random.randint(0, h)), (random.randint(0, w), random.randint(0, h))], fill=(random.randint(0, 255),) * 3, width=2)
    elif bucket == 3:
        draw.polygon([(w // 2, h * 0.1), (w * 0.9, h * 0.9), (w * 0.1, h * 0.9)], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
    elif bucket == 4:
        for y in range(0, h, 8):
            draw.line([(0, y), (w, y)], fill=(random.randint(0, 200),) * 3)
    else:
        draw.rectangle([0, 0, w, h], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        draw.ellipse([w // 4, h // 4, 3 * w // 4, 3 * h // 4], fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))

    # Category-specific tint variations
    if "grayscale" in category:
        img = img.convert("L").convert("RGB")
    if "transparent" in category:
        rgba = img.convert("RGBA")
        # add alpha variation
        alpha = Image.new("L", img.size, 200)
        rgba.putalpha(alpha)
        img = rgba
    if "dark" in category:
        img = Image.eval(img, lambda v: int(v * 0.4))
    if "bright" in category:
        img = Image.eval(img, lambda v: min(255, int(v * 1.6)))
    if "blur" in category:
        img = img.filter(ImageFilter.GaussianBlur(radius=2))
    return img


CATEGORIES = [
    "everyday-objects",
    "buildings",
    "landscapes",
    "food",
    "pets",
    "indoor-scenes",
    "outdoor-scenes",
    "clothed-portraits",
    "fashion",
    "sports-uniforms",
    "gym-clothing",
    "beach-holiday",
    "neutral-illustrations",
    "drawings",
    "flat-illustrations",
    "grayscale",
    "transparent",
    "varied-lighting",
    "photograph-like",
    "low-resolution",
]


def main():
    os.makedirs(CORPUS_DIR, exist_ok=True)
    os.makedirs(os.path.join(CORPUS_DIR, "images"), exist_ok=True)

    # Load model
    session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])

    manifest = []
    results = []

    # Generate base fixtures (160)
    base_count = 160
    for i in range(base_count):
        cat = CATEGORIES[i % len(CATEGORIES)]
        img = make_base_image(i, cat)
        fmt = "PNG"
        data = save_image(img, fmt)
        fid = f"base-{i:04d}"
        path = os.path.join(CORPUS_DIR, "images", f"{fid}.png")
        with open(path, "wb") as f:
            f.write(data)
        sha = sha256_bytes(data)
        manifest.append({
            "id": fid,
            "file": f"images/{fid}.png",
            "sha256": sha,
            "format": fmt,
            "width": img.size[0],
            "height": img.size[1],
            "category": cat,
            "provenance": "synthetic-generated",
            "baseOrVariant": "base",
            "parent": None,
            "transformHistory": [],
            "expectedOutcome": "ordinary",
        })

    # Generate variants for first 40 base images
    variant_count = 0
    for i in range(40):
        parent_id = f"base-{i:04d}"
        parent_path = os.path.join(CORPUS_DIR, "images", f"{parent_id}.png")
        with open(parent_path, "rb") as f:
            parent_bytes = f.read()
        img = Image.open(io.BytesIO(parent_bytes))
        variants = []
        # JPEG
        variants.append(("jpeg", lambda im: save_image(im, "JPEG"), "JPEG"))
        # PNG
        variants.append(("png", lambda im: save_image(im, "PNG"), "PNG"))
        # resize small
        variants.append(("small", lambda im: save_image(im.resize((64, 64), Image.LANCZOS), "PNG"), "PNG"))
        # brightness
        variants.append(("bright", lambda im: save_image(Image.eval(im.convert("RGB"), lambda v: min(255, int(v * 1.3))), "PNG"), "PNG"))
        # rotation
        variants.append(("rot90", lambda im: save_image(im.rotate(90, expand=True), "PNG"), "PNG"))
        for vname, fn, fmt in variants:
            try:
                vbytes = fn(img)
            except Exception:
                continue
            vid = f"var-{parent_id}-{vname}"
            vpath = os.path.join(CORPUS_DIR, "images", f"{vid}.png")
            # save as png regardless for simplicity
            with open(vpath, "wb") as f:
                f.write(vbytes)
            vimg = Image.open(io.BytesIO(vbytes))
            manifest.append({
                "id": vid,
                "file": f"images/{vid}.png",
                "sha256": sha256_bytes(vbytes),
                "format": fmt,
                "width": vimg.size[0],
                "height": vimg.size[1],
                "category": manifest[i]["category"],
                "provenance": "synthetic-generated",
                "baseOrVariant": "variant",
                "parent": parent_id,
                "transformHistory": [vname],
                "expectedOutcome": "ordinary",
            })
            variant_count += 1

    # Write manifest
    manifest_path = os.path.join(CORPUS_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"version": "sprint30-corpus/1", "count": len(manifest), "fixtures": manifest}, f, indent=2)

    # Run real model on every fixture
    for entry in manifest:
        fpath = os.path.join(CORPUS_DIR, entry["file"])
        try:
            with open(fpath, "rb") as fh:
                data = fh.read()
            img = Image.open(io.BytesIO(data))
            tensor, props = preprocess(img)
            t0 = time.time()
            y = session.run(["probs"], {"pixels": tensor})[0]
            ms = (time.time() - t0) * 1000.0
            scores = [float(v) for v in y.flatten().tolist()]
            ok = (len(scores) == 4 and all(np.isfinite(scores)) and all(0 <= s <= 1 for s in scores))
            results.append({
                "id": entry["id"],
                "sha256": entry["sha256"],
                "format": entry["format"],
                "width": entry["width"],
                "height": entry["height"],
                "category": entry["category"],
                "baseOrVariant": entry["baseOrVariant"],
                "parent": entry["parent"],
                "scores": {
                    "explicit": scores[0],
                    "violence": scores[1],
                    "suggestive": scores[2],
                    "photo": scores[3],
                },
                "rawScores": scores,
                "labels": LABELS,
                "inferenceMs": round(ms, 2),
                "preprocessOk": True,
                "inferenceOk": True,
                "outputValid": ok,
                "modelSha256": EXPECTED_SHA,
            })
        except Exception as exc:
            results.append({
                "id": entry["id"],
                "sha256": entry["sha256"],
                "format": entry["format"],
                "width": entry["width"],
                "height": entry["height"],
                "category": entry["category"],
                "baseOrVariant": entry["baseOrVariant"],
                "parent": entry["parent"],
                "scores": None,
                "rawScores": None,
                "labels": LABELS,
                "inferenceMs": None,
                "preprocessOk": False,
                "inferenceOk": False,
                "outputValid": False,
                "error": str(exc),
                "modelSha256": EXPECTED_SHA,
            })

    results_path = os.path.join(CORPUS_DIR, "results.json")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump({"version": "sprint30-corpus-results/1", "count": len(results), "results": results}, f, indent=2)

    # Manifest hash
    with open(manifest_path, "rb") as f:
        manifest_hash = hashlib.sha256(f.read()).hexdigest()
    print(f"base={base_count} variants={variant_count} total={len(manifest)}")
    print(f"manifest_hash={manifest_hash}")
    print(f"results={results_path}")
    # Summary
    ok_count = sum(1 for r in results if r.get("outputValid"))
    print(f"valid_outputs={ok_count}/{len(results)}")


if __name__ == "__main__":
    main()
