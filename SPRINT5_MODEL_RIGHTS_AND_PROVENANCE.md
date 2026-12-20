# Sprint 5 Model Rights and Provenance

## Status: BLOCKED for public redistribution of bundled weights.

## Confirmed

- Repository: notAI-tech/NudeNet, branch v3.
- Weights release: v3.4-weights (320n.onnx, 320n.pt, 640m.onnx, 640m.pt), published 2024-06-30.
- Python package: nudenet 3.4.2.
- Repo code license: GNU AGPL-3.0.
- Model based on Ultralytics YOLOv8n (README model table).
- SHA-256 matches Hugging Face re-host deepghs/nudenet_onnx/320n.onnx.
- ONNX Runtime Web: MIT, with attribution and third-party notices required.

## Unconfirmed / requires legal review

- Weight license conflict: repo LICENSE AGPL-3.0 vs setup.py/PyPI metadata MIT. Maintainer has not resolved (issues #177, #198, #200, #204 unanswered).
- Whether AGPL covers the weights themselves.
- Ultralytics derivative-work claim over trained/exported weights (Ultralytics asserts AGPL over weights; contested).
- SHA-256 match to GitHub release asset (GitHub digest is null; size matches only).
- Training-data provenance: no dataset disclosure; adverse Canadian Centre for Child Protection finding of ~680 CSAM images in the NudeNet dataset (Oct 2025). Whether v3.4 320n trained on that dataset is unconfirmed.

## Cleared for redistribution

- ONNX Runtime Web (MIT) with full notices bundle.

## Conclusion

Do not publish a model-backed package containing these weights until legal review resolves weight license, authoritative digest, and dataset provenance. Model-free fallback is not a substitute for the AI product.
