# Model Qualification Harness Report

Date: 20 December 2026

Tool: `tools/model_qualification_harness.mjs`

## 1. Usage

```
bun tools/model_qualification_harness.mjs <path-to-model.onnx> [expected-metadata.json]
```

The model path must be local. The harness does not download anything. Model files must stay outside Git.

## 2. Checks performed

- SHA-256 of the artifact (optional comparison to expected).
- ONNX session load on WASM.
- Input/output count, names, dimensions, element types.
- Smoke inference on a synthetic mid-range image.
- Output finiteness, range and sum.
- Session disposal.

## 3. Safe-stop behavior

If the model path is missing, the file is absent, expected metadata is invalid, or the session fails to load, the harness prints a JSON report with `ok: false` and exits non-zero. It does not continue to inference.

## 4. What it cannot verify

- Class ordering requires model card or expected metadata comparison; reported as NOT VERIFIED.
- Training-data rights require legal review; not automated.
- Accuracy requires governed evaluation; not measured here.

## 5. Status

Harness implemented and syntax-checked. No real artifact tested in this session (none authorised). Real inference gate: BLOCKED pending owner authorisation.