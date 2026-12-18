# V026 Provider Compatibility Report

No new real AI model was integrated or downloaded. All research adapters live
under `tools/` and use synthetic outputs.

## A. NudeNet 320n (production, unchanged default)

- `extension/ai_config.js`: unchanged - provider `nudenet-320n`, model
  `nudenet-320n`, modelFile `models/nudenet-320n.onnx`, runtimeDir
  `vendor/ort/`, labelCount 18.
- `extension/model_nudenet.js`: added provider metadata only (`id` via
  `NUDENET_PROVIDER`, `model` via `NUDENET_MODEL`, `modelVersion` via
  `NUDENET_MODEL_VERSION`, `evidenceSchema`, `capabilities`). Preprocessing,
  label interpretation, thresholds and evidence output path are unchanged.
- Registered in `extension/provider_factory.js` as the only approved provider
  with a static local import (`() => import("./model_nudenet.js")`).
- Synthetic NudeNet conformance: 61 passed / 0 failed using real
  `evidenceFromLabels` and shared policy. Golden parity: 39 passed / 0 failed.
- Real ONNX browser behavior remains covered by existing Edge tests; V026 Edge
  provider pipeline test replaces only the provider module in a temp copy to
  exercise messaging deterministically.

## B. Owen XS (research only)

- Metadata and mapping reused from `tools/v025_adapters.mjs`
  (`owenProbabilitiesToEvidence`), model version revision
  `2b33625727f94d117e9896bec2521d8fa030caa2`.
- Synthetic adapter `createOwenSyntheticProvider()` in
  `tools/v026_adapters.mjs` implements the factory interface: `id owen-xs`,
  `model owen-xs`, classification capabilities, `evidenceSchema`.
- Mandatory conformance (research mode, evidence-only): 50 passed / 0 failed.
  Valid probabilities produce valid normalized evidence with status `unknown`;
  shared policy returns unknown-evidence, never SAFE.
- Not registered in `provider_factory.js`, not in `ai_config.js`, no weights
  downloaded.

## C. NotSoSafety Nano (research only)

- Mapping reused from `tools/v025_adapters.mjs` (`nanoOutputToEvidence`,
  `NANO_LABELS`, model version `v0.9-preview`).
- Synthetic adapter `createNanoSyntheticProvider()` uses the four-label output
  vector and implements the factory interface.
- Mandatory conformance (research mode): 50 passed / 0 failed. INT8 remains
  excluded pending quantization investigation; FP32/FP16 research metadata
  unchanged; Small not downloaded or integrated.
- Not registered in `provider_factory.js`, not in `ai_config.js`, no weights
  downloaded.

## D. Hypothetical synthetic-grid-v1

- `createHypotheticalSyntheticProvider()` in `tools/v026_adapters.mjs` uses
  `syntheticGridToResult()` for safe/explicit cases and a synthetic
  suggestive evidence record for the suggestive scenario, all through the
  shared evidence/policy modules.
- Mandatory conformance: 60 passed / 0 failed.
- Demonstrates that another model output shape can be adapted through an
  adapter without changing shared policy or content processing.
- Not registered in production.

## Factory compatibility

All four adapter types satisfy `validateProviderDescriptor()` and can be
created through the factory's dependency-injection seam in isolated tests
(`createProvider({config, loaders})`). Production offscreen calls the factory
with `{ config: AI_CONFIG }` only. A future approved model would require a new
static entry in `APPROVED_PROVIDERS`, an authorized `ai_config.js` change, and
passing conformance + browser + rights gates.
