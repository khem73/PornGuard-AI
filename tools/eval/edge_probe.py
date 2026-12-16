"""Run the real Edge production preprocessing and model inside a throw-away copy.

The probe uses the same method as tools/parity_investigate.py:
  * copy extension/ to a temporary folder, keep the model;
  * add one export line for preprocess() and a small probe page;
  * start headless Edge with DNS mapped to 127.0.0.1;
  * call functions inside the extension origin.

The probe reads image bytes from the local disk and passes them to the
extension page. Nothing is uploaded and no external host is contacted.
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import browser_smoke as bs  # noqa: E402

PROBE_JS = r"""
import { classifyImage, preprocess } from "./offscreen.js";
import { scoreVerdict } from "./policy.js";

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

window.__evalTensor = async (imageB64, mime) => {
  const bytes = b64ToBytes(imageB64);
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime || "image/jpeg" }));
  try {
    const prepared = preprocess(bitmap);
    const raw = new Uint8Array(
      prepared.data.buffer,
      prepared.data.byteOffset,
      prepared.data.byteLength
    );
    return { width: prepared.width, height: prepared.height, data64: bytesToB64(raw) };
  } finally {
    bitmap.close();
  }
};

window.__evalClassify = async (imageB64, mime) => {
  const bytes = b64ToBytes(imageB64);
  const result = await classifyImage(bytes, "medium", mime || "image/jpeg");
  const labels = result.labels || [];
  const all = {};
  for (const sensitivity of ["low", "medium", "high"]) {
    all[sensitivity] = scoreVerdict(labels, sensitivity);
  }
  return { ms: result.ms, labels_count: labels.length, all };
};

window.__evalReady = true;
"""

PROBE_HTML = (
    "<!doctype html><meta charset=\"utf-8\"><title>eval probe</title>"
    "<script type=\"module\" src=\"eval_probe.js\"></script>\n"
)


def prepare_probe_extension(root: str) -> str:
    ext_dir = bs.prepare_copy(os.path.join(root, "probe"), keep_model=True)
    with open(os.path.join(ext_dir, "offscreen.js"), "a", encoding="utf-8") as fh:
        fh.write("\nexport { preprocess };\n")
    with open(os.path.join(ext_dir, "eval_probe.js"), "w", encoding="utf-8") as fh:
        fh.write(PROBE_JS)
    with open(os.path.join(ext_dir, "eval_probe.html"), "w", encoding="utf-8") as fh:
        fh.write(PROBE_HTML)
    return ext_dir


def extension_name() -> str:
    with open(os.path.join(BASE, "extension", "manifest.json"), encoding="utf-8") as fh:
        return json.load(fh)["name"]


class EdgeProbe:
    def __init__(self, root: str, browser, session: str, target_id: str):
        self.root = root
        self.browser = browser
        self.session = session
        self.target_id = target_id

    @classmethod
    async def start(cls, headless: bool = True) -> "EdgeProbe":
        root = tempfile.mkdtemp(prefix="pornguard-eval-edge-")
        ext_dir = prepare_probe_extension(root)
        browser = bs.new_browser(os.path.join(root, "probe"), ext_dir, True, headless)
        try:
            await browser.connect()
            ext_id, _worker, _worker_session = await browser.find_extension(extension_name())
            created = await browser.send(
                "Target.createTarget",
                {"url": f"chrome-extension://{ext_id}/eval_probe.html"},
            )
            target_id = created["targetId"]
            session = await browser.attach(target_id)
            ready = False
            for _ in range(120):
                await asyncio.sleep(0.25)
                try:
                    ready = bool(
                        await browser.evaluate(
                            "Boolean(window.__evalReady)",
                            session,
                            await_promise=False,
                        )
                    )
                except Exception:  # noqa: BLE001
                    ready = False
                if ready:
                    break
            if not ready:
                raise RuntimeError("evaluation probe page did not load")
            return cls(root, browser, session, target_id)
        except Exception:
            bs.stop(browser)
            shutil.rmtree(root, ignore_errors=True)
            raise

    async def tensor_b64(self, image_b64: str, mime: str) -> dict:
        return await self.browser.evaluate(
            f"window.__evalTensor({json.dumps(image_b64)}, {json.dumps(mime)})",
            self.session,
        )

    async def classify_b64(self, image_b64: str, mime: str) -> dict:
        return await self.browser.evaluate(
            f"window.__evalClassify({json.dumps(image_b64)}, {json.dumps(mime)})",
            self.session,
        )

    async def close(self) -> None:
        try:
            bs.stop(self.browser)
        finally:
            shutil.rmtree(self.root, ignore_errors=True)

    async def __aenter__(self) -> "EdgeProbe":
        return self

    async def __aexit__(self, *_exc) -> None:
        await self.close()


def edge_version() -> str:
    result = subprocess.run(
        [bs.edge_path(), "--version"], capture_output=True, text=True, check=False
    )
    return (result.stdout or "").strip()


def read_b64(path: str) -> str:
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")
