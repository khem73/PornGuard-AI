"""Train a first-party baseline from random initialization; no pretrained weights."""
from __future__ import annotations
import argparse, hashlib, json, random
from pathlib import Path
from PIL import Image, ImageOps
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
from .manifest import load_and_validate

LABEL_TO_ID = {"allowed": 0, "blocked": 1}
ID_TO_LABEL = {v: k for k, v in LABEL_TO_ID.items()}

class ManifestImages(Dataset):
    def __init__(self, root: Path, rows: list[dict], split: str):
        self.root = root
        self.rows = [r for r in rows if r["split"] == split]
    def __len__(self): return len(self.rows)
    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(self.root / row["file"]) as im:
            image = ImageOps.exif_transpose(im).convert("RGB").resize((160, 160), Image.Resampling.BICUBIC)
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

def evaluate(model, loader, device, calibration_bins: int = 10):
    matrix = [[0, 0], [0, 0]]
    all_probs, all_targets = [], []
    model.eval()
    with torch.no_grad():
        for x, y in loader:
            probs = torch.softmax(model(x.to(device)), dim=1).cpu()
            pred = probs.argmax(1)
            all_probs.extend(probs.tolist())
            all_targets.extend(y.tolist())
            for truth, guess in zip(y.tolist(), pred.tolist()):
                matrix[truth][guess] += 1
    tn, fp = matrix[0]
    fn, tp = matrix[1]
    total = tn + fp + fn + tp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    specificity = tn / (tn + fp) if tn + fp else 0.0
    brier = sum(sum((p[j] - (1.0 if y == j else 0.0)) ** 2 for j in range(2))
                for p, y in zip(all_probs, all_targets)) / total if total else 0.0
    ece = 0.0
    bins = []
    for index in range(calibration_bins):
        lo, hi = index / calibration_bins, (index + 1) / calibration_bins
        members = [(p, y) for p, y in zip(all_probs, all_targets)
                   if (max(p) >= lo and (max(p) < hi or (index == calibration_bins - 1 and max(p) <= hi)))]
        if members:
            confidence = sum(max(p) for p, _ in members) / len(members)
            accuracy = sum((p.index(max(p)) == y) for p, y in members) / len(members)
            gap = abs(confidence - accuracy)
            ece += len(members) / total * gap
            bins.append({"lower": lo, "upper": hi, "count": len(members),
                         "mean_confidence": confidence, "accuracy": accuracy})
    return {
        "accuracy": (tp + tn) / total if total else 0.0,
        "balanced_accuracy": (recall + specificity) / 2 if total else 0.0,
        "blocked_precision": precision,
        "blocked_recall": recall,
        "blocked_f1": (2 * precision * recall / (precision + recall)) if precision + recall else 0.0,
        "allowed_recall": specificity,
        "false_positive_rate_on_allowed": fp / (tn + fp) if tn + fp else 0.0,
        "brier_score": brier,
        "expected_calibration_error": ece,
        "calibration_bins": bins,
        "calibration_note": "diagnostic_only; do not treat small test samples as calibration proof",
        "confusion_matrix": {
            "true_allowed_pred_allowed": tn, "true_allowed_pred_blocked": fp,
            "true_blocked_pred_allowed": fn, "true_blocked_pred_blocked": tp,
        },
        "class_support": {"allowed": tn + fp, "blocked": fn + tp},
        "sample_count": total,
    }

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
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(args.seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_ds = ManifestImages(root, rows, "train")
    val_ds = ManifestImages(root, rows, "validation")
    test_ds = ManifestImages(root, rows, "test")
    if min(len(train_ds), len(val_ds), len(test_ds)) == 0:
        raise SystemExit("all train/validation/test splits must contain records")
    generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, generator=generator)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False)
    model = SmallCNN().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    history = []
    for epoch in range(args.epochs):
        model.train(); train_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(); loss = loss_fn(model(x), y); loss.backward(); optimizer.step()
            train_loss += float(loss.item()) * len(y)
        val_metrics = evaluate(model, val_loader, device)
        history.append({"epoch": epoch + 1, "train_loss": train_loss / len(train_ds),
                        "validation_metrics": val_metrics})
    test_metrics = evaluate(model, test_loader, device)
    out = Path(args.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    checkpoint = out / "first_party_baseline.pt"
    torch.save(model.cpu().state_dict(), checkpoint)
    metadata = {
        "model_name": "pornguard-first-party-baseline",
        "initialization": "random", "pretrained_weights_used": False,
        "checkpoint_sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
        "seed": args.seed, "epochs": args.epochs, "batch_size": args.batch_size,
        "dataset_id": manifest["dataset_id"], "dataset_version": manifest["version"],
        "dataset_manifest_sha256": hashlib.sha256((root / "manifest.json").read_bytes()).hexdigest(),
        "labels": ["allowed", "blocked"], "input_shape": [1, 3, 160, 160],
        "preprocessing": "EXIF transpose, RGB, bicubic resize 160x160, scale to [0,1], NCHW",
        "history": history, "test_split_reserved": True, "test_split_evaluated": True,
        "test_metrics": test_metrics, "release_status": "research_only_not_for_distribution",
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checkpoint": str(checkpoint), "metadata": str(out / "metadata.json"),
                      "device": str(device), "test_metrics": test_metrics,
                      "status": "research_only_not_for_distribution"}))
if __name__ == "__main__": main()
