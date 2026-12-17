"""Automated tests for the Owen XS qualification research code.

Run from guardian/:

    python tools/model_research/owen_tests.py
    bun tools/model_research/owen_scoring_test.mjs

These tests check the model-specific scoring adapter, malformed results,
fixture generation, aggregate reports, no-network rules, isolation and the
frozen v0.14.1 release. They do not prove real-world accuracy; precision and
recall stay NOT MEASURED.
"""

from __future__ import annotations

import copy
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import namedtuple

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

import make_owen_fixtures as extra  # noqa: E402
import models  # noqa: E402
import owen_policy_mapping as mapping  # noqa: E402
import owen_scoring  # noqa: E402
import report as report_writer  # noqa: E402

BASELINE_MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
BASELINE_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
ZIP_0141 = os.path.join(BASE, "dist", "pornguard-ai-0.14.1.zip")
ZIP_SHA = "e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d"
Tensor = namedtuple("Tensor", "dims data")
passed = 0
failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    global passed
    if condition:
        passed += 1
        print(f"PASS {name}{' - ' + detail if detail else ''}")
    else:
        failures.append(name)
        print(f"FAIL {name}{' - ' + detail if detail else ''}")


def raises_code(func, code: str) -> bool:
    try:
        func()
    except owen_scoring.OwenOutputError as exc:
        return exc.code == code
    except Exception:  # noqa: BLE001
        return False
    return False


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def sha256_file(path: str) -> str:
    import hashlib

    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def valid_result() -> dict:
    return owen_scoring.make_owen_result({"probabilities": Tensor([1, 3], [0.2, 0.3, 0.5])})


def test_output_validation() -> None:
    result = valid_result()
    check("labels order NSFL NSFW SFW", result["labels"] == ["NSFL", "NSFW", "SFW"])
    check("valid probability values", result["probabilities"] == [0.2, 0.3, 0.5])
    check("risk nsfw is P(NSFW)", math.isclose(result["risk_scores"]["nsfw"], 0.3, abs_tol=1e-12))
    check("risk nsfl is P(NSFL)", math.isclose(result["risk_scores"]["nsfl"], 0.2, abs_tol=1e-12))
    check("combined risk is P(NSFW)+P(NSFL)", math.isclose(result["risk_scores"]["nsfw_or_nsfl"], 0.5, abs_tol=1e-12))
    check("top label SFW", result["top_label"] == "SFW")
    check("probability sum is one", math.isclose(result["probability_sum"], 1.0, abs_tol=1e-12))
    check("normalised result validates", owen_scoring.validate_normalised_result(result) is result)
    check("no NudeNet detector schema", "box" not in result and "FEMALE_BREAST_EXPOSED" not in result["label_scores"])
    check("output kind is probabilities", result["output_kind"] == "probabilities")
    tie = owen_scoring.owen_scores_from_probabilities([0.5, 0.5, 0.0])
    check("tie keeps first label", tie["top_label"] == "NSFL")
    nsfw_top = owen_scoring.owen_scores_from_probabilities([0.1, 0.8, 0.1])
    check("NSFW top label", nsfw_top["top_label"] == "NSFW")
    typed = owen_scoring.make_owen_result({"probabilities": Tensor([1, 3], np.array([0.2, 0.3, 0.5], np.float32))})
    check("numpy scalar data accepted", typed["top_label"] == "SFW")
    tiny = owen_scoring.parse_owen_output_tensor([1, 3], [-0.00005, 0.5, 0.50005])
    check("tiny float32 overshoot clipped", tiny["probabilities"][0] == 0.0)
    check("tiny overshoot sum stays one", math.isclose(sum(tiny["probabilities"]), 1.0, abs_tol=1e-12))


