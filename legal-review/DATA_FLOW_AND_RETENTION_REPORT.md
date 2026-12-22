# Data Flow and Retention Report

Date: 22 December 2026
Sprint: 41
Status: Evidence preparation only. Not legal advice. Verified against source code.

## 1. Purpose

This report documents exactly what data the extension accesses, processes, stores and retains, based on inspection of the actual source code. It does not claim absolute privacy or zero data processing.

## 2. Data flow inventory

### 2.1 Website access
- Content script (content.js) is injected into all URLs (`<all_urls>`, all frames, document_idle).
- Purpose: detect images and apply blur/block UI.
- Data read: image element src URLs and page DOM. No page text is stored.

### 2.2 Image retrieval
- Function: classifyUrl() in background.js.
- Action: fetch(imageUrl, { credentials: "omit" }).
- Purpose: obtain image bytes for classification.
- Credentials: omitted (no cookies, no auth headers added by the extension). Redirects followed by browser without cookies.
- Data sent to image host: standard HTTP request for the image. The image host sees the request IP and URL. No extension-specific data is added.

### 2.3 Local image processing
- Image bytes are converted to base64 and passed to the offscreen document.
- Processing: WASM inference (ONNX Runtime Web) in the offscreen page.
- Location: user's device only.

### 2.4 WASM inference
- Model: NotSoSafety nano v0.10-preview (or none in model-free build).
- Runtime: ONNX Runtime Web 1.31.1 (MIT), WebAssembly, optional WebGPU.
- No network call during inference.

### 2.5 External network requests
- One category: fetch image bytes from the image's own URL (credentials omitted).
- No other automatic external network requests.
- Remote blocklist updates are disabled in every build (refreshBlocklist returns 0; remoteSourceUrl returns "").
- Signed updates are manual only (applySignedUpdate via message, no automatic fetch).
- No telemetry, analytics, crash reporting, or remote logging.

### 2.6 Browser storage
- chrome.storage.local keys: settings, activity, stats, mediaMemory, onboarding, blocklistSize, categoryCount, domainCounts, aiMode, ruleCount, ruleMode, ruleError, remoteBlocklist, remoteStatus, pageWorkload.
- IndexedDB: pornguard-local-models store "models", key "notsosafety-nano" (model bytes, sha256, storedAt, revision, version, size).

### 2.7 Activity counters
- Counters: scanned, blocked, errors, latency, verdicts. Stored locally in chrome.storage.local under "activity".
- Not transmitted.

### 2.8 Diagnostics
- Error codes and latency recorded in activity counters.
- ruleMode, ruleError stored locally.
- No remote transmission.

### 2.9 Telemetry
- No telemetry service. "pageWorkload" is local only.

### 2.10 Data retention
- Media memory: up to MEMORY_LIMIT entries (URL, verdict, score, timestamp), stored in chrome.storage.local. Older entries dropped on save.
- Activity counters: retained until cleared.
- Model bytes: retained in IndexedDB until cleared by user.
- Stats: scanned/blocked counters retained until reset.
- No automatic expiry defined (OWNER-SUPPLIED COMMITMENT required).

### 2.11 User controls
- Enable/disable extension and blockAdult.
- Sensitivity and moderation profile.
- Clear media memory (background message).
- Clear activity / reset stats.
- Remove stored model (clearModel).
- Uninstall extension (removes all storage).

## 3. Summary table

| Data | Accessed | Processed where | Leaves device? | Stored | Retained |
|---|---|---|---|---|---|
| Image URL | Yes | Background + content | Sent to image host as part of image request | In media memory (optional) | Until cleared / limit |
| Image bytes | Yes | Offscreen (WASM) | No | No (memory only) | No |
| Verdict/score | Yes | Offscreen + background | No | mediaMemory | Until cleared |
| Settings | Yes | Background | No | chrome.storage.local | Until cleared |
| Counters | Yes | Background | No | chrome.storage.local | Until cleared |
| Model bytes | Yes | Offscreen | No | IndexedDB | Until cleared |

## 4. Important caveats

- The extension cannot prevent the image host from seeing the request for the image. That request is inherent to fetching the image.
- host_permissions <all_urls> is broad; justification required for store review.
- The product must not be described as making no external network requests, because it fetches image bytes.
- The product must not claim absolute privacy or zero data processing.
EOF
echo done