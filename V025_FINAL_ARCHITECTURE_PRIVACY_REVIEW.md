# PornGuard AI V025 — Final Architecture and Privacy Review

Date: 18 December 2026
Status: REVIEWED. No model integration, no remote inference, no telemetry.

## 1. Normalized evidence and page data

- `extension/evidence.js` contains `provider`, `model`, `modelVersion`,
  `status`, `type`, `category`, scores, `classes`, `regions`, `inputDims`,
  `provenance`, `error`.
- No page URL, tab id, hostname, timestamp or browsing history is part of
  the evidence schema. Test adapter provenance contains only static
  adapter metadata.
- Regions (boxes + class scores) stay inside the extension message path and
  are not written to the remembered-verdict cache. The cache stores only
  versioned scores, verdict, model identity and timestamp keyed by media URL
  (existing behaviour).

## 2. Diagnostics and logging

- `extension/diagnostics.js` and `tools/v020_diagnostic_privacy.mjs` were
  not changed. Diagnostics report categories/counts, not raw model scores
  or URLs.
- No console logging of evidence, scores or URLs was added to production
  code.

## 3. Model-free mode and network

- `ai_config.js` still selects `nudenet-320n` for the full build. The
  model-free dev build generator replaces it with `provider:"none"`.
- Model-free path returns `ai-unavailable` before any fetch, offscreen
  creation or message to offscreen (`model_free_bg_test.mjs` and
  `model_free_build_test.py`).
- No new network request was added. `tools/v025_pipeline_harness.mjs` and
  adapters are test/research files only; they make no network calls.
- No analytics, telemetry, advertising, paid service or remote inference
  was added.
- Images and page data stay on the device: background fetches the image
  from its original host and passes bytes to the local offscreen model.
  Nothing is uploaded to PornGuard servers.

## 4. Test-only isolation

- Test provider source lives only inside
  `tools/v025_pipeline_harness.mjs` as a string written to a temp folder.
- `tools/v025_adapters.mjs`, `tools/v025_provider_conformance.mjs` and all
  v025 test scripts are under `tools/` and are not copied by `build.py`.
- `build.py` production package list now includes `evidence.js` and
  `queue.js`. Model-free dev build excludes `models`, `vendor`,
  `engine.js`, `model_nudenet.js`, `offscreen.js`, `offscreen.html`.
- `model_free_build_test.py`: PASS (60 PASS, 0 FAIL) — no `.onnx`, `.wasm`,
  `.mjs`, `.bin`, weight files, engine/offscreen files, no test adapters,
  no release ZIP. Frozen v0.14.1 model SHA and ZIP SHA unchanged.
- `build_required_files_test.py`: PASS (57 PASS, 0 FAIL).
- No production test switch or hidden provider was added to
  `extension/ai_config.js` or settings.
