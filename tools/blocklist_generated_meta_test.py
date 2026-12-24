"""Checks the live blocklist files generated in CI before packaging."""

import json
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GeneratedBlocklistMetadataTests(unittest.TestCase):
    def test_metadata_records_both_exact_source_snapshots(self):
        metadata = json.loads((ROOT / "extension/blocklist-meta.json").read_text(encoding="utf-8"))
        records = metadata.get("source_records")
        self.assertIsInstance(records, list)
        self.assertEqual(len(records), 2)
        for record in records:
            self.assertRegex(record.get("sha256", ""), r"^[0-9a-f]{64}$")
            self.assertGreater(record.get("bytes", 0), 0)
            self.assertGreater(record.get("parsed_domains", 0), 0)
            self.assertTrue(record.get("url"))
        self.assertEqual(
            records[0].get("upstream_revision"),
            "a32cbe1bc579091a6250b3907702669ad879bd1b",
        )
        self.assertIsNone(records[1].get("upstream_revision"))

    def test_metadata_counts_match_generated_rules(self):
        metadata = json.loads((ROOT / "extension/blocklist-meta.json").read_text(encoding="utf-8"))
        rules = json.loads((ROOT / "extension/rules/adult.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["rules"], len(rules))
        self.assertEqual(
            metadata["count"],
            sum(len(rule["condition"]["requestDomains"]) for rule in rules),
        )
        self.assertGreater(metadata["count"], 0)


if __name__ == "__main__":
    unittest.main()
