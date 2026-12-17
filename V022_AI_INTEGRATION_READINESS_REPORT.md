# PornGuard AI V022 — AI Integration Readiness Report

Date: 17 December 2026
Status: RESEARCH ONLY. No candidate legally cleared. No model integrated.

## 1. Is the existing architecture genuinely model-independent?

PARTIALLY VERIFIED. The adapter -> normalized result -> shared policy -> browser response design is sound and provider-neutral in offscreen.js. But production code still imports model_nudenet.js directly and AI_CONFIG.provider is hardcoded to nudenet-320n. A new provider requires edits to ai_config.js and offscreen.js import branch. Not fully plug-and-play yet.

## 2. Which production files remain NudeNet-specific?

- extension/ai_config.js: provider nudenet-320n, labelCount 18, model file path.
- extension/model_nudenet.js: NudeNet preprocessing, LABELS, NMS, classifyTensor.
- extension/engine.js: INPUT=320, LABELS (18 NudeNet labels), toTensorFromRGBA (BGR), postprocess, NMS.
- extension/policy.js: EXPLICIT_CLASSES/SUGGESTIVE_CLASSES are NudeNet label names; scoreVerdict assumes NudeNet labels. (Shared policy is partly NudeNet-coupled via label names.)
- extension/offscreen.js: dynamic import of model_nudenet.js only.

## 3. Can Owen XS fit behind the provider contract?

VERIFIED (research). Output [1,3] softmax, labels NSFL/NSFW/SFW. Adapter exists (owen_scoring.py/.js). Maps to risk scores. Near-tie -> uncertain. Fail-closed. Fits contract.

## 4. Can NotSoSafety Nano fit behind the provider contract?

VERIFIED (research). Output [batch,4] sigmoid, 4 labels. Multilabel adapter required. Fits contract with new adapter. Preprocessing parity and tiling remain PARTIALLY VERIFIED.

## 5. What modifications are required per candidate?

- Owen XS: new model_owen.js adapter; ai_config entry; offscreen import branch; versioned memory records; policy mapping (research only).
- Nano: new model_nano.js adapter; letterbox preprocessing; tiling; versioned records; policy for multilabel.
- Both: clear legal gate before any integration.

## 6. What tests must every future provider pass?

- Load/init success and failure; ready state; classify safe/explicit/suggestive; unavailable; timeout; malformed/invalid score/nan; disposed; repeated init/dispose; queue saturation; stale result guard; cached validation; 100+ deterministic calls; concurrency.

## 7. Is any AI candidate ready for production integration?

NO. All candidates have unresolved licensing. Status: BLOCKED (legal). Technical readiness is PARTIALLY VERIFIED for Owen XS and Nano.

## 8. What work can proceed without licensing clearance?

- Provider contract and mock provider (done).
- Adapter compatibility research (done).
- Benchmark methodology (done).
- Privacy review (done).
- Test infrastructure (done).

## 9. What remains blocked by model rights?

- All model integration, weight redistribution, production thresholds, and store submission. NudeNet rights unresolved (AGPL vs MIT). Owen/NotSoSafety training-data rights unresolved (fair use).

## 10. Smallest safe next step

Continue model-independent engineering: refactor policy.js to remove NudeNet label coupling behind an adapter interface, and keep model-free build as default. Do not select or integrate a model until legal clearance.

## Statuses used

VERIFIED, PARTIALLY VERIFIED, NOT TESTED, NOT MEASURED, UNRESOLVED, BLOCKED.
No candidate declared legally cleared.