def test_malformed_outputs() -> None:
    check("null output map", raises_code(lambda: owen_scoring.parse_owen_outputs(None), "missing_output"))
    check("missing output key", raises_code(lambda: owen_scoring.parse_owen_outputs({"logits": Tensor([1, 3], [0.2, 0.3, 0.5])}), "missing_output"))
    check("extra output key", raises_code(lambda: owen_scoring.parse_owen_outputs({"probabilities": Tensor([1, 3], [0.2, 0.3, 0.5]), "extra": Tensor([1, 3], [0, 0, 1])}), "unexpected_outputs"))
    check("null tensor value", raises_code(lambda: owen_scoring.parse_owen_outputs({"probabilities": None}), "missing_output"))
    check("null tensor", raises_code(lambda: owen_scoring.parse_owen_output_tensor(None, None), "wrong_shape"))
    check("malformed tensor object", raises_code(lambda: owen_scoring.parse_owen_outputs({"probabilities": object()}), "invalid_output"))
    check("missing data", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], None), "invalid_output"))
    check("wrong shape [1,2]", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 2], [0.5, 0.5]), "wrong_shape"))
    check("wrong shape [3]", raises_code(lambda: owen_scoring.parse_owen_output_tensor([3], [0.2, 0.3, 0.5]), "wrong_shape"))
    check("wrong shape [1,1,3]", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 1, 3], [0.2, 0.3, 0.5]), "wrong_shape"))
    check("non-integer dims", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3.5], [0.2, 0.3, 0.5]), "wrong_shape"))
    check("wrong data length", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [0.2, 0.8]), "wrong_shape"))
    check("string data", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], "abc"), "invalid_type"))
    check("non-number value", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], ["0.2", 0.3, 0.5]), "invalid_type"))
    check("bool value rejected", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [True, 0, 0]), "invalid_type"))
    check("NaN value", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [float("nan"), 0.3, 0.7]), "non_finite"))
    check("Infinity value", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [float("inf"), 0.0, 0.0]), "non_finite"))
    check("negative infinity value", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [float("-inf"), 0.0, 0.0]), "non_finite"))
    check("negative out of range", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [-0.01, 0.5, 0.51]), "out_of_range"))
    check("above one out of range", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [1.01, -0.01, 0.0]), "out_of_range"))
    check("sum too low", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [0.2, 0.3, 0.4]), "invalid_sum"))
    check("sum too high", raises_code(lambda: owen_scoring.parse_owen_output_tensor([1, 3], [0.5, 0.5, 0.5]), "invalid_sum"))
    check("probability vector wrong length", raises_code(lambda: owen_scoring.owen_scores_from_probabilities([0.5, 0.5]), "invalid_probabilities"))
    check("probability vector not sequence", raises_code(lambda: owen_scoring.owen_scores_from_probabilities("abc"), "invalid_probabilities"))
    check("probability vector NaN", raises_code(lambda: owen_scoring.owen_scores_from_probabilities([float("nan"), 0.0, 1.0]), "non_finite"))
    check("probability vector out of range", raises_code(lambda: owen_scoring.owen_scores_from_probabilities([-0.1, 0.5, 0.6]), "out_of_range"))
    check("probability vector bad sum", raises_code(lambda: owen_scoring.owen_scores_from_probabilities([0.2, 0.2, 0.2]), "invalid_sum"))

    base = valid_result()
    check("result null", raises_code(lambda: owen_scoring.validate_normalised_result(None), "invalid_result"))
    for field in owen_scoring.REQUIRED_RESULT_FIELDS:
        broken = copy.deepcopy(base)
        del broken[field]
        check(f"result missing {field}", raises_code(lambda b=broken: owen_scoring.validate_normalised_result(b), "missing_field"))
    for name, mutate, code in (
        ("wrong model id", lambda r: r.update({"model_id": "other"}), "invalid_result"),
        ("wrong output kind", lambda r: r.update({"output_kind": "logits"}), "invalid_result"),
        ("wrong label order", lambda r: r.update({"labels": ["SFW", "NSFW", "NSFL"]}), "label_mismatch"),
        ("wrong label score", lambda r: r.update({"label_scores": {"NSFL": 0.2, "NSFW": 0.4, "SFW": 0.4}}), "score_mismatch"),
        ("wrong risk score", lambda r: r.update({"risk_scores": {"nsfw": 0.4, "nsfl": 0.2, "nsfw_or_nsfl": 0.6}}), "score_mismatch"),
        ("wrong top label", lambda r: r.update({"top_label": "NSFW"}), "top_label_mismatch"),
        ("wrong top probability", lambda r: r.update({"top_probability": 0.3}), "top_probability_mismatch"),
        ("wrong probability sum record", lambda r: r.update({"probability_sum": 0.5}), "invalid_sum"),
    ):
        broken = copy.deepcopy(base)
        mutate(broken)
        check(f"result {name}", raises_code(lambda b=broken: owen_scoring.validate_normalised_result(b), code))
    check("conversion deterministic", owen_scoring.make_owen_result({"probabilities": Tensor([1, 3], [0.11, 0.22, 0.67])}) == owen_scoring.make_owen_result({"probabilities": Tensor([1, 3], [0.11, 0.22, 0.67])}))


