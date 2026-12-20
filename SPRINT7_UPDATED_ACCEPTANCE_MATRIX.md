# Sprint 7 Updated Acceptance Matrix

Date: 20 December 2026

Branch: `feature/ai-v2-owen-correctness-sprint7`

Every result labelled PASS / FAIL / BLOCKED / NOT RUN / NOT VERIFIED.

## Eight-gate status (updated)

| Gate | Requirement | Status | Evidence |
|---|---|---|---|
| G1 | Cross-browser AI reliability | PARTIAL | `SPRINT7_EDGE_RELIABILITY_RECONCILIATION.md` (criterion 22 Edge aggregate FAIL, reconciled as harness infrastructure) |
| G2 | Owen XS metadata independently verified | NOT VERIFIED | `SPRINT7_PREPROCESSING_AND_METADATA_REPORT.md` (README-level only; no artifact) |
| G3 | Owen experimental provider integration validated | PASS (mocked, real provider exercised) | `SPRINT7_OWEN_PROVIDER_CONFORMANCE_REPORT.md` (24/24) |
| G4 | Model-independent architecture demonstrated | PASS | `AI_V2_MODEL_INDEPENDENT_ARCHITECTURE_REPORT.md` |
| G5 | Independent accuracy evaluation completed | NOT RUN | `AI_V2_MODEL_EVALUATION_PLAN.md` |
| G6 | Model and training-data rights established | BLOCKED | `AI_V2_MODEL_RIGHTS_AND_PROVENANCE_REPORT.md` |
| G7 | Security, privacy, repository exposure reviewed | PARTIAL | `AI_V2_REPOSITORY_EXPOSURE_AND_SECURITY_REPORT.md` |
| G8 | Reproducible public AI package | NOT RUN | licensing blocked |

## Sprint 7 acceptance conditions

| # | Condition | Status |
|---|---|---|
| 1 | Owen pinned ONNX contract correctly represented | PASS (documentation level) |
| 2 | Double-softmax and input-scaling discrepancies resolved | PASS |
| 3 | Invalid output shapes and malformed inputs rejected | PASS |
| 4 | NSFL no longer combined into adult explicit risk | PASS |
| 5 | Uncertainty and unsupported predictions remain explicit | PASS |
| 6 | Actual experimental provider exercised by new mocked conformance test | PASS |
| 7 | Invalid factory configurations rejected for correct reason | PASS |
| 8 | Sprint 6 reporting contradictions reconciled | PARTIAL |
| 9 | Production isolation independently verified | PASS |
| 10 | All modified-code regressions pass | PASS |

## Public AI release

NO-GO. Multiple gates unresolved. No weights downloaded or bundled. No production merge. Published V0.15.0 beta unchanged.