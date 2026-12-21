# Security and Privacy Audit

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** 59e2d1b4bd2cd580a2581a2a12c1e67a52880f5f
**Report date:** 2026-12-21

## 1. Manifest permissions

Permissions: storage, declarativeNetRequest, alarms, offscreen.
Host permissions: <all_urls>.

- storage: used for settings, rules, activity. Required.
- declarativeNetRequest: used for URL blocking. Required.
- alarms: used for periodic tasks. Required.
- offscreen: used for AI inference (WASM needs a document). Required.
- <all_urls> host permission: required for content scripts on all pages and for fetching images for classification. Broad but necessary for the extension's purpose.

Principle of least privilege: host permission <all_urls> is broad. Narrowing it would break the extension's core function (blocking on all sites, classifying images on all sites). Documented as accepted risk.

## 2. Content Security Policy

CSP: script-src 'self' 'wasm-unsafe-eval'; object-src 'self'.

- 'wasm-unsafe-eval' is required for ONNX Runtime WebAssembly.
- No inline scripts, no eval of arbitrary code.
- object-src 'self' restricts plugins.

## 3. Message validation

- Offscreen only accepts messages from chrome-extension:// senders (sender.url check).
- Content scripts cannot talk directly to offscreen (sender.url is http/https).
- message_validation.js centralizes allowed message types and payload size limits (20 MB).
- validateExtensionMessage checks message shape, sender, and payload size.

## 4. Network egress

See NETWORK_EGRESS_INVENTORY.md. Summary:
- One external fetch: classifyUrl fetches an image URL (credentials: omit) for AI classification.
- All other fetches are chrome.runtime.getURL (local extension files).
- No telemetry, analytics, or error reporting endpoints.
- Model loading is local (bundled ONNX file).

## 5. Storage

- chrome.storage.local used for settings, rules, activity, memory cache.
- No sensitive image data stored.
- Activity stores counts and latency, not image content.
- Diagnostics redact url, imageUrl, pageText, pixels, frame, title, hostname, path, host.

## 6. DOM manipulation

- content.js applies blur to flagged elements via CSS.
- No innerHTML injection of untrusted content.
- Blocked page is a static HTML file (blocked.html).

## 7. Security findings

- No critical vulnerabilities found in code review.
- <all_urls> host permission is broad but necessary.
- wasm-unsafe-eval CSP is required for ONNX Runtime.
- No external telemetry or error reporting.
- No credential leakage (credentials: omit on image fetch).

## 8. Privacy findings

- Processing is local (WASM inference in offscreen document).
- One external network request: fetching the image to classify (credentials omitted).
- No image data persisted or logged.
- Diagnostics redact sensitive fields.

## 9. Independent review needed

- Full security audit by an independent reviewer.
- Privacy policy review.
- Legal review of data handling (separate workstream).