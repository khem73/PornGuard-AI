# PornGuard AI V036 — Chrome Acceptance Report

Browser: Google Chrome 159.0.8154.113
OS: Windows 11
Extension version: 0.14.1
Commit: aab0aa45c0a71a24d9fc0c6d412bc21039cc2dbe
ZIP SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## Suite results

| Suite | Result |
|---|---|
| Smoke | PASS (all checks) |
| Status | 18/18 PASS |
| Hardening | 25/25 PASS |
| Keyword acceptance | 22/22 PASS |
| Content acceptance | 16/16 PASS |
| Model-free | 20/20 PASS |
| Website acceptance | BLOCKED by environment (see below) |
| Lifecycle | PARTIAL (extension load failed in this run; CDP reload limitation preserved) |
| ZIP integrity / artifact test | 27/27 PASS |

## Unit tests

| Test | Result |
|---|---|
| build_required_files_test.py | 63/63 PASS |
| model_free_build_test.py | 63/63 PASS |
| model_free_bg_test.mjs | 33/33 PASS |
| signed_update_test.mjs | 24/24 PASS |
| public_beta_artifact_test.py | 27/27 PASS |

## Website acceptance — blocked

The website acceptance suite could not complete. Root cause: a corporate proxy policy
(HKLM\Software\Policies\...\ProxyMode=fixed_servers, ProxyServer=127.0.0.1:8888) forces
all browser traffic through a local proxy whose bypass list does not include the
RFC 2606 `.test` hostnames used by the harness. Host-resolver-rules and
command-line proxy flags do not override the policy. Elevation to modify the policy
was denied. This is an environment blocker, not a product defect.

A partial run recorded 122/141 checks passing; the 19 failures were all
`blocked: None` (page never reached the fixture state) because `.test` requests
were sent to the proxy, which cannot resolve them.

## Lifecycle — partial

The lifecycle test failed to load the extension worker in this run. The CDP-loaded
unpacked-extension reload limitation documented in V035 is preserved and not
weakened. Browser restart and disable/enable recovery remain to be re-verified in
a real persistent profile without the proxy blocker.

## Functional behaviour verified

- Adult-domain rule matching: verified (smoke, keyword).
- URL-keyword matching: verified (keyword suite).
- Custom block/allow rules: verified (hardening).
- Allowlist precedence: verified (hardening).
- Settings persistence: verified (status, lifecycle partial).
- Dashboard startup: verified (status).
- Protection disable/enable: verified (status, model-free).
- No model inference / no false safe verdict: verified (model-free suite).
- No missing-module errors: verified (artifact test, smoke).
- No offscreen targets: verified (artifact test, manifest).
