# Sprint 8 Final Engineering Report

Date: 20 December 2026

Branch: `feature/ai-v2-sprint8-qualification`

## 1. Phase 0 — Sprint 7 verification

- Sprint 7 branch pushed: `feature/ai-v2-owen-correctness-sprint7` at `fb5bab879579151e3b1a7a8da5978af54e4d959c`.
- Parent SHA: `2e2b0fc454210d8eca8aee169be5da44b9f4c1cc`.
- Production files unchanged (policy.js, evidence.js, provider_factory.js, engine.js, ai_config.js).
- NudeNet config and V0.15.0 unchanged.
- Test commands verified in Sprint 7 (all pass).

## 2. Deliverables produced

1. `SPRINT8_FINAL_ENGINEERING_REPORT.md` (this file)
2. `MODEL_CANDIDATE_QUALIFICATION_MATRIX.md`
3. `CLASSIFICATION_ARCHITECTURE_V2.md`
4. `MODEL_QUALIFICATION_HARNESS_REPORT.md`
5. `REAL_INFERENCE_ACCEPTANCE_REPORT.md`
6. `AI_ACCURACY_EVALUATION_READINESS.md`
7. `BROWSER_AI_INTEGRATION_DESIGN_V2.md`
8. `SPRINT7_UPDATED_ACCEPTANCE_MATRIX.md` (updated for Sprint 8 context)

## 3. Performance and resource budget (measured/theoretical)

Only measured values from Sprint 6 are available. Candidate model numbers are from model cards and are NOT measured by us.

| Item | Value | Source |
|---|---|---|
| NudeNet 100-image p50 (Edge) | ~295 ms | Sprint 6 measured |
| NudeNet 100-image p95 (Edge) | ~435 ms | Sprint 6 measured |
| Queue limit | 8 (unchanged) | code |
| Owen XS file size | 13.1 MB | model card |
| NotSoSafety Nano fp16 size | 10.2 MB | model card |
| Celarvel size | not stated | model card |
| Desert Ant size | not stated | model card |

Use measured results rather than theoretical parameter counts before any approval.

## 4. Rights and distribution

Unchanged and BLOCKED. No public model-containing package. No licence purchase. Draft rights-holder questions prepared but not posted.

## 5. Status summary

| Gate | Status |
|---|---|
| G1 Cross-browser AI reliability | PARTIAL |
| G2 Owen XS metadata | NOT VERIFIED |
| G3 Provider integration | PASS (mocked, real provider exercised) |
| G4 Model-independent architecture | PASS |
| G5 Accuracy evaluation | NOT RUN |
| G6 Rights | BLOCKED |
| G7 Security/exposure | PARTIAL |
| G8 Reproducible public AI package | NOT RUN |

Public AI release: NO-GO. No production merge. No weights downloaded or bundled. Published V0.15.0 unchanged.