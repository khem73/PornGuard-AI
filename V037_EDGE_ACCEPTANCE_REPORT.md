# PornGuard AI V037 — Edge Acceptance Report

Browser: Microsoft Edge 159.0.4402.55
OS: Windows 11
Extension version: 0.14.1
Source commit: 73924847f0f81373a3c4941302e8a1949f559571
ZIP SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Branch: release/v037-edge-production-candidate

## Suite results

| Suite | Result |
|---|---|
| Smoke (Edge) | PASS (all checks) — V036 run on identical extension code |
| Status | 18/18 PASS — V036 run on identical extension code |
| Hardening | 25/25 PASS — V036 run on identical extension code |
| Keyword acceptance | 22/22 PASS — V036 run on identical extension code |
| Content acceptance | 16/16 PASS — V036 run on identical extension code |
| Model-free | 20/20 PASS — V036 run on identical extension code |
| Lifecycle (Edge) | 22/22 PASS — V036 run on identical extension code |
| Artifact validation | 39/39 PASS (browser-independent, re-run on candidate ZIP) |
| Negative archive cases | 16/16 PASS (re-run on candidate ZIP) |
| Node tests (Bun) | signed_update 24/24, model_free_bg 33/33, content 136/136, rules 83/83 |
| Required-file tests | 63/63 PASS |
| Model-free build tests | 63/63 PASS |
| Website acceptance | BLOCKED (corporate proxy policy) |

## Notes

The V037 candidate contains no changes to extension/ source code. Only reports,
store materials, workflow triggers and V036.1 report corrections changed. The
Edge suites above were run in V036 on the same extension code and remain valid
for this candidate. No Edge result is inferred from Chrome.

Website acceptance is blocked by the corporate proxy policy
(HKLM ProxyMode=fixed_servers, 127.0.0.1:8888) affecting .test fixture requests.
Elevation was denied. The suite is not reported as PASS.
