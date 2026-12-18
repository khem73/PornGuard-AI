# V026 Provider Registration Standard

Status: active engineering standard. No real-model candidate is authorized for
production registration by this document.

A provider is production-ready only when it passes **all** steps below. A
provider whose initialization succeeds is not production-ready.

## 1. Contract

Every adapter must return a provider object accepted by
`validateProviderDescriptor()` in `extension/provider_factory.js`:

- `id` - provider identity string (same as configured provider id).
- `model` - model identity string.
- `modelVersion` - model version string.
- `evidenceSchema` - must be `pornguard-evidence/1`.
- `capabilities` - object with at least `input` and `output` strings.
- functions: `load`, `classify`, `dispose`, `isReady`, `isLoading`.

`classify()` must return a result with normalized evidence from
`extension/evidence.js`. Invalid, unknown, unsupported or error results must
never become SAFE.

## 2. Mandatory conformance

Run the V026 suite (`runMandatoryConformance` in
`tools/v026_provider_conformance.mjs`) against the real shared modules
(`evidence.js`, `policy.js`, `queue.js`, `provider_factory.js`). Required checks:

| Area | Required checks |
| --- | --- |
| Metadata | valid descriptor, id, model, model version, evidence schema, capabilities |
| Initialization | success, repeated init, missing provider, invalid config, init failure, unsupported model version |
| Inference | safe, explicit, suggestive, unknown, malformed, invalid score, unsupported class, wrong dimensions, missing evidence, errors |
| Lifecycle | dispose, reinitialize, timeout, delayed response, stale result, queue saturation, error recovery, duplicate request |
| Evidence/policy | valid evidence, unsupported schema, unknown provider, model mismatch, unsupported version, invalid score, invalid bounding box, invalid dimensions, unknown/unsupported never SAFE |

The conformance suite is part of `tools/run_validation.py`.

## 3. Adapter acceptance gate

`evaluateAdapterAcceptanceGate()` in `tools/v026_provider_conformance.mjs`
checks records for each registered provider:

- provider record exists;
- `conformanceTest: true`;
- `passed: true`;
- `metadataOk` is not false;
- a record marked `productionReady: true` must have a passing conformance test.

An adapter without a conformance test fails the gate. Focused gate tests are in
`tools/v026_adapter_gate_test.mjs` and run in validation.

## 4. Browser compatibility

The adapter must be exercised in a temporary Edge extension build through real
extension messaging (content/extension page -> background -> offscreen ->
factory -> queue -> provider -> evidence/policy -> response). Use
`tools/browser_provider_pipeline_test.py` as the reference harness. Document
every simulated component.

## 5. Rights and distribution gate

Separately from technical conformance, complete
`V026_MODEL_INTEGRATION_APPROVAL_GATE.md` section B:

- source-code licence documented;
- model-weight licence documented;
- ONNX export rights documented;
- dataset provenance investigated;
- redistribution rights established for the intended use;
- attribution obligations documented;
- intended distribution route reviewed.

Technical pass + rights pass are both required. Do not claim legal clearance.

## 6. Registration mechanics

1. Keep research adapters and synthetic providers under `tools/`.
2. Add one static entry to `APPROVED_PROVIDERS` in
   `extension/provider_factory.js` (`id`, `model`, `modelVersion`,
   `evidenceSchema`, `capabilities`, static `load: () => import("./...")`).
3. Do not add message-, page- or setting-controlled provider ids or dynamic
   import paths.
4. Change `extension/ai_config.js` only in a separately authorized production
   integration commit. Default stays NudeNet until then.
5. Add any new runtime module to `REQUIRED_IN_PACKAGE` in `build.py` and its
   dev/model-free ignore rules if model-specific. Add tests to
   `tools/run_validation.py`.
6. Do not add weights to the repository or package without approval. No
   public release ZIP in V026.

## 7. Registration checklist

- [ ] Provider descriptor valid and metadata matches registry entry.
- [ ] Mandatory conformance passes with 0 failures.
- [ ] Adapter acceptance gate passes.
- [ ] Edge temporary-build pipeline test passes.
- [ ] Preprocessing and golden parity verified for the adapter.
- [ ] Error/timeout/unknown/unsupported paths fail closed.
- [ ] Technical approval section A complete.
- [ ] Rights approval section B complete.
- [ ] No new telemetry, permissions, remote inference or weight downloads.
