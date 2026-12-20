# AI V2 Acceptance Matrix

Date: 20 December 2026

Every task labelled PASS / FAIL / BLOCKED / NOT RUN / NOT APPLICABLE. Every PASS references evidence.

| Gate | Requirement | Status | Evidence |
|---|---|---|---|
| G1 | Cross-browser AI reliability | PARTIAL | `SPRINT7_EDGE_RELIABILITY_RECONCILIATION.md` (Edge aggregate criterion 22 FAIL, reconciled as harness infrastructure) |
| G2 | Owen XS metadata independently verified | BLOCKED | `OWEN_XS_METADATA_VERIFICATION.md` (no artifact) |
| G3 | Owen experimental provider integration validated | PASS (mocked, real provider exercised) | `SPRINT7_OWEN_PROVIDER_CONFORMANCE_REPORT.md` (24/24) |
| G4 | Model-independent architecture demonstrated | PASS | `AI_V2_MODEL_INDEPENDENT_ARCHITECTURE_REPORT.md` |
| G5 | Independent accuracy evaluation completed | NOT RUN | `AI_V2_MODEL_EVALUATION_PLAN.md` |
| G6 | Model and training-data rights established | BLOCKED | `AI_V2_MODEL_RIGHTS_AND_PROVENANCE_REPORT.md` |
| G7 | Security, privacy, repository exposure reviewed | PARTIAL | `AI_V2_REPOSITORY_EXPOSURE_AND_SECURITY_REPORT.md` |
| G8 | Reproducible public AI package | NOT RUN | licensing blocked |

A public AI release is NO-GO if any mandatory gate remains unresolved. Current: multiple gates unresolved → NO-GO.

Sprint 9 update: Harness V2 implemented (`tools/model_qualification_harness_v2.mjs`) with 40/40 regression tests; experimental classification contract v2 with 24/24 tests; NotSoSafety Nano selected as PRIMARY RESEARCH CANDIDATE; Celarvel as SECONDARY; no weights downloaded or bundled; production and V0.15.0 unchanged.

Sprint 10A update: fail-closed contract and harness hardening; 25 regression assertions.

Sprint 10B update: machine-readable manifests (`manifests/notsosafety-nano-v5.1.json`, `manifests/celarvel-nsfw-filter-1.0.json`); deterministic decision engine (`tools/candidate_decision_engine.mjs`); experimental adapter (`extension/candidate_adapter_experimental.js`); end-to-end integration test (33 assertions); decision engine tests (34 assertions). NotSoSafety state QUALIFICATION_BLOCKED; Celarvel state NOT_QUALIFIED. No production approval.