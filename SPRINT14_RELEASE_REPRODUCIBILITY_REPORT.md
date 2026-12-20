# Sprint 14 — Release Reproducibility Report

Date: 20 December 2026

## Findings

- `git ls-files dist/` now returns 0 tracked files.
- `extension/models/nudenet-320n.onnx` is no longer tracked.
- `extension/models/*.onnx` is now ignored.
- `tools/build_required_files_test.py` passed: 63 PASS, 0 FAIL.
- Public model-free package contains no AI model weights or ONNX Runtime files in the tested build path.

## Remaining requirements

- Reproducible build hash for a final public package must be recorded at release time.
- A separate experimental package must be clearly labelled and never published as a supported release.
- Project copyright holder and contributor ownership records remain a human approval requirement.