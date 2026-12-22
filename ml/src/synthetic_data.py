"""Deterministic, harmless synthetic pattern data for pipeline smoke tests."""

from __future__ import annotations

import torch
from torch.utils.data import Dataset

from model import IMAGE_SIZE, NUM_CLASSES


class SyntheticPatternDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    """Generate stripe/checkerboard tensors without downloading image files."""

    def __init__(
        self,
        sample_count: int,
        image_size: int = IMAGE_SIZE,
        seed: int = 1000,
    ) -> None:
        if sample_count <= 0:
            raise ValueError("sample_count must be positive")
        if image_size < 16 or image_size % 8 != 0:
            raise ValueError("image_size must be a multiple of 8 and at least 16")
        self.sample_count = sample_count
        self.image_size = image_size
        self.seed = seed

    def __len__(self) -> int:
        return self.sample_count

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        if index < 0 or index >= self.sample_count:
            raise IndexError(index)

        label = index % NUM_CLASSES
        generator = torch.Generator().manual_seed(self.seed + index)

        axis = torch.arange(self.image_size)
        grid_x = axis.unsqueeze(0).expand(self.image_size, -1)
        grid_y = axis.unsqueeze(1).expand(-1, self.image_size)

        if label == 0:
            pattern = ((grid_x // 8) % 2).float()
        elif label == 1:
            pattern = ((grid_y // 8) % 2).float()
        else:
            pattern = (((grid_x // 8) + (grid_y // 8)) % 2).float()

        noise = torch.randn(
            (self.image_size, self.image_size),
            generator=generator,
        ) * 0.10
        grayscale = (0.20 + 0.60 * pattern + noise).clamp(0.0, 1.0)
        image = grayscale.unsqueeze(0).repeat(3, 1, 1).contiguous()
        target = torch.tensor(label, dtype=torch.long)
        return image, target
