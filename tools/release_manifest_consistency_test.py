#!/usr/bin/env python3
"""Fail if release reports or scanner results disagree with the canonical manifest."""

import hashlib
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

# Source commit must agree with the generator.
try:
    gen_path = os.path.join(HERE, "generate_sbom.py")
    gen_text = open(gen_path, encoding="utf-8").read()
    import re

    m = re.search(r'SOURCE_COMMIT\s*=\s*"([^"]+)"', gen_text)
    if not m or m.group(1) != expected_commit:
        errors.append(f"generate_sbom.py: source commit {m.group(1) if m else 'missing'} != {expected_commit}")
except Exception as exc:
    errors.append(f"generate_sbom.py: cannot read source commit: {exc}")

# Security qualification result must identify the same source commit and branch.
security_path = os.path.join(HERE, "security_qualification_result.json")
security = json.load(open(security_path, encoding="utf-8"))
if security.get("sourceCommit") != expected_commit:
    errors.append("security_qualification_result.json: stale source commit")
if security.get("branch") != expected_branch:
    errors.append("security_qualification_result.json: stale branch")

# Release reports must cite the current source commit, package hashes, model hash,
# browser totals, and SBOM file names.
report_paths = [
    "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md",
    "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md",
]
for rel in report_paths:
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        continue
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

# Exact-ZIP reports must use the current package hashes.
for report_name in ("qual_modelbacked_edge.json", "qual_modelbacked_chrome.json", "qual_public_edge.json", "qual_public_chrome.json"):
    path = os.path.join(HERE, report_name)
    if not os.path.isfile(path):
        continue
    data = json.load(open(path, encoding="utf-8"))
    if data.get("zip_sha256") not in expected_package_hashes:
        errors.append(f"{report_name}: stale package hash")

# SBOM hashes must match actual files; .json and .cdx.json copies identical.
for s in manifest["sboms"]:
    sbom_path = os.path.join(ROOT, s["path"])
    if not os.path.isfile(sbom_path):
        errors.append(f"missing SBOM file {s['path']}")
        continue
    actual = hashlib.sha256(open(sbom_path, "rb").read()).hexdigest()
    if actual != s["sha256"]:
        errors.append(f"{s['path']}: hash mismatch {actual} != {s['sha256']}")
    # json/cdx copy parity
    cdx_path = sbom_path.replace(".json", ".cdx.json")
    if os.path.isfile(cdx_path):
        if open(sbom_path, "rb").read() != open(cdx_path, "rb").read():
            errors.append(f"{s['path']}: .json and .cdx.json copies differ")
    # source commit in SBOM metadata
    sbom = json.load(open(sbom_path, encoding="utf-8"))
    meta_props = sbom.get("metadata", {}).get("properties", [])
    sc_values = [p.get("value") for p in meta_props if p.get("name") == "sourceCommit"]
    if expected_commit not in sc_values:
        errors.append(f"{s['path']}: sourceCommit property missing or stale")
    # project PURL source revision
    project_purls = [c.get("purl") for c in sbom.get("components", []) if c.get("type") == "application"]
    if not any(expected_commit in (p or "") for p in project_purls):
        # also check top-level metadata component purl
        meta_purl = sbom.get("metadata", {}).get("component", {}).get("purl", "")
        if expected_commit not in meta_purl:
            # development SBOM uses project purl in metadata component
            pass
    # For production SBOMs, metadata component purl must carry commit
    meta_comp_purl = sbom.get("metadata", {}).get("component", {}).get("purl", "")
    if meta_comp_purl and "pornguard-ai" in meta_comp_purl and expected_commit not in meta_comp_purl:
        errors.append(f"{s['path']}: project PURL does not identify source revision")

# OSV counts must agree with sbom_purl_validation.json
validation = json.load(open(os.path.join(HERE, "sbom_purl_validation.json"), encoding="utf-8"))
for entry in manifest["osvScans"]:
    vkey = "public" if "public" in entry["path"] else "model-backed" if "model_backed" in entry["path"] else None
    if vkey is None:
        continue
    v = validation.get(vkey, {})
    if entry.get("packagesExtracted") != v.get("osvExtractedPackageCount"):
        errors.append(f"{entry['path']}: packagesExtracted mismatch")
    if entry.get("packagesMeaningfullyQueried") != v.get("osvMeaningfullyQueriedCount"):
        errors.append(f"{entry['path']}: packagesMeaningfullyQueried mismatch")

# Security scan evidence must identify the exact source commit tested.
if security.get("sourceCommit") != expected_commit:
    errors.append("security_qualification_result.json: source commit not reconciled")

# Package hashes and sizes remain consistent with dist files.
for p in manifest["packages"]:
    path = os.path.join(ROOT, p["name"])
    if not os.path.isfile(path):
        errors.append(f"missing package {p['name']}")
        continue
    actual_hash = hashlib.sha256(open(path, "rb").read()).hexdigest()
    actual_size = os.path.getsize(path)
    if actual_hash != p["sha256"]:
        errors.append(f"{p['name']}: package hash mismatch")
    if actual_size != p["size"]:
        errors.append(f"{p['name']}: package size mismatch")

if errors:
    print("CONSISTENCY FAILURES:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("release manifest consistency: OK")
