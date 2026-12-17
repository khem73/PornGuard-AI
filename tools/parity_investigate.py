"""Investigate the parity border case stage by stage.

Run from the guardian folder:

    python tools/parity_investigate.py
    python tools/parity_investigate.py --out tools/parity_investigate_report.json

The test uses the same derived images as tools/parity_test.py. For each image it
compares:
  * the Python detector path (OpenCV preprocess, Python ONNX Runtime, Python
    scoring on labels rounded to 4 places, as detector._detect does),
  * the JS engine on the same Python model output,
  * the browser-like cv2 preprocess emulation used by parity_test.py,
  * the real production browser path in Edge (canvas preprocess + ORT WASM +
    engine.js + policy.js),
  * Python ONNX Runtime on the exact canvas tensor from Edge.

Only harmless demo images and derived crops are used. No adult site is contacted.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time

import cv2
import numpy as np
import onnxruntime

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import parity_test as pt  # noqa: E402
import browser_smoke as bs  # noqa: E402
from nudenet.nudenet import _postprocess, _read_image  # noqa: E402

import detector as guardian_detector  # noqa: E402

MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
SENSITIVITIES = ("low", "medium", "high")
BORDER_IMAGE = "suggestive-tall.jpg"
BORDER_SENSITIVITY = "low"

PROBE_JS = r"""
import { classifyImage, preprocess } from "./offscreen.js";
import { scoreVerdict } from "./engine.js";

function b64ToBytes(text) {
  const binary = atob(text);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
  return out;
}

function bytesToB64(bytes) {
  let binary = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}

