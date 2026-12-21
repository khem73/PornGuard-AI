"""Reproducible security qualification runner."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUN = os.environ.get("FREEBUFF_BUN", "bun")

GATES = []

def run_bun(script):
    path = os.path.join(ROOT, script)
    r = subprocess.run([BUN, path], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else ""

def gate(name, ok, detail="", mandatory=True):
    GATES.append({"name": name, "ok": bool(ok), "mandatory": mandatory, "detail": detail})

def main():
    started = time.time()
    ok, d = run_bun("tools/security_message_test.mjs")
    gate("message-validation", ok, d)
    ok, d = run_bun("tools/manifest_security_test.mjs")
    gate("manifest-security", ok, d)
    # privacy network check
    r = subprocess.run([sys.executable, os.path.join(HERE, "privacy_network_check.py")], capture_output=True, text=True)
    gate("privacy-network-scan", r.returncode == 0, "completed")
    # sbom
    sbom_ok = True
    for profile, inventory, out in (
        ("public", os.path.join(HERE, "public_beta_zip_inventory.json"), os.path.join(HERE, "sbom_public.json")),
        ("model-backed", os.path.join(HERE, "model_backed_zip_inventory.json"), os.path.join(HERE, "sbom_model_backed.json")),
    ):
        r = subprocess.run([sys.executable, os.path.join(HERE, "generate_sbom.py"), "--profile", profile, "--inventory", inventory, "--out", out], capture_output=True, text=True)
        sbom_ok = sbom_ok and r.returncode == 0
    gate("sbom-generation", sbom_ok, "completed")

    mandatory_failed = [g["name"] for g in GATES if g["mandatory"] and not g["ok"]]
    status = "BLOCKED_BY_SECURITY_FAILURES" if mandatory_failed else "SECURITY_QUALIFIED_FOR_FURTHER_REVIEW"

    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        commit = "unknown"

    result = {
        "repository": "khem73/PornGuard-AI",
        "branch": "feature/sprint31-security-privacy-hardening",
        "sourceCommit": commit,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "durationSeconds": round(time.time() - started, 2),
        "gates": GATES,
        "failedMandatoryGates": mandatory_failed,
        "status": status,
    }
    out = os.path.join(HERE, "security_qualification_result.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))
    sys.exit(1 if mandatory_failed else 0)

if __name__ == "__main__":
    main()
