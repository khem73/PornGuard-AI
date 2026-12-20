# Sprint 5 Engine Architecture and Fixes

## Detection path

DOM discovery -> media eligibility -> queue -> background routing -> offscreen inference -> ONNX/WASM execution -> output decoding -> classification -> policy -> blur/hide -> activity reporting.

## Key modules

- `extension/content.js`: DOM discovery, media eligibility, caching, retry, video sampling, blur/hide.
- `extension/background.js`: fetch, queue routing, offscreen management, memory cache, activity.
- `extension/offscreen.js`: ONNX session, inference, decoding.
- `extension/activity.js`: counters and normalization.
- `extension/ai_status.js`: runtime status.
- `extension/policy.js`: verdict and evidence validation.
- `extension/rules.js`: declarative net request rules.
- `extension/queue.js`: queue helpers.

## Fixes applied in Sprint 5

- `tools/fake_dom.mjs`: `document.contains()` now reflects attachment/removal instead of always true.
- `tools/verify_final_dev_build.py`: `buildZipSha256` now recorded and matches `zipSha256`.

## Existing architecture notes

- `busy` is transient backpressure, not a safe verdict. Content and video paths retry on next sweep/tick.
- Cache key is URL string; repeated URLs share one in-flight request via `pending` map.
- Memory cache stores flagged URLs on disk with 30-day expiry and 5000-item limit.
- Offscreen document recreates on restart via `ensureOffscreen`.

## Known gaps

- Full 100-image E2E not run this sprint.
- Multi-video fairness E2E not run this sprint.
- Chrome separate verification not run this sprint.
