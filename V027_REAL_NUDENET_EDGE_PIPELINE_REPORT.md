# V027 Real NudeNet Edge Pipeline Report

Tool: `tools/browser_real_nudenet_pipeline_test.py`
Command: `python tools/browser_real_nudenet_pipeline_test.py`
Result: **30 passed, 0 failed** (exit 0), real Microsoft Edge 159, temporary
profile, headless, harmless synthetic fixtures only.

## Build under test

- A throw-away full copy of `extension/` including `models/` and `vendor/`.
- Only `probe.html` is added for extension-page messaging. `manifest.json` is
  unchanged. No production file is changed.
- Real `extension/model_nudenet.js` (unchanged from V026), real
  `extension/provider_factory.js`, real `background.js`, `offscreen.js`,
  `queue.js`, `evidence.js`, `policy.js`, `engine.js`, content script and
  bundled ONNX Runtime Web 1.31.1 WASM.
- Real bundled weights `extension/models/nudenet-320n.onnx` (unchanged), SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- No model or provider was substituted in the main phase. No weights were
  downloaded.

## Host model metadata checks

| Check | Result |
| --- | --- |
| Bundled model SHA-256 equals frozen hash | pass |
| ONNX input: `images`, `tensor(float)`, `[batch, 3, height, width]` | pass |
| ONNX output: `output0`, `tensor(float)`, `[batch, 22, anchors]` | pass |
| Internal metadata: 18 labels, author `Ultralytics`, version `8.2.46`, license `AGPL-3.0 License (https://ultralytics.com/license)`, imgsz `[320, 320]` | pass |

The AGPL-3.0 metadata is provenance/rights evidence only; it does not grant
redistribution rights. See `V027_CURRENT_MODEL_RIGHTS_STATUS.md`.

## Full path exercised

Probe/content request -> background listener -> offscreen runtime ->
`provider_factory.js` -> real `model_nudenet.js` -> bundled ONNX Runtime Web
WASM -> bundled `nudenet-320n.onnx` -> NudeNet output interpretation ->
`engine.js` normalized evidence -> shared `evidence.js` validation ->
shared `policy.js` -> background validation -> response to page/content script.

## Results

| Area | Result |
| --- | --- |
| Extension load and rules ready | pass |
| `warmUp` loads real provider and model | pass (`ready: true`, offscreen `ms: 407` in this run) |
| Provider metadata | pass: provider/model `nudenet-320n`, modelVersion `v0.14.1`, evidenceSchema `pornguard-evidence/1`, labels 18, threads 1, modelFree false, unavailable null, runtime allowlisted true |
| 100 harmless fixture inference requests | pass: 100/100 returned a verdict |
| Valid normalized evidence | 100/100 (schema, provider, model, modelVersion, status `ok`, category/scores consistent) |
| Invalid or malformed results | 0 |
| Inference errors | 0 |
| Unknown / unsupported results | 0 / 0 |
| Every valid result agrees with shared policy boundary | 100/100 (verdict recomputed from scores and sensitivity equals returned verdict and evidence category) |
| Repeated-run stability | pass: each of 9 fixtures produced one signature over its repeated runs |
| Observed verdicts on synthetic fixtures | `safe`: 100 (see note below) |
| Latency in this test run (not the benchmark) | provider median 99 ms, max 193.3 ms; end-to-end wall median 102.6 ms |
| Background URL fetch path (`classify` on local fixture) | pass; real provider verdict |
| Undecodable image bytes | error response (`ai-failed`), never SAFE |
| Content-script page path (3 local images) | pass: scanned all 3, page marks agree with shared-policy verdicts, local requests observed |
| Offscreen close and provider disposal | pass |
| Reinitialization after offscreen close | pass: next request reloads real model and returns a valid verdict |
| Extension reload (worker + offscreen lifecycle) | pass: rules restore and new request returns a real-provider verdict |
| Initialization failure (separate copy with model file removed) | pass: `ai-failed` / reason `Failed to fetch`, no verdict; status `ready:false`, `unavailable:"Failed to fetch"`, provider still `nudenet-320n`, `modelFree:false`; never SAFE |

### Note on verdicts

All fixtures are harmless synthetic gradients/shapes/1x1 PNG. `safe` with zero
scores is expected and is **not** a claim of accuracy, recall, precision or
real-image detection quality. This test establishes runtime execution, model
loading, evidence integrity and policy-boundary behaviour.

## Simulated or narrowed components

- The initialization-failure phase uses a second throw-away copy where the
  model file is removed. Provider code and manifest are unchanged; this checks
  failed initialization reporting without downloading or changing weights.
- No adult websites, explicit images or external content collections were
  accessed. Local HTTP server only; fixtures are synthetic.
- Classification quality was not evaluated.

Report JSON is written to `tools/browser_real_nudenet_report.json` during the
run (generated, not a release artifact).
