#!/usr/bin/env python3
"""Fail if release reports or scanner results disagree with the canonical manifest."""

import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def validate_release_evidence(root=ROOT):
    """Return a list of consistency errors for the release evidence tree."""
    here = os.path.join(root, "tools")
    errors = []

    manifest_path = os.path.join(here, "final_release_manifest.json")
    try:
        manifest = _read_json(manifest_path)
    except Exception as exc:
        return [f"final_release_manifest.json: cannot read: {exc}"]

    expected_commit = manifest.get("sourceCommit")
    expected_package_source_commit = manifest.get("packageSourceCommit", expected_commit)
    if expected_package_source_commit != expected_commit:
        errors.append("final_release_manifest.json: packageSourceCommit differs from sourceCommit")

    # Sprint 27: distinguish implementation, build, integration, security, and evidence commits.
    implementation_commit = manifest.get("implementationSourceCommit", expected_commit)
    if implementation_commit != expected_commit:
        errors.append("final_release_manifest.json: implementationSourceCommit differs from sourceCommit")

    package_build_commit = manifest.get("packageBuildCommit")
    if not isinstance(package_build_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", package_build_commit):
        errors.append("final_release_manifest.json: missing or malformed packageBuildCommit")
    elif package_build_commit != expected_commit:
        errors.append("final_release_manifest.json: package build commit was not the source commit used for the build")

    package_build_branch = manifest.get("packageBuildBranch") or manifest.get("packageBuildRef")
    if not isinstance(package_build_branch, str) or not package_build_branch.strip():
        errors.append("final_release_manifest.json: missing package build branch/ref")

    package_integration_commit = manifest.get("packageIntegrationCommit")
    if not isinstance(package_integration_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", package_integration_commit):
        errors.append("final_release_manifest.json: missing or malformed packageIntegrationCommit")

    security_scan_commit = manifest.get("securityScanCommit")
    if not isinstance(security_scan_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", security_scan_commit):
        errors.append("final_release_manifest.json: missing or malformed securityScanCommit")

    final_evidence_commit = manifest.get("finalEvidenceCommit")
    if not isinstance(final_evidence_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", final_evidence_commit):
        errors.append("final_release_manifest.json: missing or malformed finalEvidenceCommit")

    if manifest.get("packageIntegrationBranchVerified") is True:
        if package_integration_commit != expected_commit:
            errors.append("final_release_manifest.json: stale package integration branch claim")

    expected_branch = manifest.get("sourceBranch")
    integration_branch = manifest.get("packageIntegrationBranch", expected_branch)
    evidence_branch = manifest.get("evidenceBranch")
    expected_model_hash = manifest.get("model", {}).get("sha256")
    expected_model_revision = manifest.get("model", {}).get("revision")
    expected_package_hashes = {p["sha256"] for p in manifest.get("packages", [])}
    expected_sboms = {os.path.basename(s["path"]) for s in manifest.get("sboms", [])}

    # Source commit must agree with the generator.
    try:
        gen_path = os.path.join(here, "generate_sbom.py")
        gen_text = _read_text(gen_path)
        m = re.search(r'SOURCE_COMMIT\s*=\s*"([^"]+)"', gen_text)
        if not m or m.group(1) != expected_commit:
            errors.append(
                f"generate_sbom.py: source commit {m.group(1) if m else 'missing'} != {expected_commit}"
            )
    except Exception as exc:
        errors.append(f"generate_sbom.py: cannot read source commit: {exc}")

    # Security qualification result must identify the package source commit and evidence branch.
    security_path = os.path.join(here, "security_qualification_result.json")
    try:
        security = _read_json(security_path)
    except Exception as exc:
        errors.append(f"security_qualification_result.json: cannot read: {exc}")
        security = {}

    if security.get("sourceCommit") != expected_commit:
        errors.append("security_qualification_result.json: stale source commit")
    if security.get("packageSourceCommit") not in (None, expected_commit):
        errors.append("security_qualification_result.json: stale package source commit")
    if security.get("packageBuildCommit") not in (None, expected_commit):
        errors.append("security_qualification_result.json: stale package build commit")
    if security.get("packageIntegrationCommit") not in (None, package_integration_commit):
        errors.append("security_qualification_result.json: stale package integration commit")
    if "securityScanCommit" not in security:
        errors.append("security_qualification_result.json: missing securityScanCommit")
    else:
        scan_commit = security.get("securityScanCommit")
        if not isinstance(scan_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", scan_commit):
            errors.append("security_qualification_result.json: malformed securityScanCommit")
    if evidence_branch and security.get("branch") != evidence_branch:
        errors.append("security_qualification_result.json: branch does not identify evidence branch")
    if security.get("evidenceBranch") not in (None, evidence_branch):
        errors.append("security_qualification_result.json: stale evidenceBranch")
    if security.get("securityScanBranch") not in (None, security.get("branch")):
        errors.append("security_qualification_result.json: securityScanBranch does not match scan branch")
    if security.get("packageIntegrationBranch") not in (None, integration_branch):
        errors.append("security_qualification_result.json: stale package integration branch")

    # Bandit finding count and CycloneDX validation from the security result.
    bandit_findings = None
    cyclonedx_detail = ""
    for scanner in security.get("scanners", []):
        if scanner.get("name") == "bandit":
            bandit_findings = scanner.get("findings")
        if scanner.get("name") == "cyclonedx":
            cyclonedx_detail = str(scanner.get("detail", "") or scanner.get("limitations", ""))
    if "all three sboms" not in cyclonedx_detail.lower():
        for gate in security.get("gates", []):
            if gate.get("name") == "cyclonedx-schema-validation":
                cyclonedx_detail = f"{cyclonedx_detail} {gate.get('detail', '')}"
    if bandit_findings is None:
        errors.append("security_qualification_result.json: missing Bandit scanner result")
    if "all three sboms" not in cyclonedx_detail.lower():
        errors.append("security_qualification_result.json: CycloneDX does not cover all three SBOMs")

    # Qualification result must identify source commit, branch, timestamp and evidence references.
    qual_result_path = os.path.join(here, "qualification", "qualification_result.json")
    if os.path.isfile(qual_result_path):
        try:
            qual = _read_json(qual_result_path)
        except Exception as exc:
            errors.append(f"qualification/qualification_result.json: cannot read: {exc}")
            qual = {}
        if qual.get("sourceCommit") not in (None, expected_commit):
            errors.append("qualification/qualification_result.json: stale source commit")
        if qual.get("branch") not in (None, evidence_branch):
            errors.append("qualification/qualification_result.json: branch does not identify evidence branch")
        if qual.get("evidenceBranch") not in (None, evidence_branch):
            errors.append("qualification/qualification_result.json: stale evidenceBranch")
        if not qual.get("timestamp"):
            errors.append("qualification/qualification_result.json: missing timestamp")
        if qual.get("modelSha256") not in (None, expected_model_hash):
            errors.append("qualification/qualification_result.json: stale model hash")
        if not isinstance(qual.get("evidenceReferences"), list) or not qual.get("evidenceReferences"):
            errors.append("qualification/qualification_result.json: missing evidence references")
        else:
            for ref in qual.get("evidenceReferences"):
                if not os.path.isfile(os.path.join(root, ref)):
                    errors.append(f"qualification/qualification_result.json: missing evidence reference {ref}")

    # Release reports must cite package metadata, provenance, and security metadata.
    report_paths = [
        "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md",
        "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md",
    ]
    osv_entries = manifest.get("osvScans", [])
    public_osv = next((e for e in osv_entries if "public" in e.get("path", "")), {})
    model_osv = next((e for e in osv_entries if "model_backed" in e.get("path", "")), {})
    osv_phrase = (
        f"public {public_osv.get('packagesExtracted')} extracted / "
        f"{public_osv.get('packagesMeaningfullyQueried')} meaningfully queried; "
        f"model-backed {model_osv.get('packagesExtracted')} extracted / "
        f"{model_osv.get('packagesMeaningfullyQueried')} meaningfully queried"
    )

    scan_commit = security.get("securityScanCommit")
    for rel in report_paths:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            errors.append(f"{rel}: missing report")
            continue
        text = _read_text(path)

        if expected_commit not in text:
            errors.append(f"{rel}: missing source commit {expected_commit}")
        if expected_model_revision not in text:
            errors.append(f"{rel}: missing model revision {expected_model_revision}")
        if expected_model_hash not in text:
            errors.append(f"{rel}: missing model hash {expected_model_hash}")
        for total in ("27/27", "17/17"):
            if total not in text:
                errors.append(f"{rel}: missing browser total {total}")
        for sbom in expected_sboms:
            if sbom not in text:
                errors.append(f"{rel}: missing SBOM reference {sbom}")

        # Package names, hashes, sizes, and file counts.
        package_pattern = re.compile(
            r"-\s*Model-(?:free|backed)(?: package)?\s*:\s*`([^`]+)`\s*\n"
            r"\s*-\s*SHA-256:\s*`([^`]+)`\s*\n"
            r"\s*-\s*Size:\s*(\d+)\s*bytes\s*\n"
            r"\s*-\s*Files:\s*(\d+)",
            re.IGNORECASE,
        )
        matches = list(package_pattern.finditer(text))
        parsed = {}
        for match in matches:
            parsed[match.group(1).strip()] = {
                "sha256": match.group(2).strip(),
                "size": int(match.group(3)),
                "files": int(match.group(4)),
            }
        expected_packages = {p["name"]: p for p in manifest.get("packages", [])}
        if len(matches) != len(expected_packages):
            errors.append(
                f"{rel}: expected {len(expected_packages)} package entries, found {len(matches)}"
            )
        if set(parsed) != set(expected_packages):
            errors.append(f"{rel}: package names do not match manifest")
        for name, package in expected_packages.items():
            if name not in parsed:
                continue
            if parsed[name]["sha256"] != package["sha256"]:
                errors.append(f"{rel}: stale package hash for {name}")
            if parsed[name]["size"] != package["size"]:
                errors.append(f"{rel}: stale package size for {name}")
            if parsed[name]["files"] != package["fileCount"]:
                errors.append(f"{rel}: stale file count for {name}")

        # Security metadata in reports.
        if bandit_findings is not None:
            m = re.search(r"Bandit:\s*(\d+)\s+findings", text)
            if not m or int(m.group(1)) != bandit_findings:
                errors.append(f"{rel}: Bandit finding count does not match security result")
        if "all three sboms" not in text.lower():
            errors.append(f"{rel}: does not state that all three SBOMs were validated")
        if "requirements.txt" not in text:
            errors.append(f"{rel}: does not scope pip-audit to requirements.txt")
        if osv_phrase not in text:
            errors.append(f"{rel}: OSV extracted/queried counts do not match canonical evidence")
        if "OSV did not query the Hugging Face model PURL" not in text:
            errors.append(f"{rel}: missing Hugging Face OSV limitation")
        if integration_branch not in text:
            errors.append(f"{rel}: missing package integration branch")
        if evidence_branch and evidence_branch not in text:
            errors.append(f"{rel}: missing evidence branch")
        if scan_commit and scan_commit not in text:
            errors.append(f"{rel}: missing security scan commit {scan_commit}")

    # Exact-ZIP reports must use the current package hashes.
    for report_name in (
        "qual_modelbacked_edge.json",
        "qual_modelbacked_chrome.json",
        "qual_public_edge.json",
        "qual_public_chrome.json",
    ):
        path = os.path.join(here, report_name)
        if not os.path.isfile(path):
            continue
        try:
            data = _read_json(path)
        except Exception as exc:
            errors.append(f"{report_name}: cannot read: {exc}")
            continue
        if data.get("zip_sha256") not in expected_package_hashes:
            errors.append(f"{report_name}: stale package hash")

    # SBOM hashes, copy parity, source revision, and PURL provenance.
    for s in manifest.get("sboms", []):
        sbom_path = os.path.join(root, s["path"])
        if not os.path.isfile(sbom_path):
            errors.append(f"missing SBOM file {s['path']}")
            continue
        actual = hashlib.sha256(open(sbom_path, "rb").read()).hexdigest()
        if actual != s["sha256"]:
            errors.append(f"{s['path']}: hash mismatch {actual} != {s['sha256']}")
        cdx_path = sbom_path.replace(".json", ".cdx.json")
        if os.path.isfile(cdx_path):
            if open(sbom_path, "rb").read() != open(cdx_path, "rb").read():
                errors.append(f"{s['path']}: .json and .cdx.json copies differ")
        try:
            sbom = _read_json(sbom_path)
        except Exception as exc:
            errors.append(f"{s['path']}: cannot parse: {exc}")
            continue
        meta_props = sbom.get("metadata", {}).get("properties", [])
        sc_values = [p.get("value") for p in meta_props if p.get("name") == "sourceCommit"]
        if expected_commit not in sc_values:
            errors.append(f"{s['path']}: sourceCommit property missing or stale")
        meta_comp_purl = sbom.get("metadata", {}).get("component", {}).get("purl", "")
        if meta_comp_purl and "pornguard-ai" in meta_comp_purl and expected_commit not in meta_comp_purl:
            errors.append(f"{s['path']}: project PURL does not identify source revision")

    # OSV counts must agree with sbom_purl_validation.json.
    validation_path = os.path.join(here, "sbom_purl_validation.json")
    try:
        validation = _read_json(validation_path)
    except Exception as exc:
        errors.append(f"sbom_purl_validation.json: cannot read: {exc}")
        validation = {}
    for entry in osv_entries:
        vkey = "public" if "public" in entry.get("path", "") else "model-backed" if "model_backed" in entry.get("path", "") else None
        if vkey is None:
            continue
        v = validation.get(vkey, {})
        if entry.get("packagesExtracted") != v.get("osvExtractedPackageCount"):
            errors.append(f"{entry.get('path')}: packagesExtracted mismatch")
        if entry.get("packagesMeaningfullyQueried") != v.get("osvMeaningfullyQueriedCount"):
            errors.append(f"{entry.get('path')}: packagesMeaningfullyQueried mismatch")

    # Package inventories must agree with manifest package metadata.
    for p in manifest.get("packages", []):
        inv_rel = p.get("inventory")
        if not inv_rel:
            errors.append(f"{p['name']}: missing inventory reference")
            continue
        inv_path = os.path.join(root, inv_rel)
        if not os.path.isfile(inv_path):
            errors.append(f"missing inventory file {inv_rel}")
            continue
        try:
            inv = _read_json(inv_path)
        except Exception as exc:
            errors.append(f"{inv_rel}: cannot parse: {exc}")
            continue
        if inv.get("zip") and os.path.basename(inv.get("zip")) != os.path.basename(p["name"]):
            errors.append(f"{inv_rel}: inventory zip name mismatch")
        if "zip_sha256" in inv and inv.get("zip_sha256") != p["sha256"]:
            errors.append(f"{inv_rel}: inventory hash mismatch")
        if "zip_size" in inv and inv.get("zip_size") != p["size"]:
            errors.append(f"{inv_rel}: inventory size mismatch")
        if "file_count" in inv and inv.get("file_count") != p.get("fileCount"):
            errors.append(f"{inv_rel}: inventory file count mismatch")

        # Build manifest sidecar provenance (when present).
        build_manifest_rel = p.get("buildManifest")
        if build_manifest_rel:
            bm_path = os.path.join(root, build_manifest_rel)
            if os.path.isfile(bm_path):
                try:
                    bm = _read_json(bm_path)
                except Exception as exc:
                    errors.append(f"{build_manifest_rel}: cannot parse: {exc}")
                    bm = {}
                if bm.get("source_commit") not in (None, expected_commit):
                    errors.append(f"{build_manifest_rel}: stale source commit")
                if bm.get("archive_sha256") not in (None, p["sha256"]):
                    errors.append(f"{build_manifest_rel}: archive hash mismatch")
                if bm.get("archive_file_count") not in (None, p.get("fileCount")):
                    errors.append(f"{build_manifest_rel}: archive file count mismatch")
                if not bm.get("branch"):
                    errors.append(f"{build_manifest_rel}: missing build branch")

    # Actual package archives.
    for p in manifest.get("packages", []):
        path = os.path.join(root, p["name"])
        if not os.path.isfile(path):
            errors.append(f"missing package {p['name']}")
            continue
        actual_hash = hashlib.sha256(open(path, "rb").read()).hexdigest()
        actual_size = os.path.getsize(path)
        if actual_hash != p["sha256"]:
            errors.append(f"{p['name']}: package hash mismatch")
        if actual_size != p["size"]:
            errors.append(f"{p['name']}: package size mismatch")

    # Browser reports must exist and use current package hashes; all checks must pass.
    browser_reports = (
        "qual_modelbacked_edge.json",
        "qual_modelbacked_chrome.json",
        "qual_public_edge.json",
        "qual_public_chrome.json",
    )
    for report_name in browser_reports:
        path = os.path.join(here, report_name)
        if not os.path.isfile(path):
            errors.append(f"missing browser report {report_name}")
            continue
        try:
            data = _read_json(path)
        except Exception as exc:
            errors.append(f"{report_name}: cannot read: {exc}")
            continue
        if data.get("zip_sha256") not in expected_package_hashes:
            errors.append(f"{report_name}: stale package hash")
        checks = data.get("checks", [])
        if not checks or not all(c.get("ok") for c in checks):
            errors.append(f"{report_name}: report claims successful tests without passing evidence")

    return errors


def main():
    errors = validate_release_evidence(ROOT)
    if errors:
        print("CONSISTENCY FAILURES:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)
    print("release manifest consistency: OK")


if __name__ == "__main__":
    main()
