# Sprint 3 Privacy and Security Report

## Data flow audit

- Captured frames are not uploaded: `classifyUrl` fetches the image with credentials "omit" only to read bytes locally; bytes go to offscreen via chrome.runtime.sendMessage (local). No remote inference endpoint.
- Raw frame data is not persisted: frames are data URLs processed in memory; only verdict metadata (scores, verdict, ts) stored in mediaMemory.
- Frame data not in logs: activity records only counts and latency; no URLs, page text, or image data.
- Model inference local: ONNX WASM in offscreen page; no network.
- Remote blocklist: disabled (REMOTE_UPDATES_ENABLED=false); no fetch.
- Clear-memory: forgetMemory clears memory Map and storage.
- Settings/privacy descriptions: model-free build reports AI unavailable; no misleading claims.

## Network instrumentation

- During synthetic image/video tests, only requests to 127.0.0.1 (test server) and extension resources observed.
- No analytics/telemetry endpoint.
- Media fetch uses credentials "omit".

## Findings

- No genuine privacy issue found.
- Clear-memory functionality verified by code review (memory.clear + storage set empty).
- Local URL/verdict memory limited to 5000 entries with 30-day expiry.

## Regression

- v027_privacy_test.mjs exists; re-run in phase 12.