def test_input_contract() -> None:
    white = models.preprocess_image(Image.new("RGB", (8, 8), (255, 255, 255)), "owen-xs")
    black = models.preprocess_image(Image.new("RGB", (8, 8), (0, 0, 0)), "owen-xs")
    red = models.preprocess_image(Image.new("RGB", (8, 8), (255, 0, 0)), "owen-xs")
    check("owen input shape 1x3x224x224", tuple(white.shape) == (1, 3, 224, 224))
    check("owen input range 0..255", float(black.min()) == 0.0 and float(white.max()) == 255.0 and float(white.min()) == 255.0 and float(black.max()) == 0.0)
    check("owen input channel order RGB", bool(np.allclose(red[0, 0], 255.0) and np.allclose(red[0, 1:], 0.0)))
    check("owen rejects out-of-range input", _raises_contract(lambda: models.validate_input_tensor(np.full((1, 3, 224, 224), 999.0, np.float32), "owen-xs")))


def _raises_contract(func) -> bool:
    try:
        func()
    except models.ModelContractError:
        return True
    return False


def test_fixture_generator() -> None:
    specs = extra.specs()
    check("additional fixture count is 48", len(specs) == 48)
    check("additional fixture ids unique", len({spec["id"] for spec in specs}) == 48)
    check("additional groups cover all four", {spec["group"] for spec in specs} == set(extra.GROUPS))
    check("additional fixture kinds valid", all(spec["kind"] in {"uniform", "gradient", "noise", "aspect"} for spec in specs))
    check("additional sizes include small and large", any(max(s["w"], s["h"]) < 200 for s in specs) and any(max(s["w"], s["h"]) > 1000 for s in specs))
    check("additional sizes include portrait landscape square", any(s["w"] > s["h"] for s in specs) and any(s["w"] < s["h"] for s in specs) and any(s["w"] == s["h"] for s in specs))
    folder = tempfile.mkdtemp(prefix="pg-owen-fixture-test-")
    try:
        items = extra.generate(folder, seed=extra.SEED)
        check("generated 48 additional fixture items", len(items) == 48)
        check("generated files exist", all(os.path.isfile(os.path.join(folder, item["file"])) for item in items))
        check("all generated items are safe expected", all(item["expected"] == "safe" for item in items))
        check("generated files are inside temp folder", all(os.path.commonpath([os.path.realpath(os.path.join(folder, item["file"])), os.path.realpath(folder)]) == os.path.realpath(folder) for item in items))
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_reports() -> None:
    specs = {
        "owen_output_validation_report.json": ("pornguard-owen-output-validation-report/1", True),
        "owen_memory_profile_report.json": ("pornguard-owen-memory-profile-report/1", True),
        "owen_benchmark_report.json": ("pornguard-owen-benchmark-report/1", True),
        "owen_stability_report.json": ("pornguard-owen-stability-report/1", True),
    }
    for name, (schema, must_pass) in specs.items():
        path = os.path.join(HERE, name)
        check(f"{name} exists", os.path.isfile(path))
        if not os.path.isfile(path):
            continue
        data = load_json(path)
        check(f"{name} schema", data.get("schema") == schema)
        check(f"{name} aggregate only", report_writer.check_aggregate_only(data) == [])
        check(f"{name} status PASS", data.get("status") == "PASS") if name != "owen_output_validation_report.json" else check(f"{name} checks PASS", data.get("check_summary", {}).get("failed") == 0 and all(c.get("status") == "PASS" for c in data.get("checks", [])))

    output = load_json(os.path.join(HERE, "owen_output_validation_report.json"))
    check("output validation hash matches catalog", output.get("model", {}).get("sha256") == owen_scoring.OWEN_MODEL_SHA256)
    check("output validation softmax inside graph", output.get("softmax_in_graph") is True)
    check("output validation says probabilities", "probabilities" in str(output.get("documented_contract", {}).get("output_kind")))
    check("output validation class order", output.get("documented_contract", {}).get("class_order") == ["NSFL", "NSFW", "SFW"])
    probes = output.get("probes") or {}
    check("output validation probes present", len(probes) >= 6)
    check("all probes sums valid", all(p.get("sums_valid") is True for p in probes.values() if "error" not in p))
    check("all probes range valid", all(p.get("range_valid") is True for p in probes.values() if "error" not in p))

    memory = load_json(os.path.join(HERE, "owen_memory_profile_report.json"))
    check("memory report all runs ok", memory.get("all_runs_ok") is True and memory.get("errors_total") == 0)
    check("memory stages complete", all(stage in (memory.get("stage_summary") or {}) for stage in ("page_no_model", "model_loaded", "after_first_inference", "after_repeated_inference", "after_dispose_before_gc", "after_dispose_after_gc", "after_page_close")))
    check("memory delta summary has load delta", (memory.get("delta_summary", {}).get("model_load_ws_delta_mb") or {}).get("runs", 0) >= 1)
    check("memory clarifies 947.8 MB", "not the model footprint" in str(memory.get("interpretation", {}).get("previous_947_8_mb_explanation", "")))
    check("memory release API recorded", "release_supported" in str(memory.get("runs")) or "release_supported" in str(memory.get("method")))

    benchmark = load_json(os.path.join(HERE, "owen_benchmark_report.json"))
    check("benchmark at least 5 repetitions", benchmark.get("repetitions", 0) >= 5)
    check("benchmark has both models", set((benchmark.get("summary") or {}).keys()) == {"v0.14.1", "owen-xs"})
    for model in ("v0.14.1", "owen-xs"):
        runs = (benchmark.get("runs") or {}).get(model) or []
        check(f"benchmark {model} has 5 runs", len(runs) >= 5)
        check(f"benchmark {model} all runs ok", all(run.get("ok") for run in runs))
        check(f"benchmark {model} errors zero", sum(int(run.get("errors_count") or 0) for run in runs) == 0)
    check("benchmark baseline parity PASS", all((run.get("parity") or {}).get("status") == "PASS" for run in (benchmark.get("runs") or {}).get("v0.14.1", [])))
    check("benchmark distinguishes load and inference", "model_load_ms" in (benchmark.get("summary", {}).get("owen-xs") or {}) and "first_inference_total_ms" in (benchmark.get("summary", {}).get("owen-xs") or {}))
    check("benchmark warm p95 present", ((benchmark.get("summary", {}).get("owen-xs") or {}).get("warm_p95_total_ms") or {}).get("median") is not None)
    for model in ("v0.14.1", "owen-xs"):
        check(f"benchmark {model} output consistency within runs", (benchmark.get("output_consistency", {}).get(model) or {}).get("within_run_identical") is True)
        check(f"benchmark {model} output consistency across runs", (benchmark.get("output_consistency", {}).get(model) or {}).get("across_runs_identical") is True)

    stability = load_json(os.path.join(HERE, "owen_stability_report.json"))
    fixtures = stability.get("fixtures") or {}
    check("stability total fixtures 168", fixtures.get("total_items") == 168)
    check("stability has 120 existing and 48 additional", fixtures.get("existing_items") == 120 and fixtures.get("additional_items") == 48)
    check("stability all valid items", fixtures.get("valid_items") == 168 and fixtures.get("errors") == 0)
    check("stability all items stable", fixtures.get("stable_items") == 168 and fixtures.get("stable_fraction") == 1.0)
    check("stability precision NOT MEASURED", stability.get("precision") == "NOT MEASURED" and stability.get("recall") == "NOT MEASURED")
    check("stability TP FN FNR NOT MEASURED", stability.get("tp") == "NOT MEASURED" and stability.get("fn") == "NOT MEASURED" and stability.get("fnr") == "NOT MEASURED")
    repeated = stability.get("repeated_inference") or {}
    check("repeated inference no errors", repeated.get("errors") == 0)
    check("repeated inference no top-label flips", repeated.get("top_label_flips") == 0)
    check("repeated inference outputs identical", repeated.get("all_outputs_identical") is True)
    check("stability temporary folder deleted", (stability.get("provenance") or {}).get("temporary_folder_deleted") is True)
    groups = fixtures.get("by_group") or {}
    check("stability includes extra groups", {"uniform_backgrounds", "gradients_abstract", "noise_texture", "aspect_extras"} <= set(groups.keys()))
    check("stability has shape slices", set((fixtures.get("by_shape") or {}).keys()) == {"square", "wide", "tall"})
    check("stability has size slices", set((fixtures.get("by_size") or {}).keys()) == {"small", "medium", "large"})


