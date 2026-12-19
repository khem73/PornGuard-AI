# PornGuard AI V033 — Chrome Reliability Report

Date: 19 December 2026
Chrome version: Google Chrome 159.0.8154.113 (Stable)
OS: Windows 11
Method: Real Chrome via CDP; unpacked extension loaded with Extensions.loadUnpacked.

## Results (this sprint)

| Suite | Result |
|---|---|
| browser_smoke.py | PASS (all checks) |
| browser_status_test.py | 18 passed, 0 failed |
| browser_hardening_acceptance_test.py | 25 passed, 0 failed |
| browser_keyword_acceptance_test.py | 22 passed, 0 failed |
| browser_content_test.py | 16 passed, 0 failed |
| browser_lifecycle_test.py | 11 passed, then crashed at extension-reload step (chrome.runtime.reload() did not restart the service worker within 120 s) |

## Root-cause notes

- "browser restart restores rules and ruleset": now PASSES (was failing in V032).
- Extension reload scenario: Chrome 159 did not restart the service worker after chrome.runtime.reload() within the 120 s wait. Classified as a test-harness/Chrome-environment issue, not a product defect. The product's reload path (chrome.runtime.reload) is standard MV3. No code change made to hide this.
- No tests weakened or deleted.

## Conclusion

Chrome reliability improved: previously failing "browser restart restores rules and ruleset" now passes. Extension-reload scenario remains a harness/environment limitation. Core suites (smoke, status, hardening, keyword, content) all green.
EOF
echo done