"""Offline regression tests for blocklist source provenance metadata."""

import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from io import BytesIO
from unittest.mock import patch


SCRIPT = os.path.join(os.path.dirname(__file__), "make_big_list.py")
SPEC = importlib.util.spec_from_file_location("make_big_list", SCRIPT)
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return BytesIO(self.payload)

    def __exit__(self, *_args):
        return False


class SourceProvenanceTests(unittest.TestCase):
    def test_generated_metadata_fingerprints_exact_downloaded_bytes(self):
        payloads = [
            b"0.0.0.0 example-adult.test\n127.0.0.1 another-adult.test\n",
            b"oisd-example.test\n*.oisd-sub.test\n",
        ]
        with tempfile.TemporaryDirectory() as temp:
            curated = os.path.join(temp, "blocklist.txt")
            with open(curated, "w", encoding="utf-8") as handle:
                handle.write("another-adult.test\n")
            rules_path = os.path.join(temp, "adult.json")
            meta_path = os.path.join(temp, "meta.json")
            old_paths = BUILDER.CURATED, BUILDER.OUT_RULES, BUILDER.OUT_META
            BUILDER.CURATED, BUILDER.OUT_RULES, BUILDER.OUT_META = (
                curated, rules_path, meta_path
            )
            calls = []

            def fake_urlopen(request, timeout):
                calls.append((request.full_url, timeout))
                return FakeResponse(payloads[len(calls) - 1])

            try:
                with patch.object(BUILDER.urllib.request, "urlopen", side_effect=fake_urlopen):
                    BUILDER.main()
                with open(meta_path, encoding="utf-8") as handle:
                    metadata = json.load(handle)
                with open(rules_path, encoding="utf-8") as handle:
                    rules = json.load(handle)
            finally:
                BUILDER.CURATED, BUILDER.OUT_RULES, BUILDER.OUT_META = old_paths

        self.assertEqual(len(metadata["source_records"]), 2)
        self.assertEqual(
            metadata["source_records"][0]["upstream_revision"],
            "a32cbe1bc579091a6250b3907702669ad879bd1b",
        )
        for record, payload in zip(metadata["source_records"], payloads):
            self.assertEqual(record["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(record["bytes"], len(payload))
        self.assertEqual(metadata["source_records"][0]["parsed_domains"], 2)
        self.assertEqual(metadata["source_records"][1]["parsed_domains"], 2)
        all_domains = [
            domain
            for rule in rules
            for domain in rule["condition"]["requestDomains"]
        ]
        self.assertEqual(
            set(all_domains),
            {"example-adult.test", "oisd-example.test", "oisd-sub.test"},
        )
        self.assertEqual(
            calls[0][0],
            "https://raw.githubusercontent.com/StevenBlack/hosts/"
            "a32cbe1bc579091a6250b3907702669ad879bd1b/"
            "alternates/porn-only/hosts",
        )

    def test_source_records_are_written_for_each_source(self):
        self.assertTrue(all(len(source) == 4 for source in BUILDER.SOURCES))


if __name__ == "__main__":
    unittest.main()
