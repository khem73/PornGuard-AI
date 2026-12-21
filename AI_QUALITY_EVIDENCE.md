# AI Quality Evidence

Date: 21 December 2026

Scope: NotSoSafety Nano v0.10-preview, revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`

## Summary

The harmless synthetic fixtures in the browser acceptance suite prove that the inference pipeline runs. They do not prove classification accuracy.

## Evidence categories

### Inference operation

Status: demonstrated in exact-ZIP browser acceptance.

Evidence:

- Model-backed package starts an ONNX Runtime Web WASM session.
- Warm-up returns `{ready: true}`.
- `engineStatus` reports `ready: true` and `modelFree: false`.
- Three distinct harmless synthetic images each return a verdict with no error.
- Malformed image input returns an error and is not treated as safe.
- Runtime counters record completed inferences, preprocessing, and model inference.

### Output integrity

Status: demonstrated.

Evidence:

- ONNX output tensor is `probs`.
- Output shape is `[1, 4]`.
- All four output values are finite numbers in `[0, 1]`.
- The harness checks output range and shape.
- The provider rejects missing evidence, invalid evidence, provider mismatch, and malformed results.

### Label mapping

Status: verified against immutable publisher metadata.

Evidence: `MODEL_LABEL_MAPPING_EVIDENCE.md`.

The immutable metadata JSON lists labels in this order:

1. `vision/sexual/explicit`
2. `vision/violence/gore`
3. `vision/sexual/suggestive`
4. `vision/medium/photo`

### Policy correctness

Status: demonstrated for the synthetic fixtures only.

Evidence:

- Synthetic safe fixtures return `moderationDecision: allow` and `moderationReasonCode: ordinary-content`.
- Malformed input returns an error and is not marked safe.
- The policy code uses explicit and suggestive scores with photo/drawn thresholds.

This does not establish that real harmful images are detected.

### Performance

Status: measured only as runtime latency.

Evidence:

- Runtime counters record inference count, total time, maximum time, preprocessing time, and model inference time.
- Exact-ZIP browser acceptance records these counters for synthetic images.

No production performance claim is made for real images or all devices.

### Detection accuracy

Status: not measured.

No accuracy, precision, recall, false-positive rate, or false-negative rate is claimed from the browser smoke suite.

The publisher's own model card reports validation metrics. Those metrics are publisher-reported and are not reproduced by this project's acceptance suite.

Any additional sensitive-data evaluation must be handled separately by an appropriately authorized adult evaluator using materials with established rights. The project owner must not be asked to collect or inspect sensitive media.
