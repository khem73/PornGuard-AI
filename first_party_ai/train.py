"""Train a first-party baseline from random initialization; no pretrained weights."""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from PIL import Image
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
from .manifest import load_and_validate

LABEL_TO_ID = {"allowed": 0, "blocked": 1}

class ManifestImages(Dataset):
    def __init__(self, root: Path, rows: list[dict], split: str):
        self.root = root
        self.rows = [r for r in rows if r["split"] == split]
    def __len__(self): return len(self.rows)
    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(self.root / row["file"]) as im:
            image = im.convert("RGB").resize((160, 160))
        import numpy as np
        x = torch.from_numpy(np.asarray(image, dtype="float32").copy()).permute(2,0,1) / 255.0
        return x, LABEL_TO_ID[row["label"]]

class SmallCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d((1,1)),
        )
        self.classifier = nn.Linear(64, 2)
    def forward(self, x): return self.classifier(self.features(x).flatten(1))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.epochs < 1 or args.epochs > 100 or args.batch_size < 1:
        parser.error("epochs must be 1..100 and batch-size must be positive")
    root = Path(args.data_dir).resolve()
    manifest, rows = load_and_validate(root)
    random.seed(args.seed); torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_ds = ManifestImages(root, rows, "train")
    val_ds = ManifestImages(root, rows, "validation")
    test_ds = ManifestImages(root, rows, "test")
    if min(len(train_ds), len(val_ds), len(test_ds)) == 0:
        raise SystemExit("all train/validation/test splits must contain records")
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False)
    model = SmallCNN().to(device)  # deliberately random initialization
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    history = []
    for epoch in range(args.epochs):
        model.train(); train_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(); loss = loss_fn(model(x), y); loss.backward(); optimizer.step()
            train_loss += float(loss.item()) * len(y)
        model.eval(); correct = total = 0
        with torch.no_grad():
            for x, y in val_loader:
                logits = model(x.to(device)); y = y.to(device)
                correct += int((logits.argmax(1) == y).sum().item()); total += len(y)
        history.append({"epoch": epoch + 1, "train_loss": train_loss / len(train_ds),
                        "validation_accuracy": correct / total})
    # The held-out test split is evaluated only after training and validation.
    model.eval()
    tp = fp = tn = fn = 0
    with torch.no_grad():
        for x, y in test_loader:
            predicted = model(x.to(device)).argmax(1).cpu()
            for truth, guess in zip(y.tolist(), predicted.tolist()):
                if truth == 1 and guess == 1: tp += 1
                elif truth == 0 and guess == 1: fp += 1
                elif truth == 0 and guess == 0: tn += 1
                else: fn += 1
    test_total = tp + fp + tn + fn
    test_metrics = {
        "accuracy": (tp + tn) / test_total,
        "blocked_precision": tp / (tp + fp) if tp + fp else 0.0,
        "blocked_recall": tp / (tp + fn) if tp + fn else 0.0,
        "confusion_matrix": {"true_blocked_pred_blocked": tp, "true_allowed_pred_blocked": fp,
                             "true_allowed_pred_allowed": tn, "true_blocked_pred_allowed": fn},
        "sample_count": test_total,
    }
    out = Path(args.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    checkpoint = out / "first_party_baseline.pt"
    torch.save(model.cpu().state_dict(), checkpoint)
    metadata = {
        "model_name": "pornguard-first-party-baseline",
        "initialization": "random",
        "pretrained_weights_used": False,
        "dataset_id": manifest["dataset_id"],
        "dataset_version": manifest["version"],
        "dataset_manifest_sha256": __import__("hashlib").sha256((root / "manifest.json").read_bytes()).hexdigest(),
        "labels": ["allowed", "blocked"],
        "input_shape": [1, 3, 160, 160],
        "history": history,
        "test_split_reserved": True,
        "test_split_evaluated": True,
        "test_metrics": test_metrics,
        "release_status": "research_only_not_for_distribution",
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checkpoint": str(checkpoint), "metadata": str(out / "metadata.json"),
                      "device": str(device), "status": "research_only_not_for_distribution"}))
if __name__ == "__main__": main()
