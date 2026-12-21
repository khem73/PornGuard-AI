#!/usr/bin/env python3
"""Fail if release reports or scanner results disagree with the canonical manifest."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

manifest_path = os.path.join(HERE, "final_release_manifest.json")
with open(manifest_path, encoding="utf-8") as fh:
    manifest = json.load(fh)

expected_commit = manifest["sourceCommit"]
expected_branch = manifest["sourceBranch"]
expected_package_hashes = {p["sha256"] for p in manifest["packages"]}
expected_model_hash = manifest["model"]["sha256"]
expected_sboms = {os.path.basename(s["path"]) for s in manifest["sboms"]}

errors = []

# Release reports must cite the current source commit, package hashes, model hash,
# browser totals, and SBOM file names.
report_paths = [
    "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md",
    "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md",
]
for rel in report_paths:
    path = os.path.join(ROOT, rel)
    text = open(path, encoding="utf-8").read()
    if expected_commit not in text:
        errors.append(f"{rel}: missing source commit {expected_commit}")
    for package_hash in expected_package_hashes:
        if package_hash not in text:
            errors.append(f"{rel}: missing package hash {package_hash}")
    if expected_model_hash not in text:
        errors.append(f"{rel}: missing model hash {expected_model_hash}")
    for total in ("27/27", "17/17"):
        if total not in text:
            errors.append(f"{rel}: missing browser total {total}")
    for sbom in expected_sboms:
        if sbom not in text:
            errors.append(f"{rel}: missing SBOM reference {sbom}")

# Security qualification result must identify the same source commit and branch.
security_path = os.path.join(HERE, "security_qualification_result.json")
security = json.load(open(security_path, encoding="utf-8"))
if security.get("sourceCommit") != expected_commit:
    errors.append("security_qualification_result.json: stale source commit")
if security.get("branch") != expected_branch:
    errors.append("security_qualification_result.json: stale branch")

# Exact-ZIP reports must use the current package hashes.
for report_name in ("qual_modelbacked_edge.json", "qual_modelbacked_chrome.json", "qual_public_edge.json", "qual_public_chrome.json"):
    path = os.path.join(HERE, report_name)
    data = json.load(open(path, encoding="utf-8"))
    if data.get("zip_sha256") not in expected_package_hashes:
        errors.append(f"{report_name}: stale package hash")

if errors:
    print("CONSISTENCY FAILURES:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("release manifest consistency: OK")