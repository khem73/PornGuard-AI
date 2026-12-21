# AI Detection Quality Report

**Project:** PornGuard AI
**Sprint:** 32
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. What the AI can demonstrate

### 1.1 Software correctness (Verified)

- Model loads from a bundled ONNX file and verifies SHA-256 and size before use.
- Preprocessing decodes JPEG/PNG, resizes to 256x256 with letterboxing and gray padding, normalizes to [-1, 1].
- Inference produces a 4-element probability vector.
- Output shape and score validity (finite, [0,1]) are checked before evidence creation.
- Evidence is validated against the pornguard-evidence/1 schema.
- Confidence thresholds are applied per sensitivity profile (gate/block/strict) with photo/drawn distinction.
- Fail-closed: no safe verdict on invalid input, missing evidence, timeout, or inference failure.
- Verified by: code inspection, Chrome/Edge smoke selftest, AI acceptance test.

### 1.2 Consistency (Verified)

- Same input repeated 10 times returns the same verdict.
- Cold and warm runs both return valid verdicts.
- Edge: warm median 100.25 ms, max 107.7 ms. Chrome: warm median 198.55 ms, max 216.9 ms.
- Verified by: browser smoke selftest (tools/browser_smoke.py, 10 warm runs).

### 1.3 Invalid input handling (Verified)

- Junk bytes return an error, not a safe answer. (Smoke selftest.)
- Missing model reports ai-unavailable, never safe. (Smoke phase_two.)
- Oversized input rejected (>12 MB raw, >20 MB base64). (Code inspection.)
- Empty input rejected. (Code inspection.)

## 2. What the AI cannot demonstrate

### 2.1 Detection accuracy (NOT ESTABLISHED)

- No labelled evaluation set exists.
- No ground truth for any input category.
- True positives, false positives, true negatives, false negatives: NOT ESTABLISHED.
- Precision, recall, F1: NOT ESTABLISHED.
- Real-world adult-content detection rate: NOT ESTABLISHED.

### 2.2 Threshold optimality (Not independently verified)

- Thresholds come from the model provider (NotSoSafety) metadata, not from project-specific tuning.
- No comparative evaluation of alternative thresholds on project data.
- Sensitivity profiles (gate/block/strict) are defined but not validated against labelled outcomes.

### 2.3 Bounding-box accuracy (Not applicable / not verified)

- The model outputs whole-image scores, not regions. (regions: false in provider capabilities.)
- No bounding-box detection is performed.

## 3. Classification of claims

| Claim | Classification |
|---|---|
| Model loads and runs in browser runtime | Verified |
| Preprocessing produces valid input tensors | Verified |
| Output scores are valid probabilities | Verified |
| Evidence schema validation works | Verified |
| Thresholds are applied per sensitivity | Verified |
| Fail-closed on errors | Verified |
| Repeated inference is consistent | Verified |
| Invalid input handled correctly | Verified |
| Detection accuracy on adult content | NOT ESTABLISHED (no ground truth) |
| Precision/recall/F1 | NOT ESTABLISHED (no ground truth) |
| Threshold optimality | Not independently verified |
| Bounding-box detection | Not applicable (model is whole-image) |
| Multi-model consensus | Not applicable (single model) |

## 4. Conclusion

The AI detection pipeline is software-correct and consistent. It fails closed on errors and handles invalid input. Detection accuracy on real-world adult content is NOT ESTABLISHED because no labelled evaluation set exists. Synthetic fixtures demonstrate software correctness only. No accuracy percentage is claimed or published.