"""Shape and deterministic-data tests for the synthetic bootstrap."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import torch

SOURCE_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SOURCE_DIR))

from model import NUM_CLASSES, SmallPatternCNN  # noqa: E402
from synthetic_data import SyntheticPatternDataset  # noqa: E402


class ModelSmokeTests(unittest.TestCase):
    def test_forward_shape(self) -> None:
        model = SmallPatternCNN()
        inputs = torch.zeros((4, 3, 64, 64), dtype=torch.float32)
        outputs = model(inputs)
        self.assertEqual(tuple(outputs.shape), (4, NUM_CLASSES))

    def test_weights_are_finite(self) -> None:
        model = SmallPatternCNN()
        for parameter in model.parameters():
            self.assertTrue(torch.isfinite(parameter).all().item())

    def test_synthetic_samples_are_reproducible(self) -> None:
        first = SyntheticPatternDataset(sample_count=6, seed=123)
        second = SyntheticPatternDataset(sample_count=6, seed=123)
        first_image, first_label = first[2]
        second_image, second_label = second[2]
        self.assertTrue(torch.equal(first_image, second_image))
        self.assertTrue(torch.equal(first_label, second_label))
        self.assertEqual(tuple(first_image.shape), (3, 64, 64))


if __name__ == "__main__":
    unittest.main()