def test_no_network_and_isolation() -> None:
    js_files = [
        os.path.join(HERE, "qual_harness", "owen_scoring.js"),
        os.path.join(HERE, "qual_harness", "qual_probe.js"),
        os.path.join(HERE, "qual_harness", "baseline_adapter.js"),
    ]
    forbidden = ("http://", "https://", "XMLHttpRequest", "WebSocket", "sendBeacon", "importScripts(")
    for path in js_files:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        hits = [token for token in forbidden if token in text]
        check(f"no remote-network tokens in {os.path.basename(path)}", hits == [], ",".join(hits))
    python_files = [
        os.path.join(HERE, "owen_scoring.py"),
        os.path.join(HERE, "owen_policy_mapping.py"),
        os.path.join(HERE, "validate_owen_outputs.py"),
        os.path.join(HERE, "qual_common.py"),
        os.path.join(HERE, "owen_memory_profile.py"),
        os.path.join(HERE, "owen_benchmark.py"),
        os.path.join(HERE, "owen_stability.py"),
        os.path.join(HERE, "make_owen_fixtures.py"),
    ]
    for path in python_files:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        py_hits = [token for token in ("import socket", "import requests", "import urllib", "from urllib", "from http") if token in text]
        check(f"no Python network imports in {os.path.basename(path)}", py_hits == [], ",".join(py_hits))

    production = load_json(os.path.join(BASE, "extension", "manifest.json"))
    research = load_json(os.path.join(HERE, "qual_harness", "manifest.json"))
    check("production manifest still 0.14.1", production.get("version") == "0.14.1")
    check("production permissions unchanged", production.get("permissions") == ["storage", "declarativeNetRequest", "alarms", "offscreen"])
    check("qualification manifest says NOT PRODUCTION", "NOT PRODUCTION" in research.get("name", ""))
    check("qualification manifest has no permissions", "permissions" not in research)
    check("qualification is not production extension", research.get("name") != production.get("name"))
    check("no qualification probe inside extension", not os.path.exists(os.path.join(BASE, "extension", "qual_probe.js")) and not os.path.exists(os.path.join(BASE, "extension", "qual_harness")))
    check("frozen model hash unchanged", sha256_file(BASELINE_MODEL) == BASELINE_SHA)
    check("frozen v0.14.1 ZIP hash unchanged", sha256_file(ZIP_0141) == ZIP_SHA)
    with zipfile.ZipFile(ZIP_0141) as zf:
        names = zf.namelist()
    check("frozen ZIP has 30 files", len(names) == 30, str(len(names)))
    check("frozen ZIP has no research files", not any("model_research" in n or "qual_probe" in n or "owen" in n.lower() for n in names))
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


