"""Parity test: the browser engine must agree with the Python detector.

Three checks, on the demo images and a few derived shapes:

1. engine.js postprocess and scoring on the same model output must match
   detector.py. Tolerance 0.001. Any bigger difference is a bug in our code.
2. The verdict must be the same at low, medium and high sensitivity.
3. A browser-like preprocess (black pad right and bottom, picture resized to
   320 on its long side) must stay within 0.05 of the OpenCV path. That is the
   filter difference between OpenCV and the canvas. It is not a bug.

Run from the guardian folder:

    python tools/parity_test.py
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import onnxruntime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from nudenet.nudenet import _postprocess, _read_image  # noqa: E402

import detector as guardian_detector  # noqa: E402

MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
DEMO = os.path.join(BASE, "demo")
HARNESS = os.path.join(BASE, "tools", "parity_run.mjs")
INPUT = 320
SENSITIVITIES = ("low", "medium", "high")

TOL_MATH = 0.001  # same tensor in, same numbers out
TOL_FILTER = 0.05  # browser resize against OpenCV resize
TOL_BOX = 1  # whole pixels


def find_bun() -> str | None:
    for candidate in (os.environ.get("FREEBUFF_BUN"), shutil.which("bun")):
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def test_images(tmp: str) -> list[str]:
    """The demo images plus shapes that test the pad-to-square maths."""
    items: list[str] = []
    for name in ("safe.jpg", "suggestive.jpg"):
        src = os.path.join(DEMO, name)
        if not os.path.exists(src):
            continue
        items.append(src)
        img = cv2.imread(src)
        if img is None:
            continue
        height, width = img.shape[:2]
        variants = {
            "wide": img[:, : max(2, int(width * 0.6))],
            "tall": img[: max(2, int(height * 0.6)), :],
            "small": cv2.resize(img, (64, max(2, int(64 * height / width)))),
            "big": cv2.resize(
                img,
                (1600, max(2, int(1600 * height / width))),
                interpolation=cv2.INTER_CUBIC,
            ),
        }
        for key, arr in variants.items():
            path = os.path.join(tmp, f"{name.replace('.jpg', '')}-{key}.jpg")
            cv2.imwrite(path, arr, [cv2.IMWRITE_JPEG_QUALITY, 92])
            items.append(path)
    return items


def browser_preprocess(path: str) -> tuple[np.ndarray, int, int]:
    """What offscreen.js does: black 320 square, picture top-left, /255.

    The canvas gives RGBA. toTensorFromRGBA writes B, G, R, because nudenet.py
    feeds the model BGR (RGB, then swapRB=True). So the emulation keeps the
    BGR order that cv2.imread returns.
    """
    img = cv2.imread(path)
    height, width = img.shape[:2]
    side = max(width, height)
    target_w = max(1, int(math.floor(width * INPUT / side + 0.5)))
    target_h = max(1, int(math.floor(height * INPUT / side + 0.5)))
    canvas = np.zeros((INPUT, INPUT, 3), np.uint8)
    canvas[:target_h, :target_w] = cv2.resize(
        img, (target_w, target_h), interpolation=cv2.INTER_LINEAR
    )
    tensor = np.ascontiguousarray(
        canvas.transpose(2, 0, 1)[None].astype(np.float32) / 255.0
    )
    return tensor, width, height


def run_js(bun: str, output: np.ndarray, width: int, height: int) -> dict:
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as fh:
        fh.write(np.ascontiguousarray(output, dtype=np.float32).tobytes())
        bin_path = fh.name
    try:
        channels, rows = output.shape[1], output.shape[2]
        proc = subprocess.run(
            [
                bun,
                HARNESS,
                bin_path,
                str(channels),
                str(rows),
                str(width),
                str(height),
                str(INPUT),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
    finally:
        os.unlink(bin_path)
    if proc.returncode != 0:
        raise RuntimeError(f"bun failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return json.loads(proc.stdout)


def compare_labels(name: str, python_labels: list[dict], js_labels: list[dict]) -> list[str]:
    problems = []
    py = sorted(python_labels, key=lambda d: (-d["score"], d["class"]))
    js = sorted(js_labels, key=lambda d: (-d["score"], d["class"]))
    if len(py) != len(js):
        return [f"{name}: Python found {len(py)} boxes, engine.js found {len(js)}"]
    for a, b in zip(py, js):
        if a["class"] != b["class"]:
            problems.append(f"{name}: class {a['class']} != {b['class']}")
            continue
        if abs(a["score"] - b["score"]) > TOL_MATH:
            problems.append(f"{name}: {a['class']} score {a['score']} != {b['score']}")
        for i, (x, y) in enumerate(zip(a["box"], b["box"])):
            if abs(x - y) > TOL_BOX:
                problems.append(f"{name}: {a['class']} box[{i}] {x} != {y}")
    return problems


def compare_verdicts(
    name: str,
    python_verdict: dict,
    js_verdict: dict,
    tol: float,
    warnings: list[str],
    allow_flip: bool = False,
) -> list[str]:
    """Compare one verdict. A flip that is inside `tol` of a threshold is noise."""
    problems = []
    if python_verdict["verdict"] != js_verdict["verdict"]:
        text = (
            f"{name} [{python_verdict['sensitivity']}]: verdict "
            f"{python_verdict['verdict']} != {js_verdict['verdict']} "
            f"(scores {python_verdict['score']} / {js_verdict['score']})"
        )
        if allow_flip:
            warnings.append(text + " - the score sits on the threshold")
        else:
            problems.append(text)
    if abs(python_verdict["score"] - js_verdict["score"]) > tol:
        problems.append(
            f"{name} [{python_verdict['sensitivity']}]: score "
            f"{python_verdict['score']} != {js_verdict['score']}"
        )
    return problems


def main() -> int:
    if not os.path.exists(MODEL):
        print(f"FAIL model not found: {MODEL}. Run: python build.py deps")
        return 1
    bun = find_bun()
    if not bun:
        print("FAIL Bun not found. Set FREEBUFF_BUN, or install Bun.")
        return 1

    session = onnxruntime.InferenceSession(MODEL)
    input_name = session.get_inputs()[0].name
    score = guardian_detector.detector._score

    problems: list[str] = []
    warnings: list[str] = []
    print(f"model: {os.path.relpath(MODEL, BASE)}")
    print(f"bun:   {bun}\n")

    header = f"{'image':<26} {'Py':<10} {'JS':<10} {'browser':<10} {'max d':>7} {'math':>6}"
    print(header)
    print("-" * len(header))

    tmp = tempfile.mkdtemp(prefix="guardian-parity-")
    try:
        images = test_images(tmp)
        for path in images:
            label = os.path.basename(path)[:25]

            # 1. Reference path, exactly as nudenet.py runs it.
            blob, x_ratio, y_ratio, x_pad, y_pad, width, height = _read_image(path, INPUT)
            output = session.run(None, {input_name: blob})[0]
            ref_labels = _postprocess(
                [output], x_pad, y_pad, x_ratio, y_ratio, width, height, INPUT, INPUT
            )
            ref_verdict = score(ref_labels, "medium")

            # 2. The real browser code, on the same output.
            js = run_js(bun, output, width, height)
            problems += compare_labels(label, ref_labels, js["labels"])
            for sensitivity in SENSITIVITIES:
                problems += compare_verdicts(
                    label,
                    score(ref_labels, sensitivity),
                    js["all"][sensitivity],
                    TOL_MATH,
                    warnings,
                )

            # 3. Browser preprocess against the OpenCV preprocess.
            tensor, width, height = browser_preprocess(path)
            side = max(width, height)
            browser_output = session.run(None, {input_name: tensor})[0]
            browser_labels = _postprocess(
                [browser_output],
                side - width,
                side - height,
                1.0,
                1.0,
                width,
                height,
                INPUT,
                INPUT,
            )
            browser_verdict = score(browser_labels, "medium")
            delta = abs(browser_verdict["score"] - ref_verdict["score"])
            if delta > TOL_FILTER:
                problems.append(
                    f"{label}: browser preprocess moves the score by {delta:.3f}"
                )
            for sensitivity in SENSITIVITIES:
                problems += compare_verdicts(
                    label,
                    score(ref_labels, sensitivity),
                    score(browser_labels, sensitivity),
                    TOL_FILTER,
                    warnings,
                    allow_flip=True,
                )

            print(
                f"{label:<26} {ref_verdict['verdict']:<10} "
                f"{js['verdict']:<10} {browser_verdict['verdict']:<10} "
                f"{delta:7.3f} {js['math_ms']:6.1f}"
            )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    if warnings:
        print(f"{len(warnings)} border case(s), not a bug:")
        for item in warnings:
            print(f"  - {item}")
        print()
    if problems:
        print("FAIL")
        for item in problems:
            print(f"  - {item}")
        return 1

    print(
        f"OK: engine.js matches detector.py within {TOL_MATH} on every image, "
        f"and the browser path stays within {TOL_FILTER}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
