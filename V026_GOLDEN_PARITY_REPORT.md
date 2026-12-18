# V026 Golden Parity and Policy Regression Report

## Commands and results

```
"${FREEBUFF_BUN:-bun}" tools/v025_golden_parity_test.mjs     # 39 passed, 0 failed
"${FREEBUFF_BUN:-bun}" tools/v024_golden_parity_test.mjs     # existing golden tests pass
"${FREEBUFF_BUN:-bun}" tools/v025_evidence_schema_test.mjs   # evidence schema tests pass
"${FREEBUFF_BUN:-bun}" tools/v026_cache_provider_change_test.mjs  # 37 passed, 0 failed
```

## Unchanged NudeNet defaults

- `extension/ai_config.js`: `provider: "nudenet-320n"`, `model: "nudenet-320n"`,
  `modelFile: "models/nudenet-320n.onnx"`, `runtimeDir: "vendor/ort/"`,
  `labelCount: 18`.
- `extension/policy.js` thresholds unchanged:
  `low [0.45, 0.75]`, `medium [0.3, 0.6]`, `high [0.18, 0.45]`.
- `extension/engine.js` preprocessing/output interpretation unchanged.
- `extension/model_nudenet.js` change is metadata/lifecycle fields only; the
  tensor preprocessing, label mapping, evidence generation and flat verdict
  fields are unchanged.

## Parity and fail-closed checks covered

Existing V025 golden parity (39 checks) plus V026 cache/provider tests verify:

- old/new verdict parity for existing valid NudeNet fixtures (exact verdict and
  score parity);
- threshold configuration unchanged;
- explicit and suggestive behaviours consistent;
- unknown labels (status `unsupported`) never become SAFE;
- invalid normalized evidence fails closed (invalid score, dims, regions,
  schema, provider/model/version);
- evidence/verdict mismatch rejected;
- cached evidence validated through `validateEvidence` with known provider,
  expected model and allowed model version;
- model identity and model version must match stored cache identity;
- provider errors never become safe.

## Intentional tightening (documented)

`rememberedVerdict()` in `extension/policy.js` now also requires the stored
`verdict` to equal the verdict recomputed from the stored scores under the
current sensitivity thresholds. Previously a stored record whose verdict no
longer matched current thresholds could be returned. Now such a record returns
`invalid-record`, is dropped by background.js, and the image is rescanned.

- No fresh-scan (NudeNet) verdict semantics change; golden parity remains 39/39.
- No threshold values changed.
- Old/incompatible cached records are rejected and rescanned, never
  reinterpreted or silently changed to SAFE.
- Covered by `v026_cache_provider_change_test.mjs` ("record verdict must match
  current thresholds").

## Provider identity enforcement added

- `offscreen.js` validates evidence provider/model/modelVersion against
  `approvedProviderMetadata()` before returning a result.
- `background.js` validates evidence with `knownProviders`, `expectedModel` and
  `allowedVersions`, and memory records carry expected `modelVersion` in
  `memoryExpectation()`.
- `provider_factory.js` checks descriptor metadata matches the approved
  registry metadata.

No intentional change was made to fresh NudeNet decision behaviour.
