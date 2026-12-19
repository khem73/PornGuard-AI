#!/usr/bin/env python3
"""Reproducible AI benchmark runner (harness only; no sensitive data)."""
import argparse, hashlib, json, os, sys

def verify_model(path, expected_sha):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1024*1024), b""):
            h.update(c)
    return h.hexdigest() == expected_sha

def confusion_matrix(preds, labels):
    tp = fp = tn = fn = 0
    for p, l in zip(preds, labels):
        if p == 1 and l == 1: tp += 1
        elif p == 1 and l == 0: fp += 1
        elif p == 0 and l == 0: tn += 1
        elif p == 0 and l == 1: fn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--model", default="")
    ap.add_argument("--expected-sha", default="")
    args = ap.parse_args()
    with open(args.manifest) as fh:
        manifest = json.load(fh)
    print("Manifest loaded:", manifest.get("name", "unnamed"))
    if args.model and args.expected_sha:
        ok = verify_model(args.model, args.expected_sha)
        print("Model hash match:", ok)
    # metrics from provided predictions if present
    preds = manifest.get("predictions", [])
    labels = manifest.get("labels", [])
    if preds and labels and len(preds) == len(labels):
        cm = confusion_matrix(preds, labels)
        print(json.dumps(cm, indent=2))
    else:
        print("No predictions/labels in manifest; runner ready.")

if __name__ == "__main__":
    main()
