"""Packaging gate tests for the first-party model's evaluated-artifact boundary."""
from __future__ import annotations

import contextlib
import hashlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402


MODEL_BYTES = b"synthetic-test-model-bytes"


def write_fixture(root: str, provider: str, status: str = "not-trained",
                  sha256: str = "", size: int = 0, model_file: str = "models/pornguard-first-party-cnn.onnx") -> str:
    ext = Path(root) / "extension"
    ext.mkdir(parents=True, exist_ok=True)
    (ext / "ai_config.js").write_text(
        f'export const AI_CONFIG = {{ provider: "{provider}", model: "{provider}" }};\n',
        encoding="utf-8",
    )
    (ext / "first_party_model_manifest.js").write_text(
        "\n".join([
            f'export const FIRST_PARTY_MODEL_FILE = "{model_file}";',
            f'export const FIRST_PARTY_EXPECTED_SHA256 = "{sha256}";',
            f'export const FIRST_PARTY_EXPECTED_SIZE = {size};',
            f'export const FIRST_PARTY_ARTIFACT_STATUS = "{status}";',
        ]) + "\n",
        encoding="utf-8",
    )
    return str(ext)


class FirstPartyReleaseGateTests(unittest.TestCase):
    def test_prepare_stage_invokes_gate_before_creating_staging_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            extension = Path(tmp) / "extension"
            extension.mkdir()
            dist = Path(tmp) / "dist"
            with patch.object(build, "EXT", str(extension)), patch.object(build, "DIST", str(dist)):
                with patch.object(build, "validate_first_party_build_gate", side_effect=ValueError("sentinel-gate-rejection")) as gate:
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        result = build.prepare_stage("model-backed")
                self.assertEqual(result, 1)
                gate.assert_called_once_with(str(extension))
                self.assertIn("sentinel-gate-rejection", output.getvalue())
                self.assertFalse((dist / "staging" / "model-backed").exists())

    def test_non_first_party_active_provider_does_not_require_first_party_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext = write_fixture(tmp, "notsosafety-nano-experimental")
            build.validate_first_party_build_gate(ext)

    def test_active_untrained_provider_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext = write_fixture(tmp, "pornguard-first-party-cnn")
            with self.assertRaisesRegex(ValueError, "artifact-not-evaluated"):
                build.validate_first_party_build_gate(ext)

    def test_active_evaluated_provider_requires_exact_pinned_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            sha = hashlib.sha256(MODEL_BYTES).hexdigest()
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", sha, len(MODEL_BYTES))
            model = Path(ext) / "models" / "pornguard-first-party-cnn.onnx"
            model.parent.mkdir(parents=True)
            model.write_bytes(MODEL_BYTES)
            build.validate_first_party_build_gate(ext)

    def test_active_provider_rejects_missing_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            sha = hashlib.sha256(MODEL_BYTES).hexdigest()
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", sha, len(MODEL_BYTES))
            with self.assertRaisesRegex(ValueError, "artifact-missing"):
                build.validate_first_party_build_gate(ext)

    def test_active_provider_rejects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", "0" * 64, len(MODEL_BYTES))
            model = Path(ext) / "models" / "pornguard-first-party-cnn.onnx"
            model.parent.mkdir(parents=True)
            model.write_bytes(MODEL_BYTES)
            with self.assertRaisesRegex(ValueError, "sha-mismatch"):
                build.validate_first_party_build_gate(ext)

    def test_active_provider_rejects_size_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            sha = hashlib.sha256(MODEL_BYTES).hexdigest()
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", sha, len(MODEL_BYTES) + 1)
            model = Path(ext) / "models" / "pornguard-first-party-cnn.onnx"
            model.parent.mkdir(parents=True)
            model.write_bytes(MODEL_BYTES)
            with self.assertRaisesRegex(ValueError, "size-mismatch"):
                build.validate_first_party_build_gate(ext)

    def test_active_provider_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            sha = hashlib.sha256(MODEL_BYTES).hexdigest()
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", sha, len(MODEL_BYTES), "../outside.onnx")
            with self.assertRaisesRegex(ValueError, "unsafe-model-path"):
                build.validate_first_party_build_gate(ext)

    def test_active_provider_rejects_symlinked_model_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            sha = hashlib.sha256(MODEL_BYTES).hexdigest()
            ext = write_fixture(tmp, "pornguard-first-party-cnn", "evaluated", sha, len(MODEL_BYTES))
            model = Path(ext) / "models" / "pornguard-first-party-cnn.onnx"
            model.parent.mkdir(parents=True)
            outside = Path(tmp) / "outside.onnx"
            outside.write_bytes(MODEL_BYTES)
            try:
                model.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable in this environment")
            with self.assertRaisesRegex(ValueError, "symlink-forbidden"):
                build.validate_first_party_build_gate(ext)


if __name__ == "__main__":
    unittest.main()
