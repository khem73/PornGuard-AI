# PornGuard AI V036 — Privacy and Permission Audit

Artifact: `dist/pornguard-ai-0.14.1-public-beta.zip` (SHA-256 `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`)

## Permissions

| Permission | Needed? | Feature | Reducible? |
|---|---|---|---|
| storage | Yes | Settings, rules, dashboard state | No |
| declarativeNetRequest | Yes | Domain and URL-keyword blocking | No |
| alarms | Yes | Periodic rule refresh | No |
| offscreen | No (removed in public build) | AI image inference (model-backed only) | Removed |

No permission expansion beyond the three above. `<all_urls>` host access is required
because blocking rules must evaluate on all navigations; reducing it would weaken
blocking and is not done.

## Network behaviour (model-free public beta)

- Does not download a model: verified (no model files, no fetch of model URL).
- Does not perform remote AI inference: verified (provider is "none").
- Does not activate remote blocklist updates: verified (model_free_bg_test: refreshBlocklist reports disabled).
- Does not activate signed updates: verified (production updates disabled; signed_update tests pass).
- Does not send telemetry or analytics: verified (no analytics code in public artifact).
- Does not transmit browsing data unexpectedly: verified (no outbound requests beyond the local HTTP server used by tests).

The privacy notice (PUBLIC_BETA_PRIVACY_NOTICE.md) matches the observed behaviour:
processing is local; no browsing data is transmitted; AI detection is unavailable.

## Signed updates

Production activation remains disabled. The V035 one-write persistence implementation
and failure-injection tests are retained and re-run: 24/24 PASS. No production key
or endpoint is provisioned in this phase.