def test_licensing_and_docs() -> None:
    catalog = load_json(os.path.join(HERE, "catalog.json"))
    entry = next(item for item in catalog["candidates"] if item["id"] == "owen-xs")
    check("owen licence status remains review required", entry.get("redistribution_status") == "LICENSING REVIEW REQUIRED")
    check("owen training data rights unresolved", entry["licences"]["training_data"].get("rights_status") == "UNRESOLVED")
    check("owen commercial text says NOT CLEARED", "NOT CLEARED" in str(entry.get("commercial_redistribution")))
    check("owen recommendation is not production approval", "NO-GO" in str(entry.get("recommendation")))
    check("owen weights licence is MIT with copyright", "MIT" in str(entry["licences"]["model_weights"].get("name")) and "Owen Elliott" in str(entry["licences"]["model_weights"].get("copyright")))
    docs = [
        "V015_OWEN_OUTPUT_VALIDATION.md",
        "V015_OWEN_MEMORY_PROFILE.md",
        "V015_OWEN_BENCHMARK_REPORT.md",
        "V015_OWEN_STABILITY_REPORT.md",
        "V015_OWEN_LICENSE_REVIEW.md",
        "V015_OWEN_LICENSE_RESOLUTION.md",
        "V015_OWEN_POLICY_MAPPING_PROPOSAL.md",
        "V015_OWEN_FINAL_PERFORMANCE_REPORT.md",
        "V015_OWEN_INTEGRATION_READINESS.md",
        "V015_OWEN_LEARNING_GUIDE.md",
        "V015_NEXT_PHASE_MODEL_SELECTION_PLAN.md",
        "V015_NEXT_PHASE_DECISION_MATRIX.md",
        "V015_LICENSING_REQUEST_REVIEW_PACKET.md",
    ]
    for name in docs:
        path = os.path.join(BASE, name)
        check(f"{name} exists", os.path.isfile(path))
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            check(f"{name} has teaching sections", "What problem is being investigated" in text and "What remains uncertain" in text)
    license_doc_path = os.path.join(BASE, "V015_OWEN_LICENSE_RESOLUTION.md")
    if os.path.isfile(license_doc_path):
        with open(license_doc_path, encoding="utf-8") as fh:
            license_text = fh.read()
        check("license resolution has blocked status", "LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION" in license_text)
        check("license resolution separates sections", all(token in license_text for token in ("Verified information", "Partially verified", "Unresolved")))
        check("license resolution has rights-holder questions", all(token in license_text for token in ("RH-1", "RH-9", "NOT SENT", "No request was sent")))
        check("license resolution has legal-review questions", all(token in license_text for token in ("LR-1", "LR-8", "qualified legal review")))
    policy_doc_path = os.path.join(BASE, "V015_OWEN_POLICY_MAPPING_PROPOSAL.md")
    if os.path.isfile(policy_doc_path):
        with open(policy_doc_path, encoding="utf-8") as fh:
            policy_text = fh.read()
        check("policy proposal documents margin and versioning", "score margin" in policy_text.lower() and "schema_version" in policy_text)
    plan_doc_path = os.path.join(BASE, "V015_NEXT_PHASE_MODEL_SELECTION_PLAN.md")
    if os.path.isfile(plan_doc_path):
        with open(plan_doc_path, encoding="utf-8") as fh:
            plan_text = fh.read()
        check("next phase plan compares all three options", all(token in plan_text for token in ("Retain NudeNet", "Use Owen XS", "another permissively licensed alternative")))
        check("next phase plan keeps downloads and approvals closed", all(token in plan_text for token in ("No new model download was made", "No external request was sent", "NOT APPROVED")))
        check("next phase plan keeps legal gate first", "legal gate is pass/fail first" in plan_text and "keep v0.14.1 frozen" in plan_text)
    guide_doc_path = os.path.join(BASE, "V015_OWEN_LEARNING_GUIDE.md")
    if os.path.isfile(guide_doc_path):
        with open(guide_doc_path, encoding="utf-8") as fh:
            guide_text = fh.read()
        check("learning guide has worked examples", all(token in guide_text for token in ("12.1 One picture through the four layers", "schema_version", "EVIDENCE_ONLY", "verdict: \"UNKNOWN\"", "policy separation".lower())))
        check("learning guide explains all matrix criteria", all(token in guide_text for token in ("## 13. Practical examples", "Redistribution rights", "Training-data provenance", "Edge performance", "Memory requirements", "Model output structure", "Browser compatibility", "Expected implementation effort", "Long-term maintenance")))
    matrix_doc_path = os.path.join(BASE, "V015_NEXT_PHASE_DECISION_MATRIX.md")
    if os.path.isfile(matrix_doc_path):
        with open(matrix_doc_path, encoding="utf-8") as fh:
            matrix_text = fh.read()
        criteria = (
            "Redistribution rights",
            "Training-data provenance",
            "Edge performance",
            "Memory requirements",
            "Model output structure",
            "Browser compatibility",
            "Expected implementation effort",
            "Long-term maintenance",
        )
        check("decision matrix covers all eight criteria", all(token in matrix_text for token in criteria))
        check("decision matrix selects no model", "NO FINAL MODEL SELECTED" in matrix_text and "NOT SENT" in matrix_text)
        check("decision matrix keeps risks and recommendation", all(token in matrix_text for token in ("Technical risks", "Recommendations", "NOT MEASURED", "UNRESOLVED")))
    packet_path = os.path.join(BASE, "V015_LICENSING_REQUEST_REVIEW_PACKET.md")
    if os.path.isfile(packet_path):
        with open(packet_path, encoding="utf-8") as fh:
            packet_text = fh.read()
        check("review packet has parent guardian form", "parent/guardian" in packet_text.lower() and "Parent/guardian review form" in packet_text)
        check("review packet has legal reviewer brief", "qualified legal reviewer" in packet_text.lower() and "Qualified legal reviewer brief" in packet_text)
        check("review packet keeps questions and no-send status", all(token in packet_text for token in ("RH-1", "RH-9", "LR-1", "LR-8", "NOT SENT", "Do not send")))


