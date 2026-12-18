# V026 Provider Factory Learning Guide

This guide explains the V026 provider factory using the actual code in this
repository.

## 1. What is a provider factory?

A provider factory is a small function that creates the image-analysis provider
for the configured model. In PornGuard AI it lives in
`extension/provider_factory.js`:

- `APPROVED_PROVIDERS` is a frozen map of approved provider ids to metadata
  and a static module loader. Today it has one entry: `nudenet-320n`.
- `approvedProviderMetadata(id)` returns a copy of `{id, model, modelVersion,
  evidenceSchema, capabilities}`.
- `validateProviderDescriptor(provider)` checks that a provider object has the
  required metadata and lifecycle methods.
- `createProvider({config})` reads the configured provider id, checks it is
  approved, loads the static module, calls its `createProvider()`, checks the
  descriptor and metadata, and returns the provider. **It does not call
  `load()`**; initialization stays explicit.

The factory separates:
1. creation (`createProvider`),
2. initialization (`provider.load()`),
3. readiness (`isReady()` / `isLoading()`),
4. classification (`classify()`),
5. disposal (`dispose()`),
6. recovery (offscreen creates a fresh provider after disposal).

## 2. Why does offscreen.js need a provider boundary?

`extension/offscreen.js` runs the AI outside the short-lived service worker.
Before V026 it imported `./model_nudenet.js` directly, so provider knowledge was
mixed with queueing, message handling, lifecycle and validation. With the
factory seam:

- `offscreen.js` only knows the provider interface and metadata.
- The only production call is `createRuntimeProvider({ config: AI_CONFIG })`.
- Provider-specific loading lives in `APPROVED_PROVIDERS`.
- A future approved model can be connected by adding an adapter and one static
  registry entry, without changing shared policy or the content pipeline.

No message, web page or extension setting can choose a provider id or module
path. Sender origin checks and extension-origin validation remain in
`offscreen.js`.

## 3. How is the existing NudeNet provider created?

In production: `ai_config.js` says `provider: "nudenet-320n"`. The factory finds
the frozen `APPROVED_PROVIDERS["nudenet-320n"]` entry, calls its static loader
`() => import("./model_nudenet.js")`, calls `module.createProvider()`, and
validates the returned object. `model_nudenet.js` returns:

```js
{
  id: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  evidenceSchema: "pornguard-evidence/1",
  capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
  load, classify, dispose, isReady, isLoading
}
```

`offscreen.js` then calls `await created.load()` and stores the instance. On
close it bumps a generation counter, calls `dispose()` once, and rejects any
in-flight result from the old generation as `stale-provider`.

## 4. How does dependency injection work in tests?

`createProvider` accepts an optional `options.loaders` map:

```js
const loaders = {
  "nudenet-320n": {
    id: "nudenet-320n",
    model: "nudenet-320n",
    modelVersion: "v0.14.1",
    evidenceSchema: "pornguard-evidence/1",
    capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
    load: async () => ({ createProvider: () => myTestProvider }),
  },
};

const provider = await createProvider({ config: AI_CONFIG, loaders });
```

Dependency injection means the test supplies the module loader instead of
loading the real browser model. Production `offscreen.js` never passes
`loaders`; only isolated Bun tests do. That is why there is no global test-only
override in production code.

## 5. Why is a mock provider useful?

The mock provider (`createConformingMockProvider` in
`tools/v025_provider_conformance.mjs`) and the synthetic V026 adapters return
deterministic results without weights, ONNX Runtime or a browser. They let us
test bad outputs (NaN score, wrong dimensions, missing evidence, malformed
objects, thrown errors, slow/timeout responses), lifecycle races and stale
results every time. They also test the real shared `evidence.js`, `policy.js`
and `queue.js`, so the safety checks are not mocked.

## 6. How do conformance tests protect future integrations?

Every future adapter must pass `runMandatoryConformance()` in
`tools/v026_provider_conformance.mjs`. It checks metadata, initialization,
invalid configuration, valid and invalid inference, unknown/unsupported
behaviour, disposal/reinit/stale/queue/recovery and evidence boundary rules.
Research-only adapters (Owen XS, Nano) run in evidence-only mode: their output
must be valid evidence and must never produce a numeric policy verdict.

The adapter acceptance gate (`evaluateAdapterAcceptanceGate`) fails any
registered provider without a conformance test or with a failed run.
Initialization success alone is never enough. See
`V026_PROVIDER_REGISTRATION_STANDARD.md`.

## 7. Why can't real AI models all use identical score mappings?

Each model has its own output format and meaning:

- NudeNet returns detection boxes and 18 labels. `engine.js` maps labels to
  explicit/suggestive scores.
- Owen XS returns three probabilities (safe/explicit/suggestive) with near-tie
  and exact-tie handling.
- Nano returns four multilabel probabilities with publisher thresholds; its
  evidence remains `unknown` for policy until approved.
- The hypothetical synthetic-grid model returns four cells; its adapter takes
  the maximum cell as a risk score.

Shared policy (`verdictFromScores`, `verdictFromEvidence`) expects normalized
evidence (`provider`, `model`, `modelVersion`, `schema`, status, scores,
category). The adapter converts model-specific output into evidence; policy does
not read model-specific labels. Each adapter needs its own conformance and
golden tests.

## 8. How does provider identity protect cache correctness?

The background stores remembered verdicts keyed by URL with
`{schemaVersion, provider, model, modelVersion, explicit_score,
suggestive_score, verdict, ts}`. `memoryExpectation()` derives the configured
provider/model/modelVersion from `approvedProviderMetadata()`.
`rememberedVerdict()` rejects a record when any identity, schema version,
expiry, score or recomputed-verdict check fails. Rejected records are deleted
and rescanned; scores are never converted from one model to another. Tests in
`tools/v026_cache_provider_change_test.mjs` prove old Owen/Nano/hypothetical
records are not reused for NudeNet.

## 9. Why is licensing approval separate from technical compatibility?

Technical compatibility means the code can load, run and produce safe
validated evidence in the browser. Licensing approval asks whether we may
legally redistribute the code, weights, ONNX export and derived data, and what
attribution is required. A model can pass every technical test and still be
blocked from distribution. V026 therefore requires two independent gates
(`V026_MODEL_INTEGRATION_APPROVAL_GATE.md`): technical approval and rights /
distribution approval. No V026 candidate has passed the rights gate.
