# PornGuard AI V025 — Final Provider Readiness Report

Date: 18 December 2026
Branch: `v025-provider-conformance`

## Answers

1. **Is normalized evidence used throughout the real production inference
   path?**
   Yes. `model_nudenet.js` builds evidence via `engine.evidenceFromLabels`,
   validates it, `offscreen.js` validates it again, `background.js`
   requires valid evidence and derives the verdict through
   `policy.verdictFromEvidence`. Missing/invalid evidence is an error.
   Verified by `v025_pipeline_test.mjs` (real background/offscreen) and
   unit tests.

2. **Is shared policy fully independent of NudeNet-specific labels?**
   Yes. `policy.js` contains thresholds, `verdictFromEvidence` and score
   validation only. NudeNet class sets and scoring stay in `engine.js`.
   Test checks `policy.js` has no `FEMALE_BREAST`/`EXPLICIT_CLASSES`.

3. **Can different model architectures use the evidence schema without
   policy changes?**
   Yes for the interface: detection (NudeNet), classification (Owen XS),
   multilabel (Nano) and an invented synthetic provider produce valid
   evidence through their own adapters. `policy.js` was not changed for
   them. Owen and Nano use `status:"unknown"` because their product
   thresholds/policy are not approved; they cannot reach SAFE.

4. **Does the mock provider exercise actual shared production code?**
   Yes. `v025_provider_conformance.mjs` uses the real `evidence.js`,
   `policy.js`, `queue.js`; `v025_pipeline_harness.mjs` runs the real
   `background.js`, `offscreen.js`, `queue.js`, `evidence.js`, `policy.js`
   with only `model_nudenet.js` replaced in a temporary test build.

5. **Does the integration harness exercise actual production messaging?**
   It exercises the real background and offscreen message handlers,
   `askOffscreen`/`sendResponse`, shared queue and validation chain.
   Simulated parts: chrome APIs, `fetch`, offscreen page `window`, and the
   content-script side (content DOM tests run separately in Bun/Edge).

6. **Are queue and disposal behaviours reliable?**
   In the tested harness: serial queue ordering (max active 1), saturation
   returns `busy` and drains to length 0, dispose during pending inference
   does not hang and stale result is rejected, offscreen restart works,
   provider init failure recovers. Verified by pipeline/conformance tests.
   Real Edge lifecycle tests also run in the validation runner.

7. **Is the cache safe across model changes?**
   Yes. Records now carry `schemaVersion`, `provider`, `model`,
   `modelVersion`, 30-day expiry and are validated against the configured
   provider/model. Legacy, unknown-provider/model, wrong-schema, expired,
   corrupt and mismatched records are rejected and rescanned by the real
   background worker (`v025_cache_test.mjs` 9/9, `memory_test.mjs` all
   phases).

8. **Which parts remain specifically NudeNet-dependent?**
   `engine.js` (label order, class sets, NMS, tensor preprocessing,
   `evidenceFromLabels`), `model_nudenet.js` (ORT loading/preprocess and
   320 input), `ai_config.js` (provider selection), and the frozen model +
   runtime files. `offscreen.js` still imports `./model_nudenet.js`
   directly (dynamic import name), so selecting a real new provider needs
   a small provider-loading change there plus `ai_config.js`. Content,
   policy, background orchestration and evidence schema need no NudeNet
   knowledge.

9. **Is any real candidate ready for a controlled integration
   experiment?**
   No. Passing synthetic adapter tests does not make a provider
   production-ready. Owen XS, NotSoSafety Nano, Marqo, NudeNet and all
   other candidates remain licensing/provenance blocked (see
   `V024_MODEL_RIGHTS_GATE.md`, `tools/model_research/catalog.json`). No
   real model was selected or integrated in V025.

10. **What must happen before real integration?**
    - Written legal clearance for weight redistribution and
      training-data rights (Owen XS: training-data provenance unresolved;
      Nano: fair-use training data and preview status; NudeNet: unresolved
      AGPL/MIT).
    - Product decisions (gore/NSFL scope, suggestive band, user wording).
    - Governed evaluation dataset and calibrated thresholds distinct from
      NudeNet.
    - Preprocessing parity and Edge browser performance checks for the
      chosen model.
    - A provider selection change in `offscreen.js`/`ai_config.js` through
      an approved branch with conformance + real-browser tests.

## Verdict

The architecture is demonstrably model-independent at the evidence and
policy boundary. The NudeNet production path now uses normalized evidence
and retains golden decision parity (39 parity checks passed; one
intentional fail-closed correction for unknown labels). The architecture
is ready for a controlled integration experiment **after** the legal and
product gates above are cleared. No candidate is cleared now and no real
candidate was selected.
