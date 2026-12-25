# First-party AI foundation

This is a clean-room training path for a future PornGuard AI classifier. It does not download, import, fine-tune, or package NudeNet, NotSoSafety, Owen XS, or any other pretrained model. The network is initialized randomly.

## Current scope

- Validate a local dataset manifest and per-record SHA-256 hashes.
- Refuse training unless dataset-level and record-level rights evidence is linked to actual local files.
- Keep data outside the Git repository.
- Enforce source-group separation across train/validation/test splits.
- Train a small baseline CNN from random initialization.
- Export the checkpoint to ONNX with a pinned input/output contract and hash sidecar.

## Not production-ready

This scaffold is not a trained production model, browser provider, accuracy claim, or release approval. No real dataset is included. CI uses abstract synthetic shapes solely to prove the training/export/inference pipeline works. Synthetic smoke metrics are not evidence of real-world detection accuracy. Do not use scraped or unreviewed material. Dataset rights must be established for every source before training. A qualified adult/reviewer must approve data provenance and release plans.

## Dataset layout

Create a private local folder outside this repository:

```text
dataset/
  manifest.json
  rights/
    dataset-review.md
    record-001.md
  images/
    ...
```

Each record must include `id`, `file`, `sha256`, `label` (`allowed` or `blocked`), `source_group`, `split` (`train`, `validation`, `test`), `rights_status: "cleared"`, and `rights_evidence` (a relative path to its actual evidence file). The manifest root must include `dataset_id`, `version`, `rights_review_status: "cleared"`, and `rights_review_evidence` (one or more relative paths to actual review files). Every split must contain both labels. A source group may occur in only one split.

## Run

Install packages from `requirements.txt`, then:

```bash
python -m first_party_ai.train --data-dir /absolute/path/to/dataset --epochs 10 --out /absolute/path/to/model-output
python -m first_party_ai.export_onnx --checkpoint /absolute/path/to/model-output/first_party_baseline.pt --out /absolute/path/to/model-output/first_party_baseline.onnx
python -m unittest first_party_ai.test_manifest
python -m first_party_ai.smoke_test
```

Training and export never fetch data or weights from the network. The output is a research checkpoint only. Browser adapter integration, calibration, robust independent evaluation, and release review remain separate gates.
