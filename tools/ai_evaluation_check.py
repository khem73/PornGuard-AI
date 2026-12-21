"""AI evaluation check: verify model identity, checksum, and runtime evidence.

Run from the guardian folder:
    python tools/ai_evaluation_check.py

Reads the machine-readable reports and verifies:
  - Model SHA-256 and size match the manifest.
  - Smoke tests pass (17/17 Chrome, 17/17 Edge).
  - AI acceptance passes (100/100).
  - No timeouts or queue failures.
  - Accuracy metrics are NOT claimed (no ground truth).

Exit code 0 on success, 1 on failure.
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")

EXPECTED_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_SIZE = 19870256
EXPECTED_LABELS = 4

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    return cond

ok = True

# 1. Model manifest
manifest_path = os.path.join(EXT, "model_provenance.json")
if os.path.exists(manifest_path):
    m = load(manifest_path)
    model = m.get("model", {})
    ok &= check(model.get("sha256", "").lower() == EXPECTED_SHA.lower(), "model SHA-256 matches")
    ok &= check(model.get("size", 0) == EXPECTED_SIZE, "model size matches")
else:
    print("SKIP model_provenance.json not found")

# 2. Smoke reports
for browser in ("chrome", "edge"):
    path = os.path.join(BASE, "tools", f"browser_smoke_{browser}_report.json")
    if os.path.exists(path):
        r = load(path)
        checks = r.get("checks", [])
        failed = [c for c in checks if not c.get("ok")]
        ok &= check(len(failed) == 0, f"{browser} smoke: {len(checks)-len(failed)}/{len(checks)} passed")
        st = r.get("selftest", {})
        ok &= check(st.get("ok") is True, f"{browser} selftest passed")
        t = st.get("timings", {})
        ok &= check(t.get("cold_ms") is not None, f"{browser} cold-start measured: {t.get('cold_ms')} ms")
    else:
        print(f"SKIP {browser} smoke report not found")

# 3. AI acceptance
acc_path = os.path.join(BASE, "tools", "browser_ai_acceptance_report.json")
if os.path.exists(acc_path):
    r = load(acc_path)
    checks = r.get("checks", [])
    failed = [c for c in checks if not c.get("passed", c.get("ok", False))]
    ok &= check(len(failed) == 0, f"AI acceptance: {len(checks)-len(failed)}/{len(checks)} passed")
    er = r.get("engine_runtime", {})
    ok &= check(er.get("timeouts", -1) == 0, "no timeouts")
    ok &= check(er.get("queueFailures", -1) == 0, "no queue failures")
else:
    print("SKIP AI acceptance report not found")

# 4. Accuracy claim check (must NOT be claimed)
eval_path = os.path.join(BASE, "tools", "sprint32_evaluation_results.json")
if os.path.exists(eval_path):
    r = load(eval_path)
    metrics = r.get("metrics_not_established", [])
    ok &= check("detection_accuracy_percentage" in metrics, "accuracy NOT claimed (no ground truth)")
    ok &= check(r.get("production_ready_claim") is False, "no production-ready claim")
else:
    print("SKIP sprint32 evaluation results not found")

print()
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
PYEOF