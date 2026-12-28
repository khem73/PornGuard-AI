#!/usr/bin/env python3
"""Tests for the fail-closed model redistribution gate.

Run from the repository root:
    python tools/licensing_build_gate_test.py

Synthetic evidence in this test verifies the gate's mechanics only. It is NOT
real licensing evidence and must never be used to approve the NudeNet model.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_PATH = os.path.join(ROOT, "build.py")


def load_build():
    spec = importlib.util.spec_from_file_location("pornguard_licensing_build", BUILD_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    build = load_build()
    failures: list[str] = []
    passed = 0

    def check(label: str, condition: bool) -> None:
        nonlocal passed
        if condition:
            passed += 1
            print(f"PASS {label}")
        else:
            failures.append(label)
            print(f"FAIL {label}")

    # The committed policy must deny public redistribution by default.
    original_policy = build.LICENSING_POLICY_PATH
    original_approval = build.MODEL_APPROVAL_PATH
    original_ext = build.EXT
    with open(original_policy, encoding="utf-8") as fh:
        committed_policy = json.load(fh)
    check(
        "committed NudeNet policy is unresolved and blocks public redistribution",
        committed_policy["model"]["license_status"] == "unresolved"
        and committed_policy["model"]["public_redistribution_allowed"] is False,
    )
    check(
        "public full-AI approval is rejected by default",
        bool(build.model_redistribution_approval_errors()),
    )

    temp = tempfile.mkdtemp(prefix="pornguard-licence-gate-")
    try:
        build.BASE = temp
        build.EXT = os.path.join(temp, "extension")
        build.LICENSING_POLICY_PATH = os.path.join(temp, "licensing_policy.json")
        build.MODEL_APPROVAL_PATH = os.path.join(temp, "MODEL_REDISTRIBUTION_APPROVAL.json")

        policy = {
            "model": {
                "license_status": "cleared",
                "public_redistribution_allowed": True,
                "sha256": build.MODEL_SHA256,
                "spdx": "MIT",
                "training_data_rights_status": "cleared",
            }
        }
        with open(build.LICENSING_POLICY_PATH, "w", encoding="utf-8") as fh:
            json.dump(policy, fh)

        licence_dir = os.path.join(temp, "extension", "third_party_licenses")
        os.makedirs(licence_dir, exist_ok=True)
        evidence = {
            "extension/third_party_licenses/license.txt": "SYNTHETIC TEST LICENCE — NOT A REAL LICENCE",
            "permission.txt": "SYNTHETIC TEST PERMISSION — NOT A RIGHTS-HOLDER GRANT",
            "legal-review.txt": "SYNTHETIC TEST REVIEW — NOT LEGAL ADVICE OR A LEGAL OPINION",
        }
        for name, text in evidence.items():
            path = os.path.join(temp, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)

        approval = {
            "status": "approved",
            "artifact_sha256": build.MODEL_SHA256,
            "written_redistribution_permission": True,
            "qualified_legal_review": True,
            "training_data_rights_cleared": True,
            "license_spdx": "MIT",
            "rights_holder": "Synthetic test rights holder",
            "grantor": "Synthetic test grantor",
            "evidence_reference": "synthetic-test-only",
            "reviewer": "Synthetic test reviewer",
            "review_date": "2099-01-01",
            "permission_scope": ["public_redistribution"],
            "license_text_path": "extension/third_party_licenses/license.txt",
            "permission_evidence_path": "permission.txt",
            "legal_review_evidence_path": "legal-review.txt",
        }
        approval["license_text_sha256"] = digest(os.path.join(temp, "extension", "third_party_licenses", "license.txt"))
        approval["permission_evidence_sha256"] = digest(os.path.join(temp, "permission.txt"))
        approval["legal_review_evidence_sha256"] = digest(os.path.join(temp, "legal-review.txt"))
        with open(build.MODEL_APPROVAL_PATH, "w", encoding="utf-8") as fh:
            json.dump(approval, fh)

        check(
            "structurally complete synthetic approval passes the mechanics test",
            build.model_redistribution_approval_errors() == [],
        )

        approval["license_spdx"] = "Apache-2.0"
        with open(build.MODEL_APPROVAL_PATH, "w", encoding="utf-8") as fh:
            json.dump(approval, fh)
        check(
            "approval with SPDX mismatch is rejected",
            any("SPDX licence" in item for item in build.model_redistribution_approval_errors()),
        )

        approval["license_spdx"] = "MIT"
        approval["training_data_rights_cleared"] = False
        with open(build.MODEL_APPROVAL_PATH, "w", encoding="utf-8") as fh:
            json.dump(approval, fh)
        check(
            "approval with unresolved training-data rights is rejected",
            any("training-data rights" in item for item in build.model_redistribution_approval_errors()),
        )

        approval["training_data_rights_cleared"] = True
        approval["artifact_sha256"] = "0" * 64
        with open(build.MODEL_APPROVAL_PATH, "w", encoding="utf-8") as fh:
            json.dump(approval, fh)
        check(
            "approval for a different model hash is rejected",
            any("artifact_sha256" in item for item in build.model_redistribution_approval_errors()),
        )

        approval["artifact_sha256"] = build.MODEL_SHA256
        with open(os.path.join(temp, "permission.txt"), "a", encoding="utf-8") as fh:
            fh.write("tampered")
        with open(build.MODEL_APPROVAL_PATH, "w", encoding="utf-8") as fh:
            json.dump(approval, fh)
        check(
            "modified permission evidence is rejected by SHA-256 check",
            any("permission evidence SHA-256" in item for item in build.model_redistribution_approval_errors()),
        )

        nested = os.path.join(temp, "staging", "copy", "models")
        os.makedirs(nested, exist_ok=True)
        with open(os.path.join(nested, "hidden.onnx"), "wb") as fh:
            fh.write(b"fake model marker")
        found = build.find_forbidden_model_assets(os.path.join(temp, "staging"))
        check("nested model directories are detected", bool(found))

        runtime = os.path.join(temp, "staging", "copy", "nested", "engine.js")
        os.makedirs(os.path.dirname(runtime), exist_ok=True)
        with open(runtime, "w", encoding="utf-8") as fh:
            fh.write("// fake runtime marker")
        found = build.find_forbidden_model_assets(os.path.join(temp, "staging"))
        check("nested model-specific runtime files are detected", any("engine.js" in x for x in found))

        # Exercise the real model-free candidate builder against the checked-out
        # extension tree. This proves packaging excludes the model/runtime while
        # retaining the data notices needed by the candidate.
        build.EXT = original_ext
        candidate_dir = os.path.join(temp, "candidate")
        candidate_zip = os.path.join(temp, "candidate.zip")
        result = build.cmd_model_free_candidate(
            type("Args", (), {"out": candidate_dir, "zip_out": candidate_zip})()
        )
        check("model-free candidate builder completes", result == 0 and os.path.isfile(candidate_zip))
        if os.path.isfile(candidate_zip):
            with zipfile.ZipFile(candidate_zip) as archive:
                names = set(archive.namelist())
            check("candidate ZIP has no ONNX weights", not any(n.lower().endswith(".onnx") for n in names))
            check("candidate ZIP has no WASM or vendor runtime", not any(
                n.lower().endswith((".wasm", ".mjs")) or "/vendor/" in ("/" + n.lower())
                for n in names
            ))
            check("candidate ZIP retains project and third-party notices", all(
                name in names for name in (
                    "LICENSE",
                    "THIRD_PARTY_NOTICES.md",
                    "third_party_licenses/StevenBlack-hosts-license.txt",
                    "third_party_licenses/oisd-LICENSE.txt",
                    "third_party_licenses/public_suffix_list-LICENSE.txt",
                )
            ))
    finally:
        build.LICENSING_POLICY_PATH = original_policy
        build.MODEL_APPROVAL_PATH = original_approval
        build.EXT = original_ext
        build.BASE = ROOT
        shutil.rmtree(temp, ignore_errors=True)

    print(f"\nLicensing build gate: {passed} passed, {len(failures)} failed")
    for item in failures:
        print(" -", item)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
