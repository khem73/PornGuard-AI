from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("pornguard_build", ROOT / "build.py")
assert SPEC and SPEC.loader
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)

record = json.loads((ROOT / "model_approval.json").read_text(encoding="utf-8"))
assert record["record_type"] == "model_evidence_only_not_distribution_approval"
assert record["schema_version"] == 2
assert record["model_spdx"] == "Apache-2.0"
assert record["model_licence_verified"] is True
assert record["publisher_declared_commercial_use"] is True
assert record["training_data_cleared"] is False
assert record["training_data_review_status"] == "not_independently_audited"
assert record["public_distribution_authorized"] is False

loaded, errors = build.read_model_evidence()
assert errors == [], errors
assert loaded["public_distribution_authorized"] is False

assert "DISTRIBUTION_STATUS.json" in build.required_files("model-backed")
assert "DISTRIBUTION_STATUS.json" in build.required_files("public")
assert "MODEL_DISTRIBUTION_STATUS.json" in build.required_files("model-backed")
assert "MODEL_DISTRIBUTION_STATUS.json" not in build.required_files("public")

with tempfile.TemporaryDirectory(prefix="pg-release-status-") as temp:
    build.write_distribution_status(temp, "public")
    public_status = json.loads((Path(temp) / "DISTRIBUTION_STATUS.json").read_text(encoding="utf-8"))
    assert public_status["status"] == "REVIEW_CANDIDATE_ONLY"
    assert public_status["public_distribution_authorized"] is False

with tempfile.TemporaryDirectory(prefix="pg-release-status-") as temp:
    build.write_model_distribution_status(temp, loaded)
    status_path = Path(temp) / "MODEL_DISTRIBUTION_STATUS.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    assert status["status"] == "REVIEW_CANDIDATE_ONLY"
    assert status["public_distribution_authorized"] is False
    assert status["model"]["spdx"] == "Apache-2.0"
    assert status["model"]["sha256"] == record["model_sha256"]

# Extended evidence checks.
valid_record = json.loads((ROOT / "model_approval.json").read_text(encoding="utf-8"))


def read_evidence_with(overrides=None, missing=False):
    temp = tempfile.mkdtemp(prefix="pg-evidence-")
    try:
        if not missing:
            candidate = copy.deepcopy(valid_record)
            if overrides:
                candidate.update(overrides)
            (Path(temp) / "model_approval.json").write_text(
                json.dumps(candidate), encoding="utf-8"
            )
        original_base = build.BASE
        build.BASE = temp
        try:
            return build.read_model_evidence()
        finally:
            build.BASE = original_base
    finally:
        shutil.rmtree(temp, ignore_errors=True)


# Missing approval evidence.
loaded_bad, errors_bad = read_evidence_with(missing=True)
assert loaded_bad is None
assert errors_bad and "missing" in errors_bad[0].lower()

# Incorrect SPDX identifier.
_, errors = read_evidence_with({"model_spdx": "MIT"})
assert any("model_spdx" in error for error in errors)

# Wrong model revision.
_, errors = read_evidence_with({"model_revision": "0" * 40})
assert any("model_revision" in error for error in errors)

# Incorrect model hash.
_, errors = read_evidence_with({"model_sha256": "0" * 64})
assert any("model_sha256" in error for error in errors)

# Wrong model size.
_, errors = read_evidence_with({"model_size": 0})
assert any("model_size" in error for error in errors)

# Missing commercial-use declaration.
_, errors = read_evidence_with({"publisher_declared_commercial_use": False})
assert any("publisher_declared_commercial_use" in error for error in errors)

# Incorrect training-data status.
_, errors = read_evidence_with({"training_data_cleared": True})
assert any("training_data_cleared" in error for error in errors)
_, errors = read_evidence_with({"training_data_review_status": "audited"})
assert any("training_data_review_status" in error for error in errors)

# Attempted public authorization.
_, errors = read_evidence_with({"public_distribution_authorized": True})
assert any("public_distribution_authorized" in error for error in errors)

# Incorrect evidence fails the build gate.
original_read = build.read_model_evidence
build.read_model_evidence = lambda: (None, ["forced model evidence failure"])
try:
    result = build.cmd_check(argparse.Namespace(profile="model-backed"))
    assert result != 0
finally:
    build.read_model_evidence = original_read

print("model release evidence and candidate-only build guard: PASS")