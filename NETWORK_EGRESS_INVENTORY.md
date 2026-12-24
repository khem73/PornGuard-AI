# Network Egress Inventory — 0.16.0 AI Review Candidate

**Scope:** source-level inventory of the model-backed 0.16.0 review candidate on
`work/ai-production-candidate-20261224`. This is not a live Chrome/Edge
network capture and does not prove that every browser/runtime request has been
observed. Runtime observation remains a release gate.

## 1. Candidate-originated external request

| Source | Request | Purpose | Privacy controls |
|---|---|---|---|
| `extension/background.js`, `classifyUrl()` | `fetch(url, ...)` where `url` is an image/video media URL supplied by the page | Retrieve media bytes for local AI classification | URL must be absolute HTTP(S), at most 8,192 characters, and contain no username/password; `credentials: "omit"`, `referrerPolicy: "no-referrer"`, `cache: "no-store"` |

The original media host receives the request and may observe ordinary network
metadata. Browser redirects may be followed. Credentials are omitted on the
fetch; the extension does not upload the media bytes or model outputs to a
PornGuard-operated moderation endpoint.

## 2. Extension-local or data-URL fetches

| Source | Request | Purpose |
|---|---|---|
| `extension/background.js` | `chrome.runtime.getURL(...)` | Read packaged categories, metadata and other local extension assets |
| `extension/background.js` | `fetch(dataUrl)` | Convert an in-memory data URL to a Blob |
| `extension/model_notsosafety.js` | `fetch(chrome.runtime.getURL(AI_CONFIG.modelFile))` | Load the pinned model from the installed extension package |
| ONNX Runtime Web configuration | `chrome.runtime.getURL(AI_CONFIG.runtimeDir)` | Load bundled WebAssembly runtime assets |

The candidate build excludes the standalone demo files, so demo-only fetches
are not part of the packaged runtime.

## 3. Disabled remote services and static findings

- `REMOTE_BLOCKLIST_URL` is empty.
- `REMOTE_UPDATES_ENABLED` is false.
- `SIGNED_UPDATES_ENABLED` is false.
- No remote moderation endpoint is configured.
- Project-owned packaged JavaScript is checked for selected telemetry and
  streaming APIs by the exact-package regression suite.
- The model and ONNX Runtime are bundled; they are not acquired from a remote
  model endpoint at runtime.

These are source/configuration findings only. They do not rule out requests
made by the browser, the visited website, browser extensions outside this
project, or runtime behavior not covered by the static scan.

## 4. Required runtime verification before publication

1. Run clean Chrome and Edge profiles with CDP network events recorded.
2. Capture a baseline before consent and verify the extension does not fetch
   page media or inspect keyword text before consent.
3. After consent, test a controlled HTTP(S) media resource and verify the
   request destination, redirect chain, credentials mode and referrer policy.
4. Revoke consent while a classification is pending and verify no subsequent
   media request, inference, or local persistence occurs.
5. Clear local data and verify settings, user rules, activity, media memory,
   and dynamic rules are removed and consent remains revoked.
6. Repeat with model initialization, error paths, and extension restart.

**Status:** static source inventory updated; independent live network capture
and store/privacy review remain OPEN.
