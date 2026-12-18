# V027 Provider Timeout Privacy Review

Tools:
- `tools/v027_privacy_test.mjs` - **27 passed, 0 failed**
- `tools/v026_security_test.mjs` - existing trust-boundary security suite (passes)
- `tools/v026_build_boundary_test.py` - existing build/security boundary suite (passes)
- `tools/v027_timeout_recovery_test.mjs` - **42 passed, 0 failed** (timeout/cache behaviour)

## What changed in V027 that could affect privacy

- `extension/offscreen.js`: added internal deadline, stalled-provider refusal,
  late-result drop and provider retirement.
- `extension/provider_factory.js`: runtime-allowlist rename only.
- `extension/background.js`: helper rename only.
- No manifest, permission, network endpoint, telemetry, log or UI setting was
  added.

## Verified privacy properties

| Requirement | Result | Evidence |
| --- | --- | --- |
| Timeout errors stay generic | Verified: `{"error":"inference-timeout"}` and `{"error":"inference-timeout","reason":"provider-stalled"}` only; no evidence or scores. | V027 privacy + Edge timeout test |
| No page URL leakage in timeout/error | Verified: secret URL/token/path absent from timeout and stalled responses; status after timeout has no URL/token. | V027 privacy test (URL path with `/late` marker) |
| No image bytes/base64 leakage | Verified: base64/marker bytes absent from timeout response; offscreen/background add no bytes to error strings. | V027 privacy test |
| No image-score or evidence leakage in status/timeouts | Verified: offscreen status and engine status exclude `explicit_score`, `suggestive_score`, `evidence`, `url`; timeout responses have no verdict/evidence. | V027 privacy test |
| No diagnostic leakage through timeout reason | Verified: only fixed generic codes `inference-timeout` and `provider-stalled`; no URL, exception text or image metadata. | V027 privacy + source check |
| No new external requests | Verified: `offscreen.js` and `provider_factory.js` contain no `fetch`, XHR, WebSocket, sendBeacon or remote URLs; timeout classifyData adds no background network request; URL timeout adds only the existing image fetch, no extra request. | V027 privacy static/runtime checks |
| No duplicate inference submissions | Verified: one provider call for timed-out request; while stalled, new work refused immediately with no extra provider call (`maxActive <= 1`). | V027 timeout + privacy tests |
| No stale cache writes | Verified: timed-out URL absent from `cachedVerdicts`; no media-memory entry for secret URL; late result ignored. | V027 timeout + privacy tests |
| No unnecessary worker persistence | Verified: stalled provider is not kept as a hidden second instance; no new timers beyond the single per-request deadline; offscreen still closes after idle timeout / close message. | Source inspection + lifecycle tests |
| No hidden telemetry/logging | Verified: `offscreen.js` and `provider_factory.js` have no `console.*`, telemetry/analytics identifiers or remote URLs. | V027 privacy static checks |
| No new permissions or manifest change | Verified: manifest unchanged; permissions remain storage, declarativeNetRequest, alarms, offscreen; no externally_connectable. | Build boundary test + manifest check |
| Failed initialization stays generic, never SAFE | Verified in real NudeNet broken-build phase: `ai-failed` / `Failed to fetch`, no verdict, status unavailable. | Real NudeNet Edge report |
| Error messages do not expose image data | Verified: provider error reasons are short messages; undecodable image returns generic `ai-failed`; no bytes/base64 echoed. | Real NudeNet Edge report + privacy test |

## Residual notes

- The timeout mechanism is not a hard cancellation of WASM; see
  `V027_INFERENCE_TIMEOUT_AND_RECOVERY.md`. Privacy does not depend on
  cancellation: a late result is still dropped before evidence validation,
  response or cache write.
- The V027 Edge timeout test injects a deterministic test provider in a
  temporary copy; it never ships and adds no production hook.
- Real model load uses only the local packaged file through
  `chrome.runtime.getURL`; no remote inference or weight download was added.
