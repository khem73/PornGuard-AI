# AI Detection Evaluation Plan

**Project:** PornGuard AI
**Sprint:** 32
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** 464e37131914fd9cc2e4b87bb74a9e8d0c2cda60
**Report date:** 2026-12-21

## 1. Objective

Establish a reproducible, evidence-based evaluation framework for the existing AI detection system. Determine which detection-quality claims are supported by evidence and which remain unverified.

## 2. Model under evaluation

- Provider: notsosafety-nano-experimental
- Model: notsosafety-nano
- Version: v0.10-preview
- Revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Expected SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Expected size: 19,870,256 bytes
- Labels: vision/sexual/explicit, vision/violence/gore, vision/sexual/suggestive, vision/medium/photo (4 labels)
- Input: 256x256x3 float32, NCHW, values normalized (pixel/255 - 0.5)/0.5
- Output: 1x4 float32 (probs), values in [0,1]
- Evidence schema: pornguard-evidence/1
- Policy mapping: notsosafety-nano-experimental-policy-v1

## 3. Methodology

### 3.1 Software correctness (verified)

- Model loads and verifies SHA-256 and size. (Verified, smoke selftest.)
- Input preprocessing: decode, resize (letterbox to 256x256, gray padding 128), normalize. (Verified by inspection and browser selftest.)
- Output tensor shape validation: 1x4, all scores finite in [0,1]. (Verified by inspection.)
- Evidence validation against schema. (Verified by inspection and smoke selftest.)
- Confidence thresholds applied per sensitivity profile. (Verified by inspection of notsosafety_policy.js.)
- Fail-closed: invalid/missing evidence never becomes safe. (Verified by inspection and smoke selftest.)
- Invalid input (junk bytes) returns error, not safe. (Verified, smoke selftest.)

### 3.2 Consistency (verified)

- Repeated inference on the same input returns consistent verdicts. (Verified, smoke selftest: 10 warm runs, median 100.25 ms Edge, 198.55 ms Chrome, all verdict "safe".)
- Cold and warm runs both return valid verdicts. (Verified.)

### 3.3 Detection quality (NOT ESTABLISHED)

- True positives, false positives, true negatives, false negatives: NOT ESTABLISHED. No labelled evaluation set exists.
- Precision, recall, F1: NOT ESTABLISHED. No ground truth.
- Real-world adult-content detection accuracy: NOT ESTABLISHED. No authorized, labelled, representative evaluation dataset.
- Synthetic fixtures demonstrate software correctness only. They cannot establish real-world detection accuracy.

### 3.4 Test fixtures

- Safe synthetic JPEG (640x480 gradient + shapes, no people) used in smoke selftest.
- Synthetic PNG (96x96 solid color) used in AI acceptance test.
- No explicit, sexual, or restricted material used or generated.
- No external datasets acquired or introduced.

## 4. Evaluation scripts

- tools/browser_smoke.py: runs the extension in Chrome/Edge, executes selftest, reports latency and verdicts.
- tools/browser_ai_acceptance_test.py: runs model-backed acceptance checks, reports runtime metrics.
- tools/browser_model_free_test.py: runs model-free build checks.
- tools/sprint30_qualification_results.json: machine-readable Sprint 30 results.
- tools/sprint31_remediation_results.json: machine-readable Sprint 31 results.

## 5. Metrics classification

See AI_METRICS_AND_LIMITATIONS.md for the full classification. Summary:
- Software correctness metrics: Verified.
- Consistency metrics: Verified.
- Detection accuracy metrics: NOT ESTABLISHED (no ground truth).
- Threshold optimality: Not independently verified (thresholds are from model provider metadata, not tuned on project data).

## 6. Restrictions

- No explicit sexual material acquired or generated.
- No external datasets.
- No model weight or architecture changes.
- No threshold manipulation.
- No fabricated ground-truth labels.
- Synthetic testing is not represented as real-world accuracy.