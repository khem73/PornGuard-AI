# V026 Provider Security Review

Tools:
- `tools/v026_security_test.mjs` - **32 passed, 0 failed**
- `tools/v025_security_test.mjs` - **28 passed, 0 failed**
- `tools/v020_diagnostic_privacy.mjs` - pass (existing diagnostics privacy)
- `tools/v026_build_boundary_test.py` - **35 passed, 0 failed**

## Provider selection and lifecycle trust boundaries

| Check | Result |
| --- | --- |
| Content scripts cannot select provider identities | Verified: offscreen rejects sender with `tab`/web origin; `provider`/`model` fields in messages ignored; `setProvider`/`initProvider` ignored; factory reads only `AI_CONFIG` in production. |
| External messages cannot initialize arbitrary providers | Verified: offscreen rejects non-`chrome-extension://` sender URLs and tab senders; message types cannot create providers; manifest has no `externally_connectable`. |
| No user/content-controlled dynamic import paths | Verified: `provider_factory.js` has exactly one static local import `import("./model_nudenet.js")`; offscreen has no dynamic import; factory rejects unregistered provider ids. |
| Provider metadata validated | Verified: `validateProviderDescriptor()` checks id, model, modelVersion, evidenceSchema, capabilities, lifecycle methods; factory checks module/descriptor/metadata/schema; offscreen/background check provider/model/version match approved metadata. |
| Invalid results cannot become SAFE | Verified across factory conformance, lifecycle, security and Edge pipeline tests: malformed, missing evidence, invalid score/dims/region, wrong provider/model/version, mismatch, throw/timeout, unknown/unsupported all rejected or error, never safe. |
| Test hooks excluded from production and model-free builds | Verified: no research/test provider markers in `extension/`; `offscreen.js` passes no `loaders`; model-free build excludes `model_nudenet.js`, `offscreen.js`, `engine.js`, models/vendor; `provider_factory.js` contains only registry/metadata (metadata needed by model-free `background.js`) and no test hooks. |
| Provider errors do not contain page URLs | Verified through pipeline harness: thrown provider errors returned as `ai-failed`/`infer-failed` without `example.test`; offscreen/background source adds no URL to provider error reasons. |
| Raw image data not sent to analytics | Verified: no network APIs in factory/offscreen/model adapter except local model-file fetch; no telemetry/analytics markers in production files; response carries no `bytes`/`bytes64`. |
| Image scores excluded from diagnostics/status | Verified: `engineStatus`/offscreen status contains metadata and counts only, no score fields, evidence payload, provenance or image data; existing diagnostics privacy tests pass. |
| No remote inference introduced | Verified: no remote URLs in `provider_factory.js`, `offscreen.js`, `model_nudenet.js`, `evidence.js`, `policy.js`, `queue.js`; model loads local packaged `models/nudenet-320n.onnx` via `chrome.runtime.getURL`. |
| No new telemetry, analytics or permissions | Verified: manifest permissions remain `storage`, `declarativeNetRequest`, `alarms`, `offscreen`; `web_accessible_resources` unchanged (`blocked.html` only); no analytics/telemetry dependencies. |

## Residual notes

- The V026 Edge provider pipeline test uses a deterministic test provider in a
  temporary extension copy; it does not ship and adds no production hook.
- `provider_factory.js` is included in the model-free development build because
  `background.js` imports its approved metadata helper; it has no model loading
  at import time (loader is a lazy function) and no network/weight access.
- `rememberedVerdict()` was tightened to reject stored verdicts that disagree
  with current thresholds; stale records are rejected and rescanned.
- No remote updates, ads, paid services, public ZIP or store submission were
  added.
