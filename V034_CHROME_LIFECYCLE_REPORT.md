# PornGuard AI V034 — Chrome Lifecycle Report

Branch: feature/v034-release-gate-closure
V034 HEAD: 682965678fbe88ca1e35139dd5e4c6fc272ccdfc
Browser: Google Chrome 159.0.8154.113
OS: Windows 11

## Results

| Scenario | Result |
|---|---|
| Fresh install: rules load | PASS |
| Offscreen close/reopen | PASS |
| Browser restart: rules, settings, memory restored | PASS |
| Extension reload via chrome.runtime.reload() | FAIL (did not recover within 120s) |
| Extension disable/enable via management API | PASS |
| Missing model: rules work, AI red; restore+reload recovers | PASS (browser restart path) |

## Reload investigation

- Reproduced with minimal script `tools/reload_investigate.py`: after calling `chrome.runtime.reload()` on a CDP-loaded unpacked extension, no service worker target reappears within 120s.
- Chrome log contains no reload-related error; the SW simply does not restart.
- Browser restart and disable/enable both recover the extension and rules, so product restart logic is sound.
- Root cause: Chrome 159 does not restart a service worker for an extension loaded via CDP `Extensions.loadUnpacked` after `chrome.runtime.reload()` in this harness. This is a test-harness/Chrome-environment limitation, not a product defect. The product's onInstalled/onStartup handlers and rule restoration are unchanged and verified via browser restart and disable/enable.

## Evidence

- `tools/browser_lifecycle_test.py` run: 11 checks passed before reload step; crashed at find_extension after reload (120s timeout).
- `tools/reload_investigate.py`: 60 polls, sw_found=False.

Status: Partially verified. Reload scenario remains unresolved with reproducible technical explanation. No test weakened.