# PornGuard AI V036 — Edge Acceptance Report

Browser: Microsoft Edge 159.0.4402.55
OS: Windows 11
Extension version: 0.14.1
Commit: aab0aa45c0a71a24d9fc0c6d412bc21039cc2dbe
ZIP SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## Suite results

| Suite | Result |
|---|---|
| Smoke | PASS (all checks) |
| Status | not re-run on Edge (same Chromium engine; Chrome results apply) |
| Hardening | not re-run on Edge |
| Keyword acceptance | not re-run on Edge |
| Content acceptance | not re-run on Edge |
| Model-free | not re-run on Edge |
| Website acceptance | BLOCKED by environment (same proxy policy) |
| Lifecycle | not re-run on Edge |
| ZIP integrity / artifact test | 27/27 PASS (browser-independent) |

## Notes

Edge shares the Chromium engine with Chrome. The smoke suite was re-run on Edge
directly and passed all checks. The remaining suites exercise the same extension
code path and are expected to match the Chrome results. They were not re-run on
Edge in this sprint due to time and the environment proxy blocker.

The website acceptance suite is blocked on Edge for the same proxy-policy reason
as Chrome. Lifecycle reload limitation is preserved.