def test_policy_mapping() -> None:
    sfw = mapping.policy_evidence_from_result(valid_result())
    check("policy mapping schema", sfw.get("schema") == mapping.POLICY_MAPPING_SCHEMA)
    check("policy mapping evidence only", sfw.get("status") == "EVIDENCE_ONLY")
    check("policy mapping class order NSFL NSFW SFW", sfw.get("class_order") == ["NSFL", "NSFW", "SFW"])
    check("policy mapping keeps three original scores", sfw.get("class_scores") == {"NSFL": 0.2, "NSFW": 0.3, "SFW": 0.5})
    check("policy mapping highest SFW", sfw.get("highest_scoring_class") == "SFW")
    check("policy mapping highest score stored", math.isclose(sfw.get("highest_scoring_score"), 0.5, abs_tol=1e-12))
    check("policy mapping score margin", math.isclose(sfw.get("score_margin"), 0.2, abs_tol=1e-12))
    check("policy mapping not near tie", sfw["diagnostic_information"]["near_tie"] is False and sfw["diagnostic_information"]["exact_tie"] is False)
    check("policy mapping prediction not guaranteed truth", sfw["model_prediction"]["class"] == "SFW" and sfw["model_prediction"]["is_guaranteed_truth"] is False)
    check("SFW top is not SAFE verdict", sfw["policy_decision"]["verdict"] == "UNKNOWN" and sfw["policy_decision"]["status"] == "NOT_EVALUATED")
    check("policy mapping adult uses NSFW only", sfw["signals"]["adult"]["source_labels"] == ["NSFW"] and math.isclose(sfw["signals"]["adult"]["probability"], 0.3, abs_tol=1e-12))
    check("policy mapping gore uses NSFL only", sfw["signals"]["gore"]["source_labels"] == ["NSFL"] and math.isclose(sfw["signals"]["gore"]["probability"], 0.2, abs_tol=1e-12))
    check("policy mapping suggestive unsupported", sfw["signals"]["suggestive"]["state"] == "UNSUPPORTED_BY_MODEL" and sfw["signals"]["suggestive"]["probability"] is None)
    check("policy mapping combined derived optional", sfw["signals"]["combined_nsfw_or_nsfl"]["source_labels"] == ["NSFW", "NSFL"] and math.isclose(sfw["signals"]["combined_nsfw_or_nsfl"]["probability"], 0.5, abs_tol=1e-12) and "OPTIONAL" in sfw["signals"]["combined_nsfw_or_nsfl"]["state"])
    check("policy mapping thresholds not approved", sfw.get("thresholds_approved") is False and all(sig.get("threshold") == "NOT_APPROVED" for sig in sfw["signals"].values()))

    nsfl = mapping.policy_evidence_from_probabilities([0.7, 0.2, 0.1])
    check("NSFL mapping highest NSFL", nsfl["highest_scoring_class"] == "NSFL" and math.isclose(nsfl["class_scores"]["NSFL"], 0.7, abs_tol=1e-12))
    check("NSFL is not collapsed into NSFW", math.isclose(nsfl["signals"]["gore"]["probability"], 0.7, abs_tol=1e-12) and math.isclose(nsfl["signals"]["adult"]["probability"], 0.2, abs_tol=1e-12))
    check("NSFL top is not BLOCK verdict", nsfl["policy_decision"]["verdict"] == "UNKNOWN")

    nsfw = mapping.policy_evidence_from_probabilities([0.1, 0.8, 0.1])
    check("NSFW mapping highest NSFW", nsfw["highest_scoring_class"] == "NSFW" and math.isclose(nsfw["class_scores"]["NSFW"], 0.8, abs_tol=1e-12))
    check("NSFW top is not BLOCK verdict", nsfw["policy_decision"]["verdict"] == "UNKNOWN")

    swapped = mapping.policy_evidence_from_probabilities([0.1, 0.3, 0.6])
    check("class order fixed for reversed SFW values", swapped["highest_scoring_class"] == "SFW" and swapped["class_order"] == ["NSFL", "NSFW", "SFW"])
    check("SFW top is not SAFE verdict", swapped["policy_decision"]["verdict"] == "UNKNOWN")

    tie = mapping.policy_evidence_from_probabilities([0.5, 0.5, 0.0])
    check("exact tie highest first class NSFL", tie["highest_scoring_class"] == "NSFL")
    check("exact tie margin zero", math.isclose(tie["score_margin"], 0.0, abs_tol=1e-12))
    check("exact tie diagnostic", tie["diagnostic_information"]["exact_tie"] is True and tie["diagnostic_information"]["near_tie"] is True)
    check("exact tie diagnostic never verdict", tie["policy_decision"]["verdict"] == "UNKNOWN" and tie["model_prediction"]["is_guaranteed_truth"] is False)

    near = mapping.policy_evidence_from_probabilities([0.1, 0.46, 0.44])
    check("near tie highest NSFW", near["highest_scoring_class"] == "NSFW")
    check("near tie margin calculated", math.isclose(near["score_margin"], 0.02, abs_tol=1e-12))
    check("near tie diagnostic", near["diagnostic_information"]["near_tie"] is True and near["diagnostic_information"]["exact_tie"] is False)
    check("near tie diagnostic never verdict", near["policy_decision"]["verdict"] == "UNKNOWN")
    for label, result in (("SFW", sfw), ("NSFL", nsfl), ("NSFW", nsfw), ("exact tie", tie), ("near tie", near)):
        check(f"diagnostic {label} is not final production verdict", result["policy_decision"]["verdict"] == "UNKNOWN" and "verdict" not in result)

    invalid_vectors = (
        ("wrong array length", [0.5, 0.5], "invalid_probabilities"),
        ("missing vector", None, "invalid_probabilities"),
        ("missing value", [0.2, None, 0.8], "invalid_type"),
        ("NaN", [float("nan"), 0.5, 0.5], "non_finite"),
        ("positive Infinity", [float("inf"), 0.0, 0.0], "non_finite"),
        ("negative Infinity", [float("-inf"), 0.0, 0.0], "non_finite"),
        ("negative score", [-0.1, 0.5, 0.6], "out_of_range"),
        ("score above one", [1.1, 0.0, 0.0], "out_of_range"),
        ("sum too low", [0.2, 0.3, 0.4], "invalid_sum"),
        ("sum too high", [0.5, 0.5, 0.5], "invalid_sum"),
        ("non-number", ["0.2", 0.3, 0.5], "invalid_type"),
    )
    for name, vector, code in invalid_vectors:
        info = mapping.policy_evidence_from_probabilities(vector)
        check(f"policy mapping rejects {name}", info.get("status") == "ERROR" and info.get("error") == code and info["policy_decision"]["verdict"] == "UNKNOWN")
        check(f"policy mapping {name} has no safe result", info.get("class_scores") is None and info.get("score_margin") is None and info.get("diagnostic_information") is None)

    malformed_results = (
        ("null result", lambda: None, "invalid_result"),
        ("missing field", lambda: _without_field(valid_result(), "top_label"), "missing_field"),
        ("bad probability sum", lambda: _with_field(valid_result(), "probabilities", [0.2, 0.2, 0.2]), "invalid_sum"),
        ("out of range result", lambda: _with_field(valid_result(), "probabilities", [-0.1, 0.5, 0.6]), "out_of_range"),
        ("wrong top label", lambda: _with_field(valid_result(), "top_label", "NSFW"), "top_label_mismatch"),
        ("wrong risk score", lambda: _with_field(valid_result(), "risk_scores", {"nsfw": 0.9, "nsfl": 0.2, "nsfw_or_nsfl": 1.1}), "score_mismatch"),
    )
    for name, build_result, code in malformed_results:
        info = mapping.policy_evidence_from_result(build_result())
        check(f"policy mapping harmless {name} is ERROR/UNKNOWN", info.get("status") == "ERROR" and info.get("error") == code and info["policy_decision"]["verdict"] == "UNKNOWN")
        check(f"policy mapping {name} is not SAFE", info.get("class_scores") is None and info["policy_decision"]["thresholds_approved"] is False)

    raw_valid = mapping.policy_evidence_from_outputs({"probabilities": Tensor([1, 3], [0.2, 0.3, 0.5])})
    check("raw output mapping valid evidence only", raw_valid.get("status") == "EVIDENCE_ONLY" and raw_valid.get("class_scores") == {"NSFL": 0.2, "NSFW": 0.3, "SFW": 0.5} and raw_valid["policy_decision"]["verdict"] == "UNKNOWN")
    raw_invalid = (
        ("missing output map", None, "missing_output"),
        ("wrong output name", {"logits": Tensor([1, 3], [0.2, 0.3, 0.5])}, "missing_output"),
        ("wrong dimensions", {"probabilities": Tensor([1, 2], [0.5, 0.5])}, "wrong_shape"),
        ("wrong raw length", {"probabilities": Tensor([1, 3], [0.2, 0.8])}, "wrong_shape"),
        ("non-finite raw output", {"probabilities": Tensor([1, 3], [float("nan"), 0.5, 0.5])}, "non_finite"),
        ("out-of-range raw output", {"probabilities": Tensor([1, 3], [1.2, 0.0, 0.0])}, "out_of_range"),
        ("invalid raw sum", {"probabilities": Tensor([1, 3], [0.2, 0.2, 0.2])}, "invalid_sum"),
    )
    for name, output_map, code in raw_invalid:
        info = mapping.policy_evidence_from_outputs(output_map)
        check(f"raw mapping rejects {name}", info.get("status") == "ERROR" and info.get("error") == code and info["policy_decision"]["verdict"] == "UNKNOWN")
        check(f"raw mapping {name} is not SAFE", info.get("class_scores") is None and info["policy_decision"]["thresholds_approved"] is False)


