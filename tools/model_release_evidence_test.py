from __future__ import annotations

import importlib.util
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("pornguard_build", ROOT / "build.py")
assert SPEC and SPEC.loader
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)

record = json.loads((ROOT / "model_approval.json").read_text(encoding="utf-8"))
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

print("model release evidence and candidate-only build guard: PASS")
