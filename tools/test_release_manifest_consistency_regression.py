"""Negative regression tests for release evidence consistency validation."""

import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
import sys

sys.path.insert(0, str(TOOLS))

from release_manifest_consistency_test import validate_release_evidence


REQUIRED_FILES = [
    "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md",
    "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md",
    "tools/final_release_manifest.json",
    "tools/security_qualification_result.json",
    "tools/qualification/qualification_result.json",
    "tools/qualification/model_contract_report.json",
    "tools/sbom_purl_validation.json",
    "tools/public_beta_zip_inventory.json",
    "tools/model_backed_zip_inventory.json",
    "tools/generate_sbom.py",
    "tools/sbom_public.json",
    "tools/sbom_model_backed.json",
    "tools/sbom_development.json",
    "tools/sbom_public.cdx.json",
    "tools/sbom_model_backed.cdx.json",
    "tools/sbom_development.cdx.json",
    "tools/osv_sbom_scan_public.json",
    "tools/osv_sbom_scan_model_backed.json",
]


def make_fixture(root):
    fixture = Path(root) / "project"
    fixture.mkdir()
    for rel in REQUIRED_FILES:
        src = ROOT / rel
        dst = fixture / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    dist = fixture / "dist"
    dist.mkdir(exist_ok=True)
    for archive in (ROOT / "dist").glob("pornguard-ai-0.14.1-*.zip"):
        shutil.copy2(archive, dist / archive.name)
    for bm in (ROOT / "dist").glob("pornguard-ai-0.14.1-*-build-manifest.json"):
        shutil.copy2(bm, dist / bm.name)
    for report in (ROOT / "tools").glob("qual_*.json"):
        shutil.copy2(report, fixture / "tools" / report.name)
    return fixture


class ReleaseEvidenceRegressionTests(unittest.TestCase):
    def make(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        return make_fixture(tmp)

    def test_unmodified_fixture_passes(self):
        fixture = self.make()
        self.assertEqual(validate_release_evidence(str(fixture)), [])

    def test_changed_package_size_fails(self):
        fixture = self.make()
        report = fixture / "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace("Size: 5352569 bytes", "Size: 5352570 bytes", 1)
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("stale package size" in error for error in errors))

    def test_changed_package_hash_fails(self):
        fixture = self.make()
        report = fixture / "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace(
            "0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c",
            "1a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c",
            1,
        )
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("stale package hash" in error or "missing package hash" in error for error in errors))

    def test_old_bandit_count_fails(self):
        fixture = self.make()
        report = fixture / "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace("Bandit: 421 findings", "Bandit: 420 findings", 1)
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("Bandit finding count" in error for error in errors))

    def test_two_sboms_claim_fails(self):
        fixture = self.make()
        report = fixture / "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace("all three SBOMs", "both SBOMs", 1)
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("all three SBOMs" in error for error in errors))

    def test_stale_source_commit_fails(self):
        fixture = self.make()
        report = fixture / "FINAL_PRODUCTION_QUALIFICATION_HARDENING_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace(
            "94cd1919de4befc07544f425fe20cd240280bc00",
            "8560619ce5eaf3ff3ff5c0a2f4cb225d714e34ca",
            1,
        )
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("missing source commit" in error for error in errors))

    def test_osv_count_mismatch_fails(self):
        fixture = self.make()
        report = fixture / "MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md"
        text = report.read_text(encoding="utf-8")
        text = text.replace(
            "public 3 extracted / 1 meaningfully queried; model-backed 4 extracted / 2 meaningfully queried",
            "public 3 extracted / 1 meaningfully queried; model-backed 4 extracted / 3 meaningfully queried",
            1,
        )
        report.write_text(text, encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("OSV extracted/queried counts" in error for error in errors))

    def test_package_build_commit_mismatch_fails(self):
        fixture = self.make()
        manifest_path = fixture / "tools" / "final_release_manifest.json"
        import json
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        data["packageBuildCommit"] = "1" + data["packageBuildCommit"][1:]
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("package build commit" in e for e in errors))

    def test_stale_integration_branch_verified_fails(self):
        fixture = self.make()
        manifest_path = fixture / "tools" / "final_release_manifest.json"
        import json
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        data["packageIntegrationBranchVerified"] = True
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("stale package integration branch claim" in e for e in errors))

    def test_inventory_hash_mismatch_fails(self):
        fixture = self.make()
        inv_path = fixture / "tools" / "public_beta_zip_inventory.json"
        import json
        data = json.loads(inv_path.read_text(encoding="utf-8"))
        data["zip_sha256"] = "1" + data["zip_sha256"][1:]
        inv_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("inventory hash mismatch" in e for e in errors))

    def test_browser_report_different_hash_fails(self):
        fixture = self.make()
        report_path = fixture / "tools" / "qual_public_chrome.json"
        import json
        data = json.loads(report_path.read_text(encoding="utf-8"))
        data["zip_sha256"] = "1" + data["zip_sha256"][1:]
        report_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("stale package hash" in e for e in errors))

    def test_browser_report_failing_check_fails(self):
        fixture = self.make()
        report_path = fixture / "tools" / "qual_public_chrome.json"
        import json
        data = json.loads(report_path.read_text(encoding="utf-8"))
        if data.get("checks"):
            data["checks"][0]["ok"] = False
        report_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("without passing evidence" in e for e in errors))

    def test_missing_build_provenance_fails(self):
        fixture = self.make()
        manifest_path = fixture / "tools" / "final_release_manifest.json"
        import json
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        del data["packageBuildCommit"]
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        errors = validate_release_evidence(str(fixture))
        self.assertTrue(any("packageBuildCommit" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
