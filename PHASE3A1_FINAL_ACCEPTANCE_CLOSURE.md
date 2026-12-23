# Phase 3A1 Final Acceptance Closure

Date: 23 December 2026
Candidate ZIP: dist/pornguard-ai-0.14.2-model-backed.zip
SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492
Size: 27,435,336 bytes
Entries: 90
Model SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
Source commit: 5af9bbb651dd9e4db172baa919ab96b28c322f09 (branch work/sprint32-product-remediation-20261222)
Final remote HEAD after this task: deabc603012ab89ab2a06dcdb54206fb7ec5893a

## 1. AI acceptance test correction

Previous result: 99/100. Failed check: "stored activity contains counters and timestamps only".

Inspection of extension/activity.js:
- failureCodes is a map from normalized error code to count.
- Codes are validated by FAILURE_CODE_PATTERN = /^[a-z0-9-]{1,40}$/.
- Codes are capped at MAX_FAILURE_CODES = 20 entries.
- Counts are clamped to non-negative integers.
- normalizeFailureCodes rejects non-object values, invalid keys, non-positive counts.
- addFailureCode falls back to "unknown" for invalid codes.
- No URL, domain, keyword or user-provided value can be stored in failureCodes.

Harness change: added "failureCodes" to allowed_keys in tools/browser_ai_acceptance_test.py,
and added a genuine check that every failureCodes key matches /^[a-z0-9-]{1,40}$/.

Result after re-run: 101/101 passed, 0 failed.

## 2. Site-exit and video tests

- Source-level site-exit/video sampling test (ai_site_exit_and_video_sampling_source_test.mjs):
  run with Bun 1.4.2 (node unavailable). Result: 19 passed, 0 failed.
- Browser-level media E2E (ai_media_e2e_test.py) targets an older dev build
  (nudenet-320n.onnx) and is not applicable to the exact candidate ZIP
  (notsosafety-nano.onnx). Not run against the candidate.
- Exact-candidate image/video inference evidence comes from browser_ai_acceptance_test
  (101/101): model-backed image scan returns a verdict and is counted; safe image
  not flagged; latency recorded; failed inference counted separately; same-origin
  video frame captured, scanned and counted separately; video frames not added to
  image totals; cross-origin capture counted as unavailable; unavailable capture
  never counted as scanned or clean.

## 3. Browser smoke tests (exact ZIP)

- Edge (159.0.4402.78): all checks passed.
- Chrome: all checks passed.

## 4. Diagnostics privacy

Diagnostic preview contains no sentinel strings (PRIVATE_SITE_SENTINEL, PRIVATE_KEYWORD_SENTINEL,
PRIVATE_MESSAGE_SENTINEL, private redirect URL). Activity storage contains no private strings.

## 5. Network capture (see PHASE3A1_NETWORK_CAPTURE_REPORT.md)

Chrome and Edge captures performed with disposable profiles and a local fixture page.
No PornGuard-operated endpoint received any request. Image request went to the original
host only. No Cookie header on the image fetch. No request during model initialization
or inference (model is bundled). Redirect behavior and cache behavior documented in the
network report.

## 6. Totals

- AI acceptance: 101 passed / 0 failed.
- Site-exit source test: 19 passed / 0 failed.
- Browser smoke (Chrome): all passed.
- Browser smoke (Edge): all passed.

## 7. Limitations

- Node.js is not installed; the source-level site-exit test ran under Bun.
- Browser-level media E2E targets an older dev build; not run against the candidate.
- Edge remote-debugging CDP capture was not possible (named pipe conflict with an
  existing Edge instance); Edge evidence is from the net-log file capture.
- Edge headless net-log capture did not record the image fetch because the network
  service crashed before rendering; Chrome capture is the primary evidence.
- No real personal browsing data was used.

## 8. Flags (unchanged)

- public_distribution_authorized = false
- training_data_cleared = false
- ai_accuracy_established = false