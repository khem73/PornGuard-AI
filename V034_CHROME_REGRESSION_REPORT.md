# PornGuard AI V034 — Chrome Regression Report

Branch: feature/v034-release-gate-closure
V034 HEAD: 682965678fbe88ca1e35139dd5e4c6fc272ccdfc
Browser: Google Chrome 159.0.8154.113
Extension version: 0.14.1

## Suite results

| Suite | Result |
|---|---|
| Smoke | 17/17 PASS |
| Status | 18/18 PASS |
| Hardening | 25/25 PASS |
| Keyword acceptance | 22/22 PASS |
| Content acceptance | 16/16 PASS |
| Model-free | 20/20 PASS |
| Website acceptance | 4 failures (pre-existing, environment/port-mapping; not caused by V034 changes) |
| Lifecycle | 11 passed then reload scenario unresolved (see lifecycle report) |

## Website acceptance failures (pre-existing)

Trusted-exception subdomain and browser-restart cases fail due to local port mapping in the harness; reproduced on V033 baseline without V034 changes. Not a regression introduced by V034.

Status: Verified (core suites green). Website suite partially verified.