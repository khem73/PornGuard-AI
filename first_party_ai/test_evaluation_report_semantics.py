"""Semantic consistency tests for evaluation evidence reports."""
import unittest
from pathlib import Path

from first_party_ai.evaluation_report_validation import validate_report
from first_party_ai.test_evaluation_report import valid_report

SCHEMA = Path(__file__).with_name("evaluation_report.schema.json")


class EvaluationReportSemanticTests(unittest.TestCase):
    def test_consistent_report_passes(self):
        validate_report(valid_report(), SCHEMA)

    def test_sample_count_must_match_confusion_matrix(self):
        report = valid_report()
        report["evaluation"]["sample_count"] = 21
        with self.assertRaisesRegex(ValueError, "sample_count"):
            validate_report(report, SCHEMA)

    def test_class_support_must_match_confusion_matrix_rows(self):
        report = valid_report()
        report["evaluation"]["class_support"]["allowed"] = 11
        with self.assertRaisesRegex(ValueError, "allowed class_support"):
            validate_report(report, SCHEMA)

    def test_accuracy_must_match_confusion_matrix(self):
        report = valid_report()
        report["evaluation"]["metrics"]["accuracy"] = 0.99
        with self.assertRaisesRegex(ValueError, "metrics.accuracy"):
            validate_report(report, SCHEMA)

    def test_false_positive_rate_must_match_counts(self):
        report = valid_report()
        report["evaluation"]["metrics"]["false_positive_rate_on_allowed"] = 0.1
        with self.assertRaisesRegex(ValueError, "false_positive_rate_on_allowed"):
            validate_report(report, SCHEMA)


if __name__ == "__main__":
    unittest.main()
