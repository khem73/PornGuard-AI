"""Train the bootstrap CNN on generated geometric patterns only."""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader

from model import CLASS_NAMES, IMAGE_SIZE, SmallPatternCNN
from synthetic_data import SyntheticPatternDataset


def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    criterion: nn.Module,
) -> tuple[float, float]:
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)
            logits = model(images)
            loss = criterion(logits, labels)
            batch_size = labels.size(0)
            total_loss += float(loss.item()) * batch_size
            correct += int((logits.argmax(dim=1) == labels).sum().item())
            total += batch_size

    if total == 0:
        raise RuntimeError("validation loader produced no samples")
    return total_loss / total, correct / total


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train a CNN on harmless synthetic patterns (not a moderation model)."
    )
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/checkpoints/synthetic-pattern-demo.pt"),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.epochs <= 0:
        raise SystemExit("--epochs must be positive")
    if args.batch_size <= 0:
        raise SystemExit("--batch-size must be positive")

    random.seed(42)
    torch.manual_seed(42)

    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA was requested, but torch.cuda.is_available() is false.")
    device = (
        torch.device("cuda")
        if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available())
        else torch.device("cpu")
    )

    train_data = SyntheticPatternDataset(sample_count=900, seed=1000)
    validation_data = SyntheticPatternDataset(sample_count=240, seed=9000)
    train_loader = DataLoader(
        train_data,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=0,
    )
    validation_loader = DataLoader(
        validation_data,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    model = SmallPatternCNN().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)

    print("Purpose: synthetic pipeline smoke test only")
    print("Device:", device)
    print("Model weights: random initialization")
    print("Classes:", ", ".join(CLASS_NAMES))

    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss = 0.0
        samples = 0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()

            batch_size = labels.size(0)
            running_loss += float(loss.item()) * batch_size
            samples += batch_size

        validation_loss, validation_accuracy = evaluate(
            model,
            validation_loader,
            device,
            criterion,
        )
        print(
            f"Epoch {epoch}/{args.epochs} | "
            f"train_loss={running_loss / samples:.4f} | "
            f"validation_loss={validation_loss:.4f} | "
            f"validation_accuracy={validation_accuracy:.3f}"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "checkpoint_type": "synthetic_pattern_pipeline_smoke_test",
        "model_state_dict": model.cpu().state_dict(),
        "model_config": {
            "image_size": IMAGE_SIZE,
            "num_classes": len(CLASS_NAMES),
            "class_names": list(CLASS_NAMES),
        },
        "training_config": {
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "seed": 42,
            "initialization": "random",
            "dataset": "generated_geometric_patterns",
        },
        "scope_warning": (
            "Not an adult-content detector. Not evaluated for PornGuard AI "
            "moderation. Do not connect this checkpoint to the extension."
        ),
    }
    torch.save(checkpoint, args.output)
    print("Checkpoint saved:", args.output.resolve())
    print("Result is only a pipeline smoke test, not moderation accuracy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
