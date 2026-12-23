# Chrome Web Store Final Readiness

Date: 23 December 2026
Candidate SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492
Source: https://developer.chrome.com/docs/webstore/program-policies/
Status: Not submitted. Not approved.

## Readiness matrix

| Item | Status | Evidence / notes |
|---|---|---|
| Single-purpose description | CONDITIONAL | "Blurs porn and soft porn in your browser. AI model runs on your device." Accurate for model-backed build. |
| Accurate feature claims | CONDITIONAL | Must not claim model-free; AI detection is local only. |
| User-data categories | CONDITIONAL | URLs of classified media, verdict memory, activity counters stored locally; no upload to operator. |
| Privacy policy URL | UNRESOLVED | Owner must publish a URL (store/privacy.html is a draft). |
| Permission justifications | CONDITIONAL | storage, declarativeNetRequest, alarms, offscreen, <all_urls> documented in PERMISSION_MINIMIZATION_ANALYSIS.md. |
| Host-permission disclosure | CONDITIONAL | <all_urls> + content script all frames; justified by automatic protection across sites. |
| AI processing description | CONDITIONAL | On-device ONNX; no cloud; model bundled. |
| Remote-code declaration | PASS | No remote code; model bundled; CSP script-src 'self' 'wasm-unsafe-eval'. |
| Screenshots and listing content | UNRESOLVED | Owner must supply final screenshots and listing copy. |
| Store privacy declarations | UNRESOLVED | Must match actual data flow; see PRIVACY_DATA_FLOW_FINAL_AUDIT.md. |
| Publisher account eligibility | UNRESOLVED | Owner must verify Chrome developer account and fees. |
| Manifest version / name | PASS | 0.14.2, MV3, min Chrome 116. |

## Remaining owner-supplied items

- Privacy policy URL.
- Final screenshots and listing text.
- Chrome developer account verification.
- Store privacy declaration submission.

No submission performed. public_distribution_authorized=false.