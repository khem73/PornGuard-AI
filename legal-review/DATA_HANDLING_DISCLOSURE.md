# Data Handling Disclosure

Date: 22 December 2026
Sprint: 37
Status: Internal disclosure draft. Pending review.

## 1. Purpose

This document describes exactly what data the extension handles, where it is processed, what is stored, and what is transmitted. It is intended for reviewers, store listings, and the privacy policy. It must match the implementation.

## 2. Data flow inventory

### 2.1 Website and image access

- The content script runs on all URLs (host_permissions <all_urls>) and reads page DOM to find images and text.
- Processing happens on the user's device. No page content is sent to a remote server.

### 2.2 Local model inference

- The model (notsosafety-nano.onnx) runs locally in an offscreen document using ONNX Runtime Web (WASM).
- Input: image bytes (fetched locally). Output: classification scores.
- No model input or output leaves the device.

### 2.3 External image retrieval

- When classifying an image, the extension fetches the image bytes from the image's original URL using fetch(url, { credentials: "omit" }).
- This is a fetch from the original website, not an upload to a remote moderation server. The bytes are processed locally.
- No cookies are sent on this request (credentials: "omit"), including on redirects.

### 2.4 Browser storage

- chrome.storage.local: verdict memory (URL -> verdict), settings, activity counters.
- chrome.storage.sync: settings (where supported by browser).
- No data is stored outside the browser.

### 2.5 Diagnostics

- No remote diagnostics. Activity counters are local only.

### 2.6 Activity counters

- Counts of blocked/allowed items. Stored locally. Not transmitted.

### 2.7 Telemetry and analytics

- None. No telemetry endpoint. No analytics SDK.

### 2.8 Error reporting

- None. Errors are handled locally; no remote error reporting.

### 2.9 Data retention

- Data persists in browser storage until cleared by the user or until uninstall.
- No server-side retention (no server operated by this project).

### 2.10 User controls

- Settings page, disable/uninstall, clearing extension data.

### 2.11 Network destinations

- The only network requests are: (a) fetching image bytes from the image's original URL (credentials omitted); (b) loading extension-bundled resources via chrome.runtime.getURL (local).
- No requests to a project-operated server. No telemetry endpoint.

## 3. Clear user-facing description of broad website access

The extension needs access to all websites because adult content can appear on any site. This access is used only to inspect and filter content locally. It is not used to collect, store, or transmit browsing history or page content. The extension does not operate a remote moderation server.

## 4. Summary table

| Data | Inspected locally | Stored | Transmitted |
|---|---|---|---|
| Page text/DOM | Yes | No | No |
| Image bytes (fetched from original site) | Yes (local inference) | No (verdict only) | No (not uploaded) |
| Verdict memory (URL -> result) | Yes | Yes (local) | No |
| Settings | Yes | Yes (local) | No |
| Activity counters | Yes | Yes (local) | No |
| Browsing history | No | No | No |
| Telemetry/analytics | N/A | No | No |

No legal entity, business address, or privacy contact has been invented. Placeholders remain in the privacy policy draft.