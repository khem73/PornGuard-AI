# V026 Edge Provider Pipeline Report

Tool: `tools/browser_provider_pipeline_test.py`
Command: `python tools/browser_provider_pipeline_test.py`
Result in V026 validation: **32 passed, 0 failed** (real Edge, temporary
profile, headless).

## Build under test

A throw-away copy of `extension/` is made in the temp folder:

- `model_nudenet.js` is replaced by a deterministic test provider defined in the
  test tool (`TEST_PROVIDER_SOURCE`); it is never part of `extension/`.
- `probe.html` is added for extension-page messaging.
- Large weights/runtime (`models/`, `vendor/`) are omitted because the test
  provider does not use them. `manifest.json` is not modified.
- All other production files (`background.js`, `offscreen.js`,
  `provider_factory.js`, `queue.js`, `evidence.js`, `policy.js`, `content.js`,
  `content.css`, settings/rules files) run unchanged.

## Pipeline exercised

Content script image request -> background message listener -> offscreen
document -> `provider_factory.js` -> shared queue -> test provider ->
normalized evidence -> shared evidence validation/policy -> background response
-> content-side response handling (blur/mark or retry/unmarked).

Also exercised from a real extension page (`probe.html`): `warmUp`,
`engineStatus`, `classifyData`, `classify` (local HTTP fetch), concurrent
requests, offscreen close.

## Real versus simulated/narrowed components

| Component | Status |
| --- | --- |
| Edge browser, temporary profile, temporary extension build | real |
| Extension messaging (`chrome.runtime.sendMessage`) between pages/background/offscreen | real |
| Content script request and response handling (image marking/blur/retry) | real (`content.js` on local fixture page) |
| Background listener, fetch, validation, policy response | real |
| Offscreen runtime, sender-origin check, factory, queue, disposal/lifecycle | real |
| Shared evidence validation and policy modules | real |
| Provider implementation | deterministic test provider (synthetic evidence) |
| ONNX Runtime / real NudeNet inference | not run in this test |
| Timeout scenario | provider rejects with timeout error; production has no separate inference timer |
| Browser service-worker restart | not exercised here; covered by `browser_lifecycle_test.py` |
| Images | synthetic harmless PNG bytes with ASCII marker suffixes on localhost |
| Network | local HTTP server only; browser DNS mapped to 127.0.0.1 |

This is not claimed as an entirely browser-real AI pipeline: the model
inference provider is synthetic in this test. The messaging, background,
offscreen, factory, queue, evidence/policy and content handling paths are real
Edge extension code.

## Scenario results

| Scenario | Result |
| --- | --- |
| Provider initialization via `warmUp` | pass; status `ready: true`, provider `nudenet-320n`, approved metadata, modelVersion `v0.14.1`, schema `pornguard-evidence/1` |
| Successful inference (safe/explicit/suggestive data URLs) | pass; verdicts and normalized evidence returned |
| URL fetch path (`classify` on local server image) | pass; explicit result |
| Repeated requests | pass; one provider instance/init count reused |
| Malformed result | pass; rejected, never safe |
| Missing evidence | pass; rejected |
| Evidence/verdict mismatch | pass; rejected |
| Invalid evidence score | pass; rejected |
| Invalid dimensions | pass; rejected |
| Unknown evidence | pass; never safe |
| Provider throw | pass; error response, never safe |
| Timeout error | pass; error response, never safe |
| Queue saturation (10 concurrent slow requests) | pass; at least one `busy`, all answered, busy never a verdict |
| Disposal during pending work (close offscreen while slow request pending) | pass; no old-provider safe/explicit/suggestive accepted (either error or fresh result from a new provider instance) |
| Offscreen recovery after disposal | pass; offscreen reopens, provider ready, new request safe |
| Failed initialization (AI unavailable) | pass; error, never safe |
| Recovery after unavailable | pass; safe again |
| Content explicit image | pass; marked `guardian-explicit`/blur |
| Content suggestive image | pass; marked `guardian-suggestive` |
| Content safe image | pass; stays unmarked |
| Content malformed/error image | pass; never safe-marked (retry path) |

Report JSON is written to `tools/browser_provider_pipeline_report.json` by
default (generated during validation; not a release artifact).
