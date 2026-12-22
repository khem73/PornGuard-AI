"""Small CNN used only for the harmless synthetic-pattern training exercise."""

from __future__ import annotations

import torch
from torch import nn

IMAGE_SIZE = 64
NUM_CLASSES = 3
CLASS_NAMES = ("vertical_stripes", "horizontal_stripes", "checkerboard")


class SmallPatternCNN(nn.Module):
    """A compact randomly initialized classifier for 64x64 RGB pattern images."""

    def __init__(self, num_classes: int = NUM_CLASSES) -> None:
        super().__init__()
        if num_classes < 2:
            raise ValueError("num_classes must be at least 2")

        self.features = nn.Sequential(
            nn.Conv2d(3, 16, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Linear(64, num_classes)

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        if inputs.ndim != 4:
            raise ValueError("expected input shape [batch, channels, height, width]")
        if inputs.shape[1] != 3:
            raise ValueError("expected three input channels")
        features = self.features(inputs)
        return self.classifier(torch.flatten(features, start_dim=1))
