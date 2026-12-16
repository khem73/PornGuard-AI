"""Automated tests for the isolated model research environment.

Run from guardian/:

    python tools/model_research/tests.py

These tests check contracts, invalid-value handling, model-loading errors,
deterministic helpers, no-network behaviour, report redaction and isolation.
They do not require the downloaded candidate weights. They do not prove
real-world classification accuracy; precision and recall stay NOT MEASURED.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import socket
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

import models  # noqa: E402
import report as report_writer  # noqa: E402

BASELINE_MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
BASELINE_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
ZIP_0141 = os.path.join(BASE, "dist", "pornguard-ai-0.14.1.zip")
ZIP_SHA = "e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d"

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    print(f"{'PASS' if condition else 'FAIL'} {name}{' - ' + detail if detail else ''}")
    if not condition:
        failures.append(name)


def raises(func, exc_type) -> bool:
    try:
        func()
    except exc_type:
        return True
    except Exception:  # noqa: BLE001 - wrong exception is a failure, not a crash
        return False
    return False


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------- catalog tests


def test_catalog() -> None:
    catalog = load_json(os.path.join(HERE, "catalog.json"))
    check("catalog schema", catalog.get("schema") == "pornguard-model-research-catalog/1")
    baseline = catalog.get("baseline", {})
    check("catalog baseline hash matches frozen release", baseline.get("sha256") == BASELINE_SHA)
    check("catalog baseline size", baseline.get("bytes") == 12150158)
    check("catalog baseline is unresolved or blocked", "UNRESOLVED" in str(baseline.get("redistribution_status")))
    candidates = catalog.get("candidates", [])
    check("catalog has two primary candidates", [c.get("id") for c in candidates] == list(models.CANDIDATE_IDS))
    required_entry = {
        "id", "display_name", "source_repo", "source_revision", "artifact", "source_url",
        "sha256", "bytes", "local_research_status", "redistribution_status",
        "recommendation", "licences", "commercial_redistribution",
        "modification_conditions", "attribution_notices",
    }
    required_licence = {
        "model_weights", "architecture_base", "onnx_export", "runtime_dependency", "training_data",
    }
    for entry in candidates:
        cid = entry.get("id", "?")
        check(f"{cid} catalog fields complete", required_entry <= set(entry))
        check(f"{cid} licence sections complete", required_licence <= set(entry.get("licences", {})))
        check(f"{cid} source revision is pinned 40-hex", bool(re.fullmatch(r"[0-9a-f]{40}", str(entry.get("source_revision")))))
        check(f"{cid} artefact revision is pinned 40-hex", bool(re.fullmatch(r"[0-9a-f]{40}", str(entry.get("artifact_revision")))))
        check(f"{cid} hash is 64-hex", bool(re.fullmatch(r"[0-9a-f]{64}", str(entry.get("sha256")))))
        check(f"{cid} source URL pins the artefact revision", str(entry.get("artifact_revision")) in str(entry.get("source_url")))
        check(f"{cid} status is LICENSING REVIEW REQUIRED", entry.get("redistribution_status") == "LICENSING REVIEW REQUIRED")
        check(f"{cid} commercial text says NOT CLEARED", "NOT CLEARED" in str(entry.get("commercial_redistribution")))
        check(f"{cid} training data rights unresolved", entry["licences"]["training_data"].get("rights_status") == "UNRESOLVED")
        check(f"{cid} attribution list is not empty", isinstance(entry.get("attribution_notices"), list) and len(entry["attribution_notices"]) >= 3)
        check(f"{cid} recommendation is not a production approval", "NO-GO" in str(entry.get("recommendation")))
        check(f"{cid} weights licence name present", bool(entry["licences"]["model_weights"].get("name")))
        check(f"{cid} runtime dependency present", "ONNX Runtime" in str(entry["licences"]["runtime_dependency"].get("name")))
    metadata = load_json(os.path.join(HERE, "metadata_report.json"))
    for entry in candidates:
        seen = metadata.get("candidates", {}).get(entry["id"], {})
        check(f"{entry['id']} catalog hash matches inspected file", seen.get("sha256") == entry.get("sha256"))
        check(f"{entry['id']} catalog size matches inspected file", seen.get("bytes") == entry.get("bytes"))


# -------------------------------------------------------------- metadata tests


def test_metadata() -> None:
    report = load_json(os.path.join(HERE, "metadata_report.json"))
    check("metadata report schema", report.get("schema") == "pornguard-model-metadata-report/1")
    check("metadata report is aggregate-only", report_writer.check_aggregate_only(report) == [])
    check("metadata report checks all PASS", all(c.get("status") == "PASS" for c in report.get("checks", [])))
    baseline = report.get("baseline", {})
    check("baseline model hash unchanged", baseline.get("sha256") == BASELINE_SHA)
    check("baseline opset 17", {"domain": "ai.onnx", "version": 17} in (baseline.get("opset") or []))
    check("baseline input name images", baseline.get("inputs", [{}])[0].get("name") == "images")
    check("baseline output name output0", baseline.get("outputs", [{}])[0].get("name") == "output0")
    check("baseline probe output shape", baseline.get("probe_output_shape") == [1, 22, 2100])
    check("baseline metadata says AGPL-3.0", "AGPL-3.0" in str((baseline.get("metadata") or {}).get("license")))

    owen = report.get("candidates", {}).get("owen-xs", {})
    check("owen input name image", owen.get("inputs", [{}])[0].get("name") == "image")
    check("owen input type float32", owen.get("inputs", [{}])[0].get("type") == "tensor(float)")
    owen_shape = owen.get("inputs", [{}])[0].get("shape", [])
    check("owen input spatial shape 3x224x224", len(owen_shape) == 4 and owen_shape[1:] == [3, 224, 224])
    check("owen output name probabilities", owen.get("outputs", [{}])[0].get("name") == "probabilities")
    check("owen output width 3", owen.get("outputs", [{}])[0].get("shape", [None, 0])[-1] == 3)
    check("owen opset 18", {"domain": "ai.onnx", "version": 18} in (owen.get("opset") or []))
    for probe_name in ("zeros", "seeded_uniform"):
        probe = (owen.get("probe") or {}).get(probe_name, {})
        check(f"owen {probe_name} output sums to 1", abs(float(probe.get("sum", 0)) - 1.0) <= 1e-4)
        check(f"owen {probe_name} has NSFL NSFW SFW keys", set((probe.get("probabilities") or {}).keys()) == {"NSFL", "NSFW", "SFW"})

    marqo = report.get("candidates", {}).get("marqo-384", {})
    check("marqo input name input", marqo.get("inputs", [{}])[0].get("name") == "input")
    check("marqo input fixed shape", marqo.get("inputs", [{}])[0].get("shape") == [1, 3, 384, 384])
    check("marqo output name logits", marqo.get("outputs", [{}])[0].get("name") == "logits")
    check("marqo output shape [1, 2]", marqo.get("outputs", [{}])[0].get("shape") == [1, 2])
    check("marqo opset 17", {"domain": "ai.onnx", "version": 17} in (marqo.get("opset") or []))
    for probe_name in ("zeros", "seeded_uniform"):
        probe = (marqo.get("probe") or {}).get(probe_name, {})
        check(f"marqo {probe_name} probabilities sum to 1", abs(float(probe.get("sum", 0)) - 1.0) <= 1e-4)
        check(f"marqo {probe_name} has nsfw safe keys", set((probe.get("probabilities") or {}).keys()) == {"nsfw", "safe"})


# -------------------------------------------------------------- input tests


def test_input_validation() -> None:
    for model_id, shape in (("owen-xs", (1, 3, 224, 224)), ("marqo-384", (1, 3, 384, 384))):
        low, high = models.CONTRACTS[model_id]["input_range"]
        check(f"{model_id} accepts valid zeros", models.validate_input_tensor(np.zeros(shape, np.float32), model_id).shape == shape)
        good = np.full(shape, (low + high) / 2.0, dtype=np.float32)
        check(f"{model_id} accepts valid mid-range tensor", models.validate_input_tensor(good, model_id).shape == shape)
        check(f"{model_id} rejects wrong batch", raises(lambda: models.validate_input_tensor(np.zeros((2, 3, shape[2], shape[3]), np.float32), model_id), models.ModelContractError))
        check(f"{model_id} rejects wrong channels", raises(lambda: models.validate_input_tensor(np.zeros((1, 1, shape[2], shape[3]), np.float32), model_id), models.ModelContractError))
        check(f"{model_id} rejects wrong size", raises(lambda: models.validate_input_tensor(np.zeros((1, 3, shape[2] - 1, shape[3] - 1), np.float32), model_id), models.ModelContractError))
        check(f"{model_id} rejects float64", raises(lambda: models.validate_input_tensor(np.zeros(shape, np.float64), model_id), models.ModelContractError))
        check(f"{model_id} rejects list input", raises(lambda: models.validate_input_tensor([[0.0]], model_id), models.ModelContractError))
        nan = np.zeros(shape, np.float32)
        nan[0, 0, 0, 0] = np.nan
        check(f"{model_id} rejects NaN", raises(lambda: models.validate_input_tensor(nan, model_id), models.ModelContractError))
        inf = np.zeros(shape, np.float32)
        inf[0, 0, 0, 0] = np.inf
        check(f"{model_id} rejects Infinity", raises(lambda: models.validate_input_tensor(inf, model_id), models.ModelContractError))
        high_bad = np.full(shape, high + 1.0, dtype=np.float32)
        check(f"{model_id} rejects out-of-range high", raises(lambda: models.validate_input_tensor(high_bad, model_id), models.ModelContractError))
        low_bad = np.full(shape, low - 1.0, dtype=np.float32)
        check(f"{model_id} rejects out-of-range low", raises(lambda: models.validate_input_tensor(low_bad, model_id), models.ModelContractError))
    check("unknown model id rejected", raises(lambda: models.validate_input_tensor(np.zeros((1, 3, 224, 224), np.float32), "unknown"), models.ModelContractError))


# -------------------------------------------------------------- output tests


def test_output_validation() -> None:
    owen = models.normalize_output("owen-xs", np.array([[0.2, 0.3, 0.5]], dtype=np.float32))
    check("owen risk score is NSFW probability", math.isclose(owen["risk_score"], 0.3, abs_tol=1e-6))
    check("owen combined score adds NSFL", math.isclose(owen["risk_score_combined"], 0.5, abs_tol=1e-6))
    check("owen labels order", owen["labels"] == ["NSFL", "NSFW", "SFW"])
    marqo = models.normalize_output("marqo-384", np.array([[0.0, 0.0]], dtype=np.float32))
    check("marqo equal logits give 0.5 risk", math.isclose(marqo["risk_score"], 0.5, abs_tol=1e-6))
    strong = models.normalize_output("marqo-384", np.array([[4.0, -4.0]], dtype=np.float32))
    check("marqo softmax applied outside graph", math.isclose(strong["risk_score"], 1 / (1 + math.exp(-8)), abs_tol=1e-5))
    check("marqo labels order", strong["labels"] == ["nsfw", "safe"])
    bad_owen = [
        np.array([[np.nan, 0.2, 0.8]], np.float32),
        np.array([[0.5, 0.5]], np.float32),
        np.array([[-0.1, 0.5, 0.6]], np.float32),
        np.array([[0.5, 0.5, 0.5]], np.float32),
    ]
    for index, output in enumerate(bad_owen):
        check(f"owen rejects invalid output {index + 1}", raises(lambda o=output: models.normalize_output("owen-xs", o), models.ModelContractError))
    bad_marqo = [
        np.array([[np.nan, 0.1]], np.float32),
        np.array([[np.inf, 0.1]], np.float32),
        np.array([[0.1, 0.2, 0.3]], np.float32),
        np.array([[1, 2]], np.int32),
    ]
    for index, output in enumerate(bad_marqo):
        check(f"marqo rejects invalid output {index + 1}", raises(lambda o=output: models.normalize_output("marqo-384", o), models.ModelContractError))
    check("validate_probabilities rejects negative", raises(lambda: models.validate_probabilities([-0.1, 1.1]), models.ModelContractError))
    check("validate_probabilities rejects bad sum", raises(lambda: models.validate_probabilities([0.2, 0.2]), models.ModelContractError))
    check("validate_probabilities rejects empty", raises(lambda: models.validate_probabilities([]), models.ModelContractError))
    check("softmax uniform is 0.5", np.allclose(models.softmax([0.0, 0.0]), [0.5, 0.5]))
    check("softmax is stable on large logits", np.allclose(models.softmax([1000.0, 0.0]), [1.0, 0.0]))
    check("softmax rejects NaN", raises(lambda: models.softmax([np.nan, 1.0]), models.ModelContractError))
    check("softmax rejects empty", raises(lambda: models.softmax([]), models.ModelContractError))


# ------------------------------------------------------- deterministic helpers


def test_deterministic_helpers() -> None:
    rng = np.random.default_rng(7)
    source = rng.integers(0, 256, size=(37, 23, 3), dtype=np.uint8)
    for model_id in models.CANDIDATE_IDS:
        first = models.preprocess_image(source, model_id)
        second = models.preprocess_image(source, model_id)
        check(f"{model_id} preprocessing is deterministic", np.array_equal(first, second))
        check(f"{model_id} preprocessing shape", tuple(first.shape) == tuple(models.CONTRACTS[model_id]["input_shape"]))
        check(f"{model_id} preprocessing dtype float32", first.dtype == np.float32)
        low, high = models.CONTRACTS[model_id]["input_range"]
        check(f"{model_id} preprocessing range", float(first.min()) >= low and float(first.max()) <= high)
        pil = Image.fromarray(source, mode="RGB")
        from_pil = models.preprocess_image(pil, model_id)
        check(f"{model_id} PIL and array inputs agree", np.array_equal(first, from_pil))

    white = Image.new("RGB", (8, 8), (255, 255, 255))
    black = Image.new("RGB", (8, 8), (0, 0, 0))
    red = Image.new("RGB", (8, 8), (255, 0, 0))
    owen_white = models.preprocess_image(white, "owen-xs")
    owen_black = models.preprocess_image(black, "owen-xs")
    owen_red = models.preprocess_image(red, "owen-xs")
    marqo_white = models.preprocess_image(white, "marqo-384")
    marqo_black = models.preprocess_image(black, "marqo-384")
    marqo_red = models.preprocess_image(red, "marqo-384")
    check("owen white is 255", bool(np.allclose(owen_white, 255.0)))
    check("owen black is 0", bool(np.allclose(owen_black, 0.0)))
    check("owen channel order is RGB", bool(np.allclose(owen_red[0, 0], 255.0) and np.allclose(owen_red[0, 1:], 0.0)))
    check("marqo white maps to +1", bool(np.allclose(marqo_white, 1.0)))
    check("marqo black maps to -1", bool(np.allclose(marqo_black, -1.0)))
    check("marqo channel order is RGB", bool(np.allclose(marqo_red[0, 0], 1.0) and np.allclose(marqo_red[0, 1:], -1.0)))

    runs = [{"a": 10.0}, {"a": 20.0}, {"a": 30.0}]
    first = models.aggregate_runs(runs, ("a",))
    second = models.aggregate_runs(list(reversed(runs)), ("a",))
    check("aggregate stats deterministic", first == second)
    check("aggregate median correct", first["a"]["median"] == 20.0)
    check("aggregate min/max/mean correct", first["a"]["min"] == 10.0 and first["a"]["max"] == 30.0 and first["a"]["mean"] == 20.0)
    check("aggregate ignores invalid values", models.aggregate_runs([{"a": None}, {"a": "x"}], ("a",))["a"] is None)
    check("aggregate missing key returns None", models.aggregate_runs([{}], ("a",))["a"] is None)

    # Deterministic tiny protobuf ModelProto opset reader check.
    def enc_varint(n: int) -> bytes:
        out = bytearray()
        while True:
            byte = n & 0x7F
            n >>= 7
            if n:
                out.append(byte | 0x80)
            else:
                out.append(byte)
                return bytes(out)

    inner = b"\x0a\x07ai.onnx" + b"\x10" + enc_varint(18)
    proto = b"\x42" + enc_varint(len(inner)) + inner
    with tempfile.NamedTemporaryFile(delete=False, suffix=".bin") as fh:
        fh.write(proto)
        temp_path = fh.name
    try:
        parsed = models.parse_opset(temp_path)
        check("opset reader parses ai.onnx 18", parsed == [{"domain": "ai.onnx", "version": 18}])
    finally:
        os.remove(temp_path)


# --------------------------------------------------------- model loading tests


def test_model_loading_errors() -> None:
    check("missing model raises ModelLoadError", raises(lambda: models.inspect_model(os.path.join(tempfile.gettempdir(), "pg-definitely-missing-file.onnx"), "owen-xs"), models.ModelLoadError))
    empty = tempfile.NamedTemporaryFile(delete=False, suffix=".onnx")
    empty.close()
    garbage = tempfile.NamedTemporaryFile(delete=False, suffix=".onnx")
    garbage.write(b"this is not an onnx model")
    garbage.close()
    try:
        check("empty model raises ModelLoadError", raises(lambda: models.inspect_model(empty.name, "owen-xs"), models.ModelLoadError))
        check("garbage model raises ModelLoadError", raises(lambda: models.inspect_model(garbage.name, "owen-xs"), models.ModelLoadError))
    finally:
        os.remove(empty.name)
        os.remove(garbage.name)
    check("inspect rejects unknown model id", raises(lambda: models.inspect_model(BASELINE_MODEL, "unknown"), models.ModelContractError))


# ------------------------------------------------------------- no-network tests


def test_no_network() -> None:
    scanned = [
        os.path.join(HERE, "models.py"),
        os.path.join(HERE, "inspect_models.py"),
        os.path.join(HERE, "edge_feasibility.py"),
        os.path.join(HERE, "edge_harness", "probe.js"),
    ]
    forbidden = ("http://", "https://", "XMLHttpRequest", "WebSocket", "sendBeacon", "importScripts(")
    for path in scanned:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        hits = [token for token in forbidden if token in text]
        check(f"no remote-network tokens in {os.path.basename(path)}", hits == [], ",".join(hits))
        if path.endswith(".py"):
            py_hits = [token for token in ("import socket", "import requests", "import urllib", "from urllib", "from http") if token in text]
            check(f"no Python network imports in {os.path.basename(path)}", py_hits == [], ",".join(py_hits))
    with open(os.path.join(HERE, "edge_harness", "probe.js"), encoding="utf-8") as fh:
        probe_js = fh.read()
    check("probe.js fetches only a chrome-extension local URL", "chrome.runtime.getURL(model.file)" in probe_js and probe_js.count("fetch(") == 1)
    check("network downloader is isolated and explicit", os.path.isfile(os.path.join(HERE, "fetch_models.py")))

    # ONNX Runtime inference must work with sockets blocked.
    import onnxruntime as ort

    original_socket = socket.socket

    def blocked(*_args, **_kwargs):
        raise RuntimeError("network blocked by research test")

    socket.socket = blocked
    try:
        session = ort.InferenceSession(BASELINE_MODEL, providers=["CPUExecutionProvider"])
        output = session.run(None, {session.get_inputs()[0].name: np.zeros((1, 3, 320, 320), np.float32)})[0]
        check("baseline inference works with sockets blocked", output.shape == (1, 22, 2100) and bool(np.all(np.isfinite(output))))
        image = Image.new("RGB", (5, 5), (10, 20, 30))
        check("preprocessing works with sockets blocked", models.preprocess_image(image, "owen-xs").shape == (1, 3, 224, 224))
    finally:
        socket.socket = original_socket
    with open(os.path.join(TOOLS, "browser_smoke.py"), encoding="utf-8") as fh:
        launcher = fh.read()
    check("browser launcher maps all DNS to localhost", "--host-resolver-rules=MAP * 127.0.0.1" in launcher)
    check("browser launcher disables background networking", "--disable-background-networking" in launcher)


# --------------------------------------------------------- report redaction tests


def test_report_redaction() -> None:
    check("redaction accepts aggregate report", report_writer.check_aggregate_only({"model_id": "owen-xs", "fpr": 0.1, "items": 120}) == [])
    check("redaction rejects file key", bool(report_writer.check_aggregate_only({"file": "x"})))
    check("redaction rejects path key", bool(report_writer.check_aggregate_only({"path": "x"})))
    check("redaction rejects nested thumbnail key", bool(report_writer.check_aggregate_only({"a": {"thumbnail": "x"}})))
    check("redaction rejects data_url key", bool(report_writer.check_aggregate_only({"data_url": "data:image/png;base64,AA"})))
    check("redaction rejects jpg name in text", bool(report_writer.check_aggregate_only({"note": "sample.jpg"})))
    check("redaction rejects data URL in text", bool(report_writer.check_aggregate_only({"note": "data:image/png;base64,AA"})))
    check("redaction rejects Windows path", bool(report_writer.check_aggregate_only({"note": "C:\\Users\\someone\\file"})))
    for path in (
        os.path.join(HERE, "metadata_report.json"),
        os.path.join(HERE, "edge_feasibility_report.json"),
    ):
        if os.path.isfile(path):
            check(f"report is aggregate-only: {os.path.basename(path)}", report_writer.check_aggregate_only(load_json(path)) == [])


# ------------------------------------------------------- isolation and frozen tests


def test_isolation_and_frozen() -> None:
    production = load_json(os.path.join(BASE, "extension", "manifest.json"))
    research = load_json(os.path.join(HERE, "edge_harness", "manifest.json"))
    check("production manifest still 0.14.1", production.get("version") == "0.14.1")
    check("production permissions unchanged", production.get("permissions") == ["storage", "declarativeNetRequest", "alarms", "offscreen"])
    check("research manifest name says NOT PRODUCTION", "NOT PRODUCTION" in research.get("name", ""))
    check("research manifest has no permissions", "permissions" not in research)
    check("research is not the production extension", research.get("name") != production.get("name"))
    check("no research probe inside extension", not os.path.exists(os.path.join(BASE, "extension", "probe.js")) and not os.path.exists(os.path.join(BASE, "extension", "edge_harness")))
    check("frozen model hash unchanged", sha256_file(BASELINE_MODEL) == BASELINE_SHA)
    check("frozen v0.14.1 ZIP hash unchanged", sha256_file(ZIP_0141) == ZIP_SHA)
    with zipfile.ZipFile(ZIP_0141) as zf:
        names = zf.namelist()
    check("frozen ZIP has 30 files", len(names) == 30, str(len(names)))
    check("frozen ZIP has no research files", not any("model_research" in n or "probe" in n or "owen" in n.lower() or "marqo" in n.lower() for n in names))
    dist_files = os.listdir(os.path.join(BASE, "dist"))
    check("no v0.15 or v0.16 ZIP exists", not any("0.15" in name or "0.16" in name for name in dist_files))
    with open(os.path.join(BASE, "extension", "policy.js"), encoding="utf-8") as fh:
        policy = fh.read()
    check("sensitivity thresholds unchanged", all(token in policy for token in ("low: [0.45, 0.75]", "medium: [0.3, 0.6]", "high: [0.18, 0.45]")))
    with open(os.path.join(BASE, "extension", "engine.js"), encoding="utf-8") as fh:
        engine = fh.read()
    check("production engine still detector-based", "export const INPUT = 320" in engine and "postprocess" in engine)
    result = subprocess.run(["git", "-C", BASE, "ls-files", "tools/model_research"], capture_output=True, text=True, check=False)
    tracked = result.stdout.splitlines()
    binaries = [name for name in tracked if name.lower().endswith((".onnx", ".safetensors", ".bin", ".pt", ".h5", ".tflite", ".jpg", ".png"))]
    check("no model weights or images tracked under tools/model_research", binaries == [], ",".join(binaries[:3]))
    status = subprocess.run(["git", "-C", BASE, "status", "--porcelain", "--", "extension", "dist"], capture_output=True, text=True, check=False)
    check("extension and dist have no uncommitted changes", status.stdout.strip() == "", status.stdout.strip()[:120])


# ----------------------------------------------------- edge report structure tests


def test_edge_report() -> None:
    path = os.path.join(HERE, "edge_feasibility_report.json")
    if not os.path.isfile(path):
        check("edge report exists", False)
        return
    report = load_json(path)
    check("edge report exists", True)
    check("edge report schema", report.get("schema") == "pornguard-edge-feasibility-report/1")
    check("edge report is aggregate-only", report_writer.check_aggregate_only(report) == [])
    check("edge report browser is Microsoft Edge", str(report.get("browser", "")).startswith("Microsoft Edge"))
    research = report.get("research_extension", {})
    check("edge report research extension is isolated and not shipped", research.get("isolated") is True and research.get("shipped") is False and "NOT PRODUCTION" in str(research.get("name")))
    check("edge report production_files_changed false", research.get("production_files_changed") is False)
    check("edge report runtime is WASM", "WASM" in str(report.get("method", {}).get("runtime")))
    catalog = load_json(os.path.join(HERE, "catalog.json"))
    by_id = {item["id"]: item for item in catalog["candidates"]}
    for model_id in models.CANDIDATE_IDS:
        block = report.get("feasibility", {}).get(model_id, {})
        check(f"{model_id} edge report present", bool(block))
        check(f"{model_id} edge load/inference status recorded", block.get("edge_load_and_inference") in ("PASS", "FAIL"))
        runs = block.get("runs", [])
        check(f"{model_id} has 3 benchmark runs", len(runs) == 3)
        summary = block.get("timing_summary", {})
        for key in ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms", "peak_memory_mb"):
            stat = summary.get(key)
            check(f"{model_id} timing summary has {key}", isinstance(stat, dict) and stat.get("runs") == 3)
        if block.get("all_runs_ok"):
            for run in runs:
                out = run.get("output", {})
                check(f"{model_id} run {run.get('run')} output valid", out.get("sums_valid") is True and out.get("risks_in_range") is True)
            stability = block.get("stability", {})
            check(f"{model_id} stability 100 scans", stability.get("completed_scans") == 100)
            check(f"{model_id} stability has no errors", stability.get("errors") == 0)
            check(f"{model_id} stability has no verdict flips", stability.get("flips") == 0)
        model_meta = report.get("models", {}).get(model_id, {})
        check(f"{model_id} edge report hash matches catalog", model_meta.get("sha256") == by_id[model_id]["sha256"])
        check(f"{model_id} edge report revision pinned", model_meta.get("source_revision") == by_id[model_id]["source_revision"])
        check(f"{model_id} edge report keeps review status", model_meta.get("redistribution_status") == "LICENSING REVIEW REQUIRED")
    baseline = report.get("baseline_reference", {})
    check("edge report includes baseline reference", baseline.get("status") == "REFERENCE FROM M4 REPORT")
    fixtures = report.get("benign_fixtures") or {}
    if fixtures.get("status") != "FAILED":
        check("fixture provenance items 120", (fixtures.get("provenance") or {}).get("items") == 120)
        check("fixture folder deleted", (fixtures.get("provenance") or {}).get("temporary_folder_deleted") is True)
        for model_id in models.CANDIDATE_IDS:
            block = fixtures.get(model_id, {})
            check(f"{model_id} fixture block present", bool(block))
            check(f"{model_id} precision NOT MEASURED", block.get("precision") == "NOT MEASURED")
            check(f"{model_id} recall NOT MEASURED", block.get("recall") == "NOT MEASURED")
            check(f"{model_id} TP/FN/FNR NOT MEASURED", block.get("tp") == "NOT MEASURED" and block.get("fn") == "NOT MEASURED" and block.get("fnr") == "NOT MEASURED")
            check(f"{model_id} fixture runs 3", block.get("runs") == 3)
            check(f"{model_id} fixture threshold table has 4 rows", len(block.get("threshold_table_risk") or []) == 4)
            if model_id == "owen-xs":
                check("owen fixture combined table has 4 rows", len(block.get("threshold_table_combined") or []) == 4)
            check(f"{model_id} fixture stability fraction is present", isinstance((block.get("stability") or {}).get("stable_fraction"), float))
    else:
        check("fixture phase did not fail", False, str(fixtures.get("error"))[:160])


def main() -> int:
    for test in (
        test_catalog,
        test_metadata,
        test_input_validation,
        test_output_validation,
        test_deterministic_helpers,
        test_model_loading_errors,
        test_no_network,
        test_report_redaction,
        test_isolation_and_frozen,
        test_edge_report,
    ):
        print(f"\n--- {test.__name__} ---")
        test()
    total = 0
    passed = 0
    # Count from printed lines is unnecessary; failures list is authoritative.
    print(f"\nRESULT: {'PASS' if not failures else 'FAIL'}")
    if failures:
        print("Failed checks:")
        for name in failures:
            print(" -", name)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
