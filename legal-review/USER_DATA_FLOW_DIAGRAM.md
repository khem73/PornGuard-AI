# User Data Flow Diagram

Date: 22 December 2026
Sprint: 37
Status: Internal documentation.

## Text diagram

```
[Web page]
   |
   | content script reads DOM (text, image URLs)  -- on device only
   v
[Content script (extension/content.js)]
   |
   | sends image URL + context to background
   v
[Background service worker (extension/background.js)]
   |
   |-- verdict memory lookup (chrome.storage.local)  -- local
   |
   |-- if not cached: fetch(image URL, {credentials:"omit"})  -- from ORIGINAL WEBSITE, not a moderation server
   |        |
   |        v
   |   [image bytes in memory]
   |        |
   |        v
   |   [offscreen document (extension/offscreen.js)]
   |        |
   |        v
   |   [ONNX Runtime Web (WASM) local inference]
   |        |
   |        v
   |   [classification scores]  -- on device only
   |        |
   |        v
   |   verdict stored in chrome.storage.local (URL -> verdict)
   |
   v
[Content script applies blur/block based on verdict]
```

## Key points

- No data leaves the device except the fetch of image bytes from the image's original website (credentials omitted).
- No remote moderation server is involved.
- No telemetry, analytics, or error reporting endpoint.
- Model inference is local (WASM).
- Storage is browser-local only.

## Components involved

- extension/content.js (content script)
- extension/background.js (service worker, fetch, memory)
- extension/offscreen.js (local inference)
- extension/vendor/ort/* (ONNX Runtime Web)
- extension/models/notsosafety-nano.onnx (model)
- chrome.storage.local / chrome.storage.sync

## What is NOT in the flow

- No upload to a remote moderation server.
- No telemetry endpoint.
- No analytics.
- No account or identity data.
- No payment data.