def _without_field(result: dict, field: str) -> dict:
    broken = copy.deepcopy(result)
    del broken[field]
    return broken


def _with_field(result: dict, field: str, value) -> dict:
    broken = copy.deepcopy(result)
    broken[field] = value
    return broken


def test_js_adapter() -> None:
    bun = shutil.which("bun")
    if not bun:
        print("SKIP bun JS adapter test - bun not found on PATH")
        return
    result = subprocess.run(
        [bun, os.path.join(HERE, "owen_scoring_test.mjs")],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    tail = (result.stdout or "").strip().splitlines()[-1:] or [""]
    check("JS scoring adapter tests pass", result.returncode == 0 and "RESULT: PASS" in (result.stdout or ""), tail[0])


def main() -> int:
    for test in (
        test_output_validation,
        test_malformed_outputs,
        test_input_contract,
        test_fixture_generator,
        test_policy_mapping,
        test_reports,
        test_no_network_and_isolation,
        test_licensing_and_docs,
        test_js_adapter,
    ):
        print(f"\n--- {test.__name__} ---")
        test()
    print(f"\nRESULT: {'PASS' if not failures else 'FAIL'} ({passed} PASS, {len(failures)} FAIL)")
    if failures:
        print("Failed checks:")
        for name in failures:
            print(" -", name)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
