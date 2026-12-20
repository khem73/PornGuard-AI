# Sprint 9 Final Engineering Report

Date: 20 December 2026

Branch: `feature/ai-v2-qualification-acceleration-sprint9`

Baseline HEAD: `179ce7130d042705fb44f978e6d1b6a2eba13b37` (Sprint 8)

## 1. Deliverables

1. `tools/model_qualification_harness_v2.mjs` — formal manifest, hard identity gates, four output semantics, dynamic dimensions, input/output validation.
2. `tools/model_qualification_harness_test.mjs` — 40 distinct assertions, mocked sessions, no model download.
3. `extension/classification_contract_v2.js` — experimental model-neutral contract (detection, multiclass, multilabel, failure, unknown).
4. `tools/classification_contract_v2_test.mjs` — 24 assertions.
5. `MODEL_CANDIDATE_FINAL_EVIDENCE_MATRIX.md` — NotSoSafety primary, Celarvel secondary, rights ledger.
6. `AI_V2_ACCEPTANCE_MATRIX.md` — updated with Sprint 9 status.

## 2. Test results

| Suite | Result |
|---|---|
| Harness V2 | 40 passed, 0 failed |
| Classification contract V2 | 24 passed, 0 failed |
| Owen adapter | 28 passed, 0 failed |
| Owen conformance | 24 passed, 0 failed |
| Owen preprocessing parity | 16 passed, 0 failed |

## 3. Verification

- Production files (`evidence.js`, `policy.js`, `provider_factory.js`, `engine.js`, `ai_config.js`, `offscreen.js`) unchanged (git diff empty).
- Owen remains experimental and unregistered.
- V0.15.0 package unchanged.
- No model weights downloaded or committed.
- No paid services or licence purchases.

## 4. Candidate decision

- PRIMARY RESEARCH CANDIDATE: NotSoSafety Nano (Apache-2.0, documented provenance, opt-out, per-image credits).
- SECONDARY RESEARCH CANDIDATE: Celarvel NSFW Filter 1.0.
- No candidate is production-approved.

## 5. Remaining blockers

- Real inference gate: BLOCKED (no owner-authorised artifact).
- Accuracy evaluation: NOT RUN.
- Rights: BLOCKED for NudeNet/Owen; NotSoSafety/Celarvel documented but not legally cleared for redistribution.
- Public AI release: NO-GO.