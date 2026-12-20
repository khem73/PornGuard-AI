# Sprint 7 Engineering Report — Owen XS Correctness, Provider Conformance & AI Reliability Gate Closure

Date: 20 December 2026

Branch: `feature/ai-v2-owen-correctness-sprint7` (from `2e2b0fc454210d8eca8aee169be5da44b9f4c1cc`)

Status: EXPERIMENTAL ENGINEERING SPRINT — NOT A PRODUCTION INTEGRATION OR PUBLIC RELEASE

## 1. Summary

The Owen XS experimental integration was corrected against the pinned ONNX contract. Duplicate normalization and duplicate softmax were removed. NSFL is no longer combined into an invented explicit probability. Evidence is emitted with status `unknown` because no approved PornGuard policy mapping exists. A real-provider conformance test and a preprocessing parity test were added. The experimental factory was hardened. Sprint 6 Edge reliability contradictions were reconciled. Production files, the published V0.15.0 beta and the NudeNet provider are unchanged.

## 2. Changed files

- `extension/engine_owen_xs.js` — preprocessing, validation, policy mapping, evidence.
- `extension/model_owen_xs.js` — DI seam, corrected preprocessing, input/output validation, no softmax.
- `extension/provider_factory_experimental.js` — strict descriptor and config validation.
- `tools/owen_xs_adapter_test.mjs` — updated expectations.
- `tools/owen_xs_provider_integration_test.mjs` — updated expectations.
- `tools/owen_xs_provider_conformance_test.mjs` — new real-provider conformance test.
- `tools/owen_xs_preprocessing_parity_test.mjs` — new preprocessing parity test.
- Reports listed in section 12 of the sprint brief.

## 3. Frozen baseline compliance

- Starting commit preserved: `2e2b0fc454210d8eca8aee169be5da44b9f4c1cc`.
- Existing experimental branch preserved as a reviewable checkpoint.
- No production merge. No production factory change. No NudeNet config change.
- No model weights downloaded or bundled. No V0.15.0 change. No tag change.

## 4. Test results

| Suite | Result |
|---|---|
| Owen XS adapter (`tools/owen_xs_adapter_test.mjs`) | 28/28 PASS |
| Owen XS provider integration (`tools/owen_xs_provider_integration_test.mjs`) | 46/46 PASS |
| Owen XS provider conformance (`tools/owen_xs_provider_conformance_test.mjs`) | 24/24 PASS |
| Owen XS preprocessing parity (`tools/owen_xs_preprocessing_parity_test.mjs`) | 16/16 PASS |
| Policy (`tools/policy_test.mjs`) | 127/127 PASS |
| Evidence (`tools/v024_evidence_test.mjs`) | 6/6 PASS |
| V026 provider factory (`tools/v026_provider_factory_test.mjs`) | 50/50 PASS |
| V026 provider conformance (`tools/v026_provider_conformance_test.mjs`) | 281/281 PASS |
| V026 adapter gate (`tools/v026_adapter_gate_test.mjs`) | 9/9 PASS |
| Model-free background (`tools/model_free_bg_test.mjs`) | 33/33 PASS |

Commands: `bun tools/<file>.mjs` (Freebuff Bun). No assertions weakened.

## 5. Correctness changes

- Preprocessing: bilinear resize to 224x224 (stretch, no letterboxing), RGB, NCHW, float32, raw 0-255. No `/255`. No duplicate normalization.
- Softmax not applied; output is already softmax from the graph. Output validated for range and sum.
- Input buffer length, width, height and channel count validated.
- Expected input name validated (`image`).
- Output tensor dimensions and element count validated; unexpected shapes rejected.
- Class order preserved as `NSFL, NSFW, SFW` from pinned metadata (NOT VERIFIED without artifact).
- NSFL, NSFW, SFW kept independent. No combined risk. `riskFromProbabilities` returns `null`.
- No fabricated suggestive score. Evidence status `unknown` with `policy-not-approved`. Cannot become safe.

## 6. Metadata verification status

Direct ONNX protobuf inspection was not performed (no weights downloaded). README-level verification confirms input name, dimensions, tensor shape/type, pixel range, resize method, normalization/softmax baked in, and label order. Metadata requiring artifact inspection remains NOT VERIFIED. See `SPRINT7_PREPROCESSING_AND_METADATA_REPORT.md`.

## 7. Compatibility proposal (three-class classifier)

A separate proposal is recorded in `AI_V2_MODEL_INDEPENDENT_ARCHITECTURE_REPORT.md` (existing) and summarized here:

- NSFW classification: represented as a separate class probability, not combined with NSFL.
- NSFL: separate out-of-scope category (gore), never mapped to adult explicit.
- SFW confidence: evaluated against its own threshold, not derived from NSFW/NSFL.
- Ambiguous predictions: status `unknown` until thresholds are approved; never safe.
- False-positive/false-negative risk: requires governed evaluation before any threshold approval.
- Current evidence schema: sufficient to preserve class probabilities; a new mapping requires compatibility tests and separate review. No production `policy.js` or `evidence.js` change was made.

## 8. Sprint 6 Edge reconciliation

See `SPRINT7_EDGE_RELIABILITY_RECONCILIATION.md`. Criterion 22 (full Edge three-run set under 5 minutes end-to-end) originally FAIL. The 100-image workload per run passed (12.84-43.87 s). The aggregate failure was caused by test-harness browser-profile lock retries, not extension runtime failure. Original and rerun status documented. G1 is not marked PASS while this criterion is open; see updated acceptance matrix.

## 9. Licensing and provenance

Unchanged and still BLOCKED. See `AI_V2_MODEL_RIGHTS_AND_PROVENANCE_REPORT.md` and `LICENSING_GATE_DECISION.md`. Draft rights-holder questions are prepared but not posted. No licence purchase. No public distribution.

## 10. Security and build boundaries

- Owen remains experimental only; not in production allowlist.
- NudeNet production configuration unchanged.
- Model-free fallback unchanged.
- Public beta package unchanged.
- No candidate weights in Git.
- No dynamic provider selection exposed to pages.
- Invalid output never produces safe.
- Model-unavailable state explicit.
- Experimental build selection cannot silently change a production build.

## 11. Remaining blockers

- Direct artifact metadata verification (NOT VERIFIED).
- Real ONNX runtime execution and accuracy (NOT RUN).
- Licensing and training-data rights (BLOCKED).
- Governed evaluation (NOT RUN).
- Edge aggregate rerun (NOT RUN in this session).

## 12. Final acceptance conditions

1. Owen pinned ONNX contract correctly represented — PASS (documentation level).
2. Double-softmax and input-scaling discrepancies resolved — PASS.
3. Invalid output shapes and malformed inputs rejected — PASS (tests).
4. NSFL no longer combined into adult explicit risk — PASS.
5. Uncertainty and unsupported predictions remain explicit — PASS.
6. Actual experimental provider exercised by new mocked conformance test — PASS.
7. Invalid factory configurations rejected for correct reason — PASS.
8. Sprint 6 reporting contradictions reconciled — PARTIAL (report provided; rerun not executed).
9. Production isolation independently verified — PASS.
10. All modified-code regressions pass — PASS.