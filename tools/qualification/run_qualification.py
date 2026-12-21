"""Reproducible release qualification runner for PornGuard AI."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import hashlib
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUN = os.environ.get("FREEBUFF_BUN", "bun")
PYTHON = sys.executable

GATES = []


def run_py(script):
    path = os.path.join(HERE, script)
    r = subprocess.run([PYTHON, path], capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def run_bun(script):
    path = os.path.join(ROOT, script)
    r = subprocess.run([BUN, path], capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def gate(name, ok, detail="", mandatory=True):
    GATES.append({"name": name, "ok": bool(ok), "mandatory": mandatory, "detail": detail})


def main():
    started = time.time()

    # 1. Model contract
    ok, out = run_py("model_contract_test.py")
    gate("model-contract", ok, out.strip().splitlines()[-1] if out.strip() else "")

    # 2. Robustness
    ok, out = run_py("robustness_test.py")
    gate("malformed-input", ok, out.strip().splitlines()[-1] if out.strip() else "")

    # 3. Corpus validation
    corpus_results = os.path.join(HERE, "corpus", "results.json")
    corpus_ok = False
    corpus_detail = "results.json missing"
    if os.path.exists(corpus_results):
        with open(corpus_results, encoding="utf-8") as f:
            data = json.load(f)
        total = data.get("count", 0)
        valid = sum(1 for r in data.get("results", []) if r.get("outputValid"))
        corpus_ok = total >= 150 and valid == total
        corpus_detail = f"valid={valid}/{total}"
    gate("harmless-corpus", corpus_ok, corpus_detail)

    # 4. Threshold/policy
    ok, out = run_bun("tools/qualification/threshold_policy_test.mjs")
    gate("threshold-policy", ok, out.strip().splitlines()[-1] if out.strip() else "")

    # 5. Context fusion
    ok, out = run_bun("tools/context_fusion_test.mjs")
    gate("context-fusion", ok, out.strip().splitlines()[-1] if out.strip() else "")

    # 6. Browser smoke reports (optional gates)
    for browser in ("edge", "chrome"):
        if browser == "edge":
            candidates = ["browser_smoke_report.json", "browser_smoke_edge_report.json"]
        else:
            candidates = [f"browser_smoke_{browser}_report.json", "browser_smoke_chrome_report.json"]
        report_path = None
        for c in candidates:
            p = os.path.join(ROOT, "tools", c)
            if os.path.exists(p):
                report_path = p
                break
        if report_path is None:
            report_path = os.path.join(ROOT, "tools", candidates[0])
        if os.path.exists(report_path):
            with open(report_path, encoding="utf-8") as f:
                rep = json.load(f)
            checks = rep.get("checks", [])
            all_ok = len(checks) > 0 and all(c.get("ok") for c in checks)
            gate(f"browser-smoke-{browser}", all_ok, f"{sum(c.get('ok') for c in checks)}/{len(checks)}", mandatory=False)
        else:
            gate(f"browser-smoke-{browser}", False, "report missing", mandatory=False)

    # Determine status
    mandatory_failed = [g["name"] for g in GATES if g["mandatory"] and not g["ok"]]
    if mandatory_failed:
        status = "BLOCKED_BY_TECHNICAL_FAILURES"
    else:
        status = "QUALIFIED_FOR_FURTHER_BROWSER_TESTING"

    # Manifest hash
    manifest_path = os.path.join(HERE, "corpus", "manifest.json")
    manifest_hash = None
    if os.path.exists(manifest_path):
        with open(manifest_path, "rb") as f:
            manifest_hash = hashlib.sha256(f.read()).hexdigest()

    # Source commit
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        commit = "unknown"

    qualification = {
        "repository": "khem73/PornGuard-AI",
        "branch": "feature/sprint30-model-qualification",
        "sourceCommit": commit,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "durationSeconds": round(time.time() - started, 2),
        "model": "notsosafety-nano",
        "modelVersion": "v0.10-preview",
        "modelSha256": "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675",
        "corpusManifestHash": manifest_hash,
        "corpusCount": 360,
        "gates": GATES,
        "failedMandatoryGates": mandatory_failed,
        "status": status,
    }

    out_path = os.path.join(HERE, "qualification_result.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qualification, f, indent=2)
    print(json.dumps(qualification, indent=2))

    if mandatory_failed:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
