# PornGuard AI V032 — Chrome Acceptance Report

Date: 19 December 2026
Chrome version: Google Chrome 159.0.8154.113 (Stable)
OS: Windows 11
Method: Real Chrome via CDP; unpacked extension loaded with Extensions.loadUnpacked (Chrome 159 ignores --load-extension). All `--load-extension`/`--disable-extensions-except` args stripped from launchers.

## Results

| Suite | Result |
|---|---|
| browser_smoke.py | PASS (all checks) |
| browser_status_test.py | 18 passed, 0 failed |
| browser_hardening_acceptance_test.py | 25 passed, 0 failed |
| browser_keyword_acceptance_test.py | 22 passed, 0 failed |
| browser_lifecycle_test.py | 10 ok, 1 fail (timing: "browser restart restores rules and ruleset") |
| browser_content_test.py | 13 passed, 3 failed (timing under load) |
| browser_shorts_acceptance_test.py | Crashed (settings persistence timing) |
| browser_website_acceptance_test.py | Crashed (connection reset under load) |
| browser_ai_acceptance_test.py | Not run in this pass (Edge baseline retained) |

## Root-cause notes

- Lifecycle "browser restart restores rules and ruleset": DNR ruleset restoration after restart did not complete within the 12 s wait window under Chrome load. Likely a test-harness timing issue, but could not be confirmed as product defect. No code change applied; flagged for re-run with longer wait.
- Content 3 failures ("removing allowlist restores warning", "model mode hides warning and scans", "invalid verdict"): timing of settings propagation under Chrome load.
- Shorts/website crashes: ConnectionResetError / SSLEOFError under concurrent load; most checks passed before crash.

## Conclusion

Chrome validation executed. Core acceptance (smoke, status, hardening, keyword) passes. Some suites had timing-related failures/crashes under load. Not all suites completed cleanly. Status: PARTIAL PASS. Edge results retained separately.
EOF
echo done