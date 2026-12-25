# First-party AI foundation

This is a clean-room training path for a future PornGuard AI classifier. It does not download, import, fine-tune, or package NudeNet, NotSoSafety, Owen XS, or any other pretrained model. The network is initialized randomly.

## Current scope

- Validate a local dataset manifest and per-record SHA-256 hashes.
- Refuse training unless dataset-level and record-level rights evidence is marked cleared and linked.
- Keep data outside the Git repository.
- Enforce source-group separation across train/validation/test splits.
- Train a small baseline CNN from random initialization and save a local checkpoint plus a metadata sidecar.

## Not production-ready

This scaffold is not a trained model, browser provider, accuracy claim, or release approval. No dataset is included. Do not use scraped or unreviewed material. Dataset rights must be established for every source before training. A qualified adult/reviewer must approve the data provenance and release plan.

## Dataset layout

Create a private local folder outside this repository:

```text
dataset/
  manifest.json
  images/
    ...
```

Each record must include: `id`, `file`, `sha256`, `label` (`allowed` or `blocked`), `source_group`, `split` (`train`, `validation`, `test`), `rights_status` (`cleared`), and `rights_evidence` (a reference to the documented permission/licence record).

The manifest root must include `dataset_id`, `version`, `rights_review_status: "cleared"`, and a non-empty `rights_review_evidence` list. A source group may occur in only one split, preventing near-duplicate/source leakage across evaluation.

## Run

Install the packages listed in `requirements.txt`, then:

```bash
python -m first_party_ai.train --data-dir /absolute/path/to/dataset --epochs 10 --out /absolute/path/to/model-output
python -m unittest first_party_ai.test_manifest
```

The training script never fetches data or weights from the network. The output is a research checkpoint only. Browser/ONNX conversion, calibration, independent evaluation, and integration with the extension are separate subsequent steps.