window.__probe = async (imageB64, includeTensor) => {
  const bytes = b64ToBytes(imageB64);
  const bitmap = await createImageBitmap(new Blob([bytes], { type: "image/jpeg" }));
  const prepared = preprocess(bitmap);
  const width = prepared.width;
  const height = prepared.height;
  let data64 = null;
  if (includeTensor) {
    const raw = new Uint8Array(prepared.data.buffer, prepared.data.byteOffset, prepared.data.byteLength);
    data64 = bytesToB64(raw);
  }
  bitmap.close();

  const result = await classifyImage(bytes, "medium");
  const labels = result.labels || [];
  const all = {};
  for (const sensitivity of ["low", "medium", "high"]) {
    all[sensitivity] = scoreVerdict(labels, sensitivity);
  }
  return {
    width,
    height,
    data64,
    classification: {
      verdict: result.verdict,
      score: result.score,
      explicit_score: result.explicit_score,
      suggestive_score: result.suggestive_score,
      sensitivity: result.sensitivity,
      ms: result.ms,
    },
    labels,
    all,
  };
};
"""

PROBE_HTML = (
    "<!doctype html><meta charset=\"utf-8\"><title>parity probe</title>"
    "<script type=\"module\" src=\"parity_probe.js\"></script>\n"
)


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def labels_for_json(labels: list[dict]) -> list[dict]:
    return [{"class": d["class"], "score": float(d["score"]), "box": [int(v) for v in d["box"]]} for d in labels]


def rounded_labels(labels: list[dict]) -> list[dict]:
    return [
        {"class": d["class"], "score": round(float(d["score"]), 4), "box": [int(v) for v in d["box"]]}
        for d in labels
    ]


def annotate(verdict: dict, label: str) -> dict:
    return {"label": label, **verdict}


def js_policy(js_labels: list[dict]) -> dict:
    """Run extension/policy.js scoreVerdict on the given labels via Bun."""
    bun = pt.find_bun()
    if not bun:
        raise RuntimeError("Bun not found")
    code = (
        'import { scoreVerdict } from "./extension/engine.js";\n'
        "const data = JSON.parse(await Bun.stdin.text());\n"
        "const out = {};\n"
        'for (const s of ["low", "medium", "high"]) out[s] = scoreVerdict(data.labels, s);\n'
        "console.log(JSON.stringify(out));\n"
    )
    proc = pt.subprocess.run(
        [bun, "-e", code],
        input=json.dumps({"labels": js_labels}),
        cwd=BASE,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"bun policy failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return json.loads(proc.stdout)


def summarize_labels(labels: list[dict]) -> list[dict]:
    relevant = [
        "FEMALE_BREAST_COVERED",
        "FEMALE_GENITALIA_COVERED",
        "BELLY_EXPOSED",
        "FEMALE_BREAST_EXPOSED",
        "FEMALE_GENITALIA_EXPOSED",
        "BUTTOCKS_EXPOSED",
        "BUTTOCKS_COVERED",
    ]
    out = []
    for name in relevant:
        hits = [d for d in labels if d["class"] == name]
        if hits:
            best = max(hits, key=lambda d: d["score"])
            out.append({"class": name, "score": float(best["score"]), "box": best["box"]})
    return sorted(out, key=lambda d: -d["score"])


def compare_labels(a: list[dict], b: list[dict]) -> dict:
    amap = {}
    for item in a:
        amap[item["class"]] = max(amap.get(item["class"], 0.0), float(item["score"]))
    bmap = {}
    for item in b:
        bmap[item["class"]] = max(bmap.get(item["class"], 0.0), float(item["score"]))
    keys = sorted(set(amap) | set(bmap))
    diffs = {key: round(abs(amap.get(key, 0.0) - bmap.get(key, 0.0)), 6) for key in keys}
    biggest = max(diffs.items(), key=lambda kv: kv[1]) if diffs else ("", 0.0)
    return {
        "max_abs_diff": biggest[1],
        "biggest_class": biggest[0],
        "scores_a": {key: round(amap.get(key, 0.0), 6) for key in keys if amap.get(key, 0.0)},
        "scores_b": {key: round(bmap.get(key, 0.0), 6) for key in keys if bmap.get(key, 0.0)},
        "class_sets_equal": sorted(amap) == sorted(bmap),
    }


def prepare_probe_copy(root: str) -> str:
    ext_dir = bs.prepare_copy(os.path.join(root, "probe"), keep_model=True)
    with open(os.path.join(ext_dir, "offscreen.js"), "a", encoding="utf-8") as fh:
        fh.write("\nexport { preprocess };\n")
    with open(os.path.join(ext_dir, "parity_probe.js"), "w", encoding="utf-8") as fh:
        fh.write(PROBE_JS)
    with open(os.path.join(ext_dir, "parity_probe.html"), "w", encoding="utf-8") as fh:
        fh.write(PROBE_HTML)
    return ext_dir


async def run_browser_probe(root: str, images: list[tuple[str, str]], headless: bool) -> dict:
    ext_dir = prepare_probe_copy(root)
    browser = bs.new_browser(os.path.join(root, "probe"), ext_dir, True, headless)
    results = {}
    try:
        await browser.connect()
        ext_id, _worker, _session = await browser.find_extension("PornGuard AI - Content Blocker")
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/parity_probe.html"})
        target = created["targetId"]
        session = await browser.attach(target)
        ready = False
        for _ in range(120):
            await asyncio.sleep(0.25)
            try:
                ready = bool(await browser.evaluate("typeof window.__probe === 'function'", session, await_promise=False))
            except Exception:  # noqa: BLE001
                ready = False
            if ready:
                break
        if not ready:
            raise RuntimeError("parity probe page did not load")
        for name, path in images:
            with open(path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            include = name == BORDER_IMAGE
            print(f"  Edge: {name}", flush=True)
            value = await browser.evaluate(
                f"window.__probe({json.dumps(b64)}, {str(include).lower()})",
                session,
            )
            results[name] = value
        created = created
        await browser.send("Target.closeTarget", {"targetId": target})
    finally:
        bs.stop(browser)
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=os.path.join(HERE, "parity_investigate_report.json"))
    parser.add_argument("--headful", action="store_true")
    args = parser.parse_args()

    version = bs.subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": (version.stdout or "").strip(),
        "model_sha256": sha256(MODEL),
        "border_image": BORDER_IMAGE,
        "border_sensitivity": BORDER_SENSITIVITY,
        "images": {},
        "summary": {},
    }

    root = tempfile.mkdtemp(prefix="pornguard-parity-")
    tmp_images = tempfile.mkdtemp(prefix="pornguard-parity-images-")
    try:
        image_paths = pt.test_images(tmp_images)
        images = [(os.path.basename(path), path) for path in image_paths]
        if BORDER_IMAGE not in [name for name, _ in images]:
            raise RuntimeError("border image fixture was not created")
        print("running Edge production path...", flush=True)
        edge_results = asyncio.run(run_browser_probe(root, images, not args.headful))

        session = onnxruntime.InferenceSession(MODEL)
        input_name = session.get_inputs()[0].name
        score = guardian_detector.detector._score

        flips_edge_vs_python = []
        flips_emu_vs_python = []
        max_delta_edge_vs_python = {"value": 0.0, "image": "", "sensitivity": ""}
        max_delta_edge_vs_emu = {"value": 0.0, "image": "", "sensitivity": ""}
        border = None

        for name, path in images:
            blob, x_ratio, y_ratio, x_pad, y_pad, width, height = _read_image(path, 320)
            out = session.run(None, {input_name: blob})[0]
            ref_raw = _postprocess([out], x_pad, y_pad, x_ratio, y_ratio, width, height, 320, 320)
            ref_rounded = rounded_labels(ref_raw)

            # JS engine on the same raw Python model output.
            js_same = pt.run_js(pt.find_bun(), out, width, height)

            # Python emulation of the browser preprocess used by parity_test.py.
            emu_tensor, bw, bh = pt.browser_preprocess(path)
            emu_out = session.run(None, {input_name: emu_tensor})[0]
            side = max(bw, bh)
            emu_labels = _postprocess([emu_out], side - bw, side - bh, 1.0, 1.0, bw, bh, 320, 320)
            emu_rounded = rounded_labels(emu_labels)

            edge = edge_results[name]
            edge_labels = edge["labels"]
            edge_all = edge["all"]

            # Policy comparison on identical labels.
            prod_py_verdicts = {s: score(ref_rounded, s) for s in SENSITIVITIES}
            prod_js_verdicts = js_policy([{"class": d["class"], "score": d["score"]} for d in ref_rounded])
            policy_matches = all(
                prod_py_verdicts[s]["verdict"] == prod_js_verdicts[s]["verdict"]
                and abs(prod_py_verdicts[s]["score"] - prod_js_verdicts[s]["score"]) < 1e-9
                for s in SENSITIVITIES
            )

            # Python ONNX Runtime on the exact Edge canvas tensor.
            py_on_edge = None
            if edge.get("data64"):
                raw_bytes = base64.b64decode(edge["data64"])
                edge_tensor = np.frombuffer(raw_bytes, dtype=np.float32).reshape(1, 3, 320, 320)
                py_edge_out = session.run(None, {input_name: edge_tensor})[0]
                ew, eh = edge["width"], edge["height"]
                eside = max(ew, eh)
                py_edge_labels = _postprocess(
                    [py_edge_out], eside - ew, eside - eh, 1.0, 1.0, ew, eh, 320, 320
                )
                py_edge_rounded = rounded_labels(py_edge_labels)
                py_on_edge = {
                    "labels": summarize_labels(py_edge_rounded),
                    "all": {s: score(py_edge_rounded, s) for s in SENSITIVITIES},
                    "compare_to_edge_labels": compare_labels(py_edge_rounded, edge_labels),
                }
                tensor_vs_open = np.abs(edge_tensor[0] - blob[0])
                tensor_vs_emu = np.abs(edge_tensor[0] - emu_tensor[0])
                tensor_compare = {
                    "edge_vs_opencv_tensor": {
                        "max_abs_diff": round(float(tensor_vs_open.max()), 6),
                        "mean_abs_diff": round(float(tensor_vs_open.mean()), 6),
                        "fraction_diff_gt_1_255": round(float((tensor_vs_open > (1 / 255.0) + 1e-7).mean()), 6),
                    },
                    "edge_vs_emu_tensor": {
                        "max_abs_diff": round(float(tensor_vs_emu.max()), 6),
                        "mean_abs_diff": round(float(tensor_vs_emu.mean()), 6),
                        "fraction_diff_gt_1_255": round(float((tensor_vs_emu > (1 / 255.0) + 1e-7).mean()), 6),
                    },
                }
            else:
                tensor_compare = None

            entry = {
                "file": name,
                "size": [width, height],
                "python_production_rounded_labels": summarize_labels(ref_rounded),
                "python_raw_labels": summarize_labels(ref_raw),
                "python_production": prod_py_verdicts,
                "python_raw_score": {s: score(ref_raw, s) for s in SENSITIVITIES},
                "js_same_model_output": {
                    "labels": summarize_labels(js_same["labels"]),
                    "all": js_same["all"],
                    "score_delta_vs_python_rounded": {
                        s: round(abs(js_same["all"][s]["score"] - prod_py_verdicts[s]["score"]), 6)
                        for s in SENSITIVITIES
                    },
                    "verdicts_match_python": all(
                        js_same["all"][s]["verdict"] == prod_py_verdicts[s]["verdict"]
                        for s in SENSITIVITIES
                    ),
                },
                "js_policy_on_same_labels": prod_js_verdicts,
                "policy_logic_matches": policy_matches,
                "python_browser_preprocess_emu": {s: score(emu_rounded, s) for s in SENSITIVITIES},
                "edge_browser": {"labels": summarize_labels(edge_labels), "all": edge_all},
                "python_on_edge_tensor": py_on_edge,
                "tensor_compare": tensor_compare,
            }
            report["images"][name] = entry

            for s in SENSITIVITIES:
                py_v = prod_py_verdicts[s]
                emu_v = entry["python_browser_preprocess_emu"][s]
                edge_v = edge_all[s]
                delta = abs(edge_v["score"] - py_v["score"])
                if delta > max_delta_edge_vs_python["value"]:
                    max_delta_edge_vs_python = {"value": round(delta, 6), "image": name, "sensitivity": s}
                delta_emu = abs(edge_v["score"] - emu_v["score"])
                if delta_emu > max_delta_edge_vs_emu["value"]:
                    max_delta_edge_vs_emu = {"value": round(delta_emu, 6), "image": name, "sensitivity": s}
                if edge_v["verdict"] != py_v["verdict"]:
                    flips_edge_vs_python.append(
                        {
                            "image": name,
                            "sensitivity": s,
                            "python": py_v,
                            "edge": edge_v,
                            "delta": round(delta, 6),
                        }
                    )
                if emu_v["verdict"] != py_v["verdict"]:
                    flips_emu_vs_python.append(
                        {
                            "image": name,
                            "sensitivity": s,
                            "python": py_v,
                            "emu": emu_v,
                            "delta": round(abs(emu_v["score"] - py_v["score"]), 6),
                        }
                    )
            if name == BORDER_IMAGE:
                border = entry

        report["summary"] = {
            "images_tested": len(images),
            "sensitivity_cases": len(images) * len(SENSITIVITIES),
            "flips_edge_vs_python": flips_edge_vs_python,
            "flips_emu_vs_python": flips_emu_vs_python,
            "max_score_delta_edge_vs_python": max_delta_edge_vs_python,
            "max_score_delta_edge_vs_emu": max_delta_edge_vs_emu,
            "policy_logic_matches_all": all(
                entry["policy_logic_matches"] for entry in report["images"].values()
            ),
            "postprocess_verdicts_match_all": all(
                entry["js_same_model_output"]["verdicts_match_python"]
                for entry in report["images"].values()
            ),
            "max_js_postprocess_score_delta": max(
                max(entry["js_same_model_output"]["score_delta_vs_python_rounded"].values())
                for entry in report["images"].values()
            ),
        }
        report["border_detail"] = border
    finally:
        shutil.rmtree(root, ignore_errors=True)
        shutil.rmtree(tmp_images, ignore_errors=True)

    text = json.dumps(report, indent=2)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")

    print("\nBORDER CASE", BORDER_IMAGE, BORDER_SENSITIVITY)
    b = report["border_detail"]
    for label, value in (
        ("python raw", b["python_raw_score"][BORDER_SENSITIVITY]),
        ("python production", b["python_production"][BORDER_SENSITIVITY]),
        ("js same output", b["js_same_model_output"]["all"][BORDER_SENSITIVITY]),
        ("python browser emu", b["python_browser_preprocess_emu"][BORDER_SENSITIVITY]),
        ("edge production", b["edge_browser"]["all"][BORDER_SENSITIVITY]),
    ):
        print(f"  {label:<20} {json.dumps(value)}")
    print("  labels python:", json.dumps(b["python_production_rounded_labels"]))
    print("  labels edge:  ", json.dumps(b["edge_browser"]["labels"]))
    print("  tensor compare:", json.dumps(b["tensor_compare"]))
    print("  python on edge tensor:", json.dumps(b["python_on_edge_tensor"]))
    print("\nSUMMARY")
    print(json.dumps(report["summary"], indent=2))
    print(f"\nreport: {os.path.relpath(args.out, BASE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
