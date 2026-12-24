"""Adversarial checks that the public build excludes uncleared third-party feeds."""

import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("pornguard_build", ROOT / "build.py")
BUILD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILD)


class PublicBlocklistRightsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        temp_root = Path(self.temp.name)
        self.source_ext = temp_root / "source-extension"
        shutil.copytree(ROOT / "extension", self.source_ext)
        BUILD.BASE = str(temp_root)
        BUILD.EXT = str(self.source_ext)
        BUILD.STAGING_ROOT = str(temp_root / "dist" / "staging")

    def test_public_stage_excludes_third_party_feeds_and_rules(self):
        self.assertEqual(BUILD.prepare_stage("public"), 0)
        staged = Path(BUILD.stage_ext("public"))
        self.assertFalse((staged / "rules" / "adult.json").exists())
        self.assertFalse((staged / "third_party_licenses" / "StevenBlack-hosts-license.txt").exists())
        self.assertFalse((staged / "third_party_licenses" / "oisd-LICENSE.txt").exists())

        metadata = json.loads((staged / "blocklist-meta.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["count"], 0)
        self.assertEqual(metadata["rules"], 0)
        self.assertEqual(metadata["sources"], [])
        self.assertEqual(metadata["source_records"], [])

        manifest = json.loads((staged / "manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("declarative_net_request", manifest)

        notices = (staged / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("stevenblack", notices)
        self.assertNotIn("oisd", notices)
        self.assertIn("project-maintained curated domain list", notices)

    def test_project_curated_list_remains_in_public_stage(self):
        self.assertEqual(BUILD.prepare_stage("public"), 0)
        staged = Path(BUILD.stage_ext("public"))
        self.assertTrue((staged / "blocklist.txt").is_file())
        self.assertGreater(BUILD.count_domains(str(staged / "blocklist.txt")), 50)


if __name__ == "__main__":
    unittest.main()
