#!/usr/bin/env python3
"""PornGuard AI V020 validation runner.

Runs the required local checks in order and exits non-zero if any required
check fails. Network-dependent tests are not run.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARDIAN = ROOT

def tool(name):
    return shutil.which(name)

def run(label, cmd, cwd=GUARDIAN, required=True):
    print(f"\n=== {label} ===")
    print(" ".join(cmd))
    try:
        r = subprocess.run(cmd, cwd=cwd)
        code = r.returncode
    except FileNotFoundError as e:
        code = 127
        print(f"tool not found: {e}")
    status = "PASS" if code == 0 else ("SKIP" if not required else "FAIL")
    print(f"{status} (exit {code})")
    return code

def main():
    bun = tool("bun") or os.environ.get("FREEBUFF_BUN")
    python = tool("python") or tool("python3")
    failures = 0

    # Tool availability
    print("Tool availability:")
    print(f"  bun: {bun or 'MISSING'}")
    print(f"  python: {python or 'MISSING'}")
    edge = tool("msedge") or tool("edge")
    print(f"  edge: {edge or 'not on PATH (browser tests may skip)'}")

    if not bun:
        print("bun is required; set FREEBUFF_BUN")
        return 2
    if not python:
        print("python is required")
        return 2

    # Bun tests
    if run("Bun unit tests", [bun, "test"]) != 0:
        failures += 1
    for f in ["tools/v020_backup_restore.mjs", "tools/v020_diagnostic_privacy.mjs",
              "tools/domains_keywords_test.mjs", "tools/rules_test.mjs",
              "tools/custom_keywords_test.mjs", "tools/backup_custom_keywords_test.mjs",
              "tools/keyword_consistency_test.mjs", "tools/content_test.mjs",
              "tools/diagnostics_build_type_test.mjs", "tools/shorts_settings_test.mjs",
              "tools/activity_ai_status_test.mjs", "tools/model_free_bg_test.mjs",
              "tools/policy_test.mjs",
              "tools/v022_mock_provider_test.mjs",
              "tools/v024_golden_parity_test.mjs",
              "tools/v024_evidence_test.mjs",
              "tools/v025_evidence_schema_test.mjs",
              "tools/v025_golden_parity_test.mjs",
              "tools/v025_provider_conformance_test.mjs",
              "tools/v025_multi_model_adapter_test.mjs",
              "tools/v025_pipeline_test.mjs",
              "tools/v025_cache_test.mjs",
              "tools/v025_security_test.mjs",
              "tools/v026_provider_factory_test.mjs",
              "tools/v026_provider_conformance_test.mjs",
              "tools/v026_adapter_gate_test.mjs",
              "tools/v026_cache_provider_change_test.mjs",
              "tools/v026_provider_lifecycle_test.mjs",
              "tools/v026_security_test.mjs",
                            "tools/v027_timeout_recovery_test.mjs", "tools/v027_privacy_test.mjs",
              "tools/v028_page_text_test.mjs",
              "tools/v031_hardening_unit_test.mjs"]:
        if run(f"Bun {f}", [bun, f]) != 0:
            failures += 1

    # Python research tests
    if run("Python research tests", [python, "tools/model_research/tests.py"]) != 0:
        failures += 1

    # Model-free build validation
    if run("Model-free build tests", [python, "tools/model_free_build_test.py"]) != 0:
        failures += 1
    if run("Build required files tests", [python, "tools/build_required_files_test.py"]) != 0:
        failures += 1
    if run("Licensing build gate tests", [python, "tools/licensing_build_gate_test.py"]) != 0:
        failures += 1
    if run("V026 build boundary tests", [python, "tools/v026_build_boundary_test.py"]) != 0:
        failures += 1

    # Browser tests (require Edge)
    for f in ["tools/browser_status_test.py", "tools/browser_content_test.py",
              "tools/browser_lifecycle_test.py", "tools/browser_smoke.py",
              "tools/browser_model_free_test.py", "tools/browser_provider_pipeline_test.py",
              "tools/browser_timeout_recovery_test.py",
              "tools/browser_real_nudenet_pipeline_test.py",
              "tools/browser_page_text_test.py", "tools/browser_fallback_test.py",
              "tools/browser_keyword_acceptance_test.py",
              "tools/browser_shorts_acceptance_test.py",
                            "tools/browser_ai_acceptance_test.py", "tools/browser_website_acceptance_test.py",
              "tools/browser_hardening_acceptance_test.py"]:
        code = run(f"Browser {f}", [python, f])
        if code != 0:
            failures += 1

    print("\n=== SUMMARY ===")
    if failures:
        print(f"{failures} required check(s) failed")
        return 1
    print("All required checks passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())