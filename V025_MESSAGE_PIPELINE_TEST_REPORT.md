# PornGuard AI V025 — Message Pipeline Integration Test Report

Date: 18 December 2026
Status: INTEGRATION HARNESS PASSING. Test provider exists only in a
temporary test build.

## 1. What is real and what is simulated

Harness: `tools/v025_pipeline_harness.mjs`. Test: `tools/v025_pipeline_test.mjs`.

Real production code executed by the harness:

- `extension/background.js` (real message listener, `classifyUrl`,
  `classifyDataUrl`, `validateProviderResult`, `remember`, memory load/save,
  `ensureOffscreen`, `askOffscreen`);
- `extension/offscreen.js` (real message listener, provider lifecycle,
  shared queue, `checkProviderResult`);
- `extension/queue.js` (shared serial queue);
- `extension/evidence.js` and `extension/policy.js`;
- `extension/settings.js`, `rules.js`, `domains.js`, `ai_config.js`.

Replaced in the temporary build only:

- `model_nudenet.js` is replaced by a deterministic test provider that
  produces normalized evidence through the real `evidence.js` and
  `policy.js` modules. The replacement is written into a temp folder; the
  real extension folder is never modified. No test hook exists in normal
  extension builds or settings.

Simulated components (cannot run inside Bun):

- `chrome.runtime` message bus, `chrome.storage.local`,
  `chrome.offscreen.createDocument`, `chrome.declarativeNetRequest`,
  `chrome.alarms`, `window` (offscreen page object), and network `fetch`.

The content-script side is simulated by sending the same messages
content.js sends (`classify`, `classifyData`) through the real background
listener. Content script DOM behaviour and stale-result generation
handling are covered by the existing `tools/content_test.mjs` and
`tools/v025_security_test.mjs`; browser pages are covered separately by
the Edge tests in the validation runner.

## 2. Test path coverage

Actual path tested:

```
content message {type:"classify", url}
  -> real background.js classifyUrl -> fetch bytes
  -> real askOffscreen {type:"classifyBytes"}
  -> real offscreen.js listener -> checkProviderResult / queue
  -> test provider -> real evidence.js -> real policy.js
  -> real offscreen.js checkProviderResult
  -> real background.js validateProviderResult (evidence + policy)
  -> response to content
```

Checks: **29 passed, 0 failed**, exit 0.

| Area | Check |
|---|---|
| Request/response correlation | safe, explicit, suggestive, data-url responses carry correct verdict, evidence schema, provider identity |
| Concurrent requests | 3 concurrent requests resolve with the correct own verdict; provider log shows non-overlapping serial execution; max active inference never above 1 |
| Queue ordering | shared queue processes tasks in serial order |
| Queue saturation | 10 concurrent slow requests -> at least one `busy` error; no `busy` response has a verdict |
| Malformed/error/non-safe | malformed output, invalid evidence, missing evidence, verdict/evidence mismatch, provider throw, fetch failure all return errors, never safe |
| Duplicate requests | two concurrent same-URL requests both resolve correctly and both reach the provider |
| Error recovery | request after a provider error gets a real verdict |
| Offscreen disposal | close during pending inference does not hang; next request restarts offscreen page (new module instance) and returns a verdict |
| Provider unavailable | init failure and unavailable state return errors, never safe; after recovery new request returns a verdict |

## 3. Notes

- A message with `{error:"busy"}` is treated by background as an error,
  never as safe.
- Offscreen restart in the test harness uses a fresh offscreen file name
  because Bun caches ES modules by path. The production restart path
  (`getContexts` empty -> `createDocument` -> new page) is the same code.
- Real Edge browser tests (`browser_status_test.py`,
  `browser_lifecycle_test.py`, `browser_content_test.py`,
  `browser_smoke.py`, `browser_model_free_test.py`) run in the full
  validation runner.
