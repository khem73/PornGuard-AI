"""Contract tests for the first-party evaluation evidence report schema."""
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "evaluation_report.schema.json").read_text(encoding="utf-8"))

def valid_report():
    return {
        "schema_version": 1,
        "report_type": "first_party_model_evaluation",
        "model": {"model_name": "pornguard-first-party-baseline", "model_version": "research-0.1", "onnx_sha256": "a" * 64, "onnx_size_bytes": 100},
        "training": {"initialization": "random", "pretrained_weights_used": False, "checkpoint_sha256": "b" * 64, "training_metadata_sha256": "c" * 64, "dataset_id": "reviewed-local-dataset", "dataset_version": "1", "dataset_manifest_sha256": "d" * 64, "source_group_split_policy": "disjoint_across_train_validation_test"},
        "evaluation": {"evaluation_dataset_id": "reviewed-local-dataset", "split": "test", "sample_count": 20, "class_support": {"allowed": 10, "blocked": 10},
            "metrics": {key: 0.5 for key in ["accuracy", "balanced_accuracy", "blocked_precision", "blocked_recall", "blocked_f1", "allowed_recall", "false_positive_rate_on_allowed", "brier_score", "expected_calibration_error"]},
            "confusion_matrix": {"true_allowed_pred_allowed": 5, "true_allowed_pred_blocked": 5, "true_blocked_pred_allowed": 5, "true_blocked_pred_blocked": 5}},
        "independent_review": {"status": "not_started", "reviewer_qualification": "independent_qualified_reviewer", "evidence_reference": None},
        "release_disposition": {"status": "research_only_not_for_distribution", "public_distribution_authorized": False},
        "limitations": ["Synthetic CI data is not real-world model evidence."]
    }

class EvaluationReportSchemaTests(unittest.TestCase):
    def test_schema_is_valid_and_accepts_research_report(self):
        Draft202012Validator.check_schema(SCHEMA)
        Draft202012Validator(SCHEMA).validate(valid_report())

    def test_approved_review_requires_evidence_reference(self):
        report = valid_report()
        report["independent_review"]["status"] = "approved"
        self.assertFalse(Draft202012Validator(SCHEMA).is_valid(report))

    def test_report_cannot_authorize_public_distribution(self):
        report = valid_report()
        report["release_disposition"]["public_distribution_authorized"] = True
        self.assertFalse(Draft202012Validator(SCHEMA).is_valid(report))

    def test_metrics_must_be_bounded(self):
        report = valid_report()
        report["evaluation"]["metrics"]["false_positive_rate_on_allowed"] = 1.5
        self.assertFalse(Draft202012Validator(SCHEMA).is_valid(report))

if __name__ == "__main__":
    unittest.main()
