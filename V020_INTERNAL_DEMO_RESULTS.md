# PornGuard AI v0.20 — Internal Demo Results

Date: 17 December 2026

## Model-free build (VERIFIED)

- Model weights absent: VERIFIED by tools/model_free_build_test.py.
- ONNX runtime absent: VERIFIED.
- No unexpected AI-specific files: VERIFIED.
- Correct manifest permissions: VERIFIED.
- Correct licence notices: VERIFIED.
- Correct model-free warning: VERIFIED.
- Import/export works: VERIFIED at unit level; Edge-level PARTIALLY VERIFIED.
- Backup/restore works: VERIFIED at unit level; Edge-level PARTIALLY VERIFIED.
- Diagnostics remain privacy-safe: VERIFIED by automated test.

## Demo guidance

- This build reports ai-unavailable and performs no image fetch.
- Do not claim AI image or video protection.
- No public ZIP was generated.
- No store submission was made.

## Limitations (NOT TESTED)

- Full load in a temporary Edge profile with all workflows: PARTIALLY VERIFIED.
- Performance under 200-entry repeated operations: NOT MEASURED in this phase.