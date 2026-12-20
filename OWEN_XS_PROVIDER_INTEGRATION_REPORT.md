# Owen XS Provider Integration Report

Date: 20 December 2026
Status: **RESEARCH ONLY — MOCKED INFERENCE ONLY — NOT REAL-MODEL PROOF**

## Test file

`tools/owen_xs_provider_integration_test.mjs`

## Result

**54 passed, 0 failed** (run with Bun).

Command: `bun tools/owen_xs_provider_integration_test.mjs`

## Scope covered

Configuration → experimental factory → provider allowlist → preprocessing → mocked ONNX inference → class probabilities → normalized evidence → evidence validation → policy result. Plus lifecycle and factory isolation negative tests.

## What was tested (real code)

- Experimental factory allowlist and metadata (`provider_factory_experimental.js`).
- Production factory isolation: Owen is NOT in the production allowlist.
- `toTensorFromRGBA` preprocessing output shape and channel values.
- `softmax` normalization.
- `riskFromProbabilities`, `classifyProbabilities` with valid and invalid inputs.
- `evidenceFromProbabilities` output shape, provider/model/version, type, category, classes.
- `validateEvidence` acceptance and rejection.
- `verdictFromEvidence` policy mapping.
- `validateFreshResult` consistency check.
- Mocked provider lifecycle: init failure, duplicate init, dispose, reinit.

## Negative tests covered

- Invalid input dimensions (bad dims rejected).
- Incorrect output dimensions (missing class → error evidence).
- Unexpected class ordering (label order constant documented; not runtime-checked against real model).
- NaN values (rejected).
- Infinity (rejected).
- Out-of-range probabilities (rejected).
- Missing classes (error evidence).
- Unexpected output (unsupported evidence never becomes safe).
- Unsupported classification (unsupported status never becomes safe).
- NSFL out-of-scope handling (NSFL-heavy → explicit, not safe; error evidence → error).
- Initialization failure (throws, session null).
- Duplicate initialization (returns same session).
- Disposal and reinitialization (works).
- Model-free config rejected by experimental factory.
- Bad model config rejected.
- Inconsistent fresh result rejected.

## What was NOT tested

- Real ONNX inference (no weights available).
- Real preprocessing against the training pipeline.
- Real model metadata (input/output names, shapes, dtypes).
- Edge WASM performance.
- Real accuracy.

## Conclusion

The mocked provider path works end-to-end and all required negative tests pass. This is NOT proof of real-model inference or accuracy. The branch remains unmerged.