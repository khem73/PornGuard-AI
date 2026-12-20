# Sprint 10B Final Engineering Report

Date: 20 December 2026

Branch: `feature/sprint10b-candidate-integration`

Starting SHA: `60edb914408dc31c9f085de85becf47d299f1f7d`
Final SHA: (see commit)

## 1. Deliverables

1. `manifests/notsosafety-nano-v5.1.json` — pinned revision `6abd93485426533ea38318e8459ed80584123588`, artifact SHA-256 `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`, verified input/output contract.
2. `manifests/celarvel-nsfw-filter-1.0.json` — pinned revision `24f2f47607015b06e3412e0b314bd920fcd3d993`, many fields UNVERIFIED (input/output/preprocessing/artifact hash).
3. `tools/candidate_decision_engine.mjs` — 14 mandatory gates, deterministic candidate state.
4. `extension/candidate_adapter_experimental.js` — NotSoSafety adapter (verified metadata), Celarvel blocked adapter.
5. `tools/candidate_decision_engine_test.mjs` — 34 assertions.
6. `tools/candidate_integration_e2e_test.mjs` — 33 assertions.
7. Updated `AI_V2_ACCEPTANCE_MATRIX.md`.

## 2. Test results

| Suite | Result |
|---|---|
| Harness V2 | 40 passed, 0 failed |
| Classification contract V2 | 48 passed, 0 failed |
| Sprint 10A regression | 25 passed, 0 failed |
| Candidate decision engine | 34 passed, 0 failed |
| Candidate integration E2E | 33 passed, 0 failed |
| Owen adapter | 28 passed, 0 failed |
| Owen conformance | 24 passed, 0 failed |
| Owen preprocessing parity | 16 passed, 0 failed |
| Evidence schema | 44 passed, 0 failed |
| Policy | 127 passed, 0 failed |
| Model-free bg | 33 passed, 0 failed |

## 3. Candidate decisions

- NotSoSafety Nano: QUALIFICATION_BLOCKED (rights review, inference, accuracy, browser performance, security not complete; class order unverified).
- Celarvel NSFW Filter 1.0: NOT_QUALIFIED (artifact hash, input/output/preprocessing unverified).
- No candidate PRODUCTION_ELIGIBLE.

## 4. What was genuinely exercised

- Real modules: manifests, decision engine, harness, adapter, contract, evidence, policy.
- Synthetic tensors and mocked ONNX sessions only.
- No model weights downloaded.

## 5. Remaining blocked gates

- Real inference: NOT_RUN.
- Independent accuracy: NOT_RUN.
- Rights review: BLOCKED.
- Browser performance: NOT_RUN.
- Security/privacy: NOT_RUN.
- Public AI release: NO-GO. Production unchanged. No merge.