import unittest
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from .train import evaluate

class TinyFixedModel(nn.Module):
    def forward(self, x):
        # The first pixel encodes a deterministic confidence for test fixtures.
        signal = x[:, 0, 0, 0]
        return torch.stack((1.0 - signal, signal), dim=1) * 4.0

class TrainingMetricTests(unittest.TestCase):
    def test_evaluation_reports_false_positive_and_calibration_metrics(self):
        x = torch.zeros((4, 3, 2, 2), dtype=torch.float32)
        x[1, 0, 0, 0] = 1.0
        x[2, 0, 0, 0] = 1.0
        x[3, 0, 0, 0] = 1.0
        y = torch.tensor([0, 0, 1, 1], dtype=torch.long)
        metrics = evaluate(TinyFixedModel(), DataLoader(TensorDataset(x, y), batch_size=2), "cpu")
        self.assertEqual(metrics["sample_count"], 4)
        self.assertEqual(metrics["class_support"], {"allowed": 2, "blocked": 2})
        self.assertIn("false_positive_rate_on_allowed", metrics)
        self.assertIn("balanced_accuracy", metrics)
        self.assertIn("brier_score", metrics)
        self.assertIn("expected_calibration_error", metrics)
        self.assertEqual(sum(item["count"] for item in metrics["calibration_bins"]), 4)
        for key in ("accuracy", "balanced_accuracy", "false_positive_rate_on_allowed",
                    "brier_score", "expected_calibration_error"):
            self.assertTrue(0.0 <= metrics[key] <= 1.0, key)

    def test_empty_evaluation_is_finite_and_non_claiming(self):
        empty = DataLoader(TensorDataset(torch.empty((0, 3, 2, 2)), torch.empty((0,), dtype=torch.long)))
        metrics = evaluate(TinyFixedModel(), empty, "cpu")
        self.assertEqual(metrics["sample_count"], 0)
        self.assertEqual(metrics["accuracy"], 0.0)
        self.assertEqual(metrics["false_positive_rate_on_allowed"], 0.0)
        self.assertEqual(metrics["expected_calibration_error"], 0.0)

if __name__ == "__main__":
    unittest.main()
