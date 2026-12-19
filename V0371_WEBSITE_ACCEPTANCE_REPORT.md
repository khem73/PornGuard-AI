# PornGuard AI V037.1 — Website Acceptance Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Test date: 2026-12-19
Test harness: tools/browser_website_acceptance_test.py (Phase 2B end-to-end)
Environment: local developer machine, corporate policy applies.

## 1. Environment

- Browser: Microsoft Edge 159.0.4402.55
- OS: Windows 11
- Extension under test: model-free development copy built by `python build.py dev` (version 0.14.1), with test-only `declarativeNetRequestFeedback` permission and a test-only rule-update failure hook. No production file is changed.
- Test harness uses RFC 2606 reserved `.test` names mapped to 127.0.0.1 by Edge (`--host-resolver-rules`). A local HTTP server answers every path with a harmless fixture page. No external network request is intended.

## 2. Corporate proxy policy (blocker)

Registry (HKLM, policy keys):
- `HKLM\SOFTWARE\Policies\Microsoft\Edge`:
  - ProxyMode = `fixed_servers`
  - ProxyServer = `127.0.0.1:8888`
  - ProxyBypassList = `<local>;localhost;127.0.0.1;::1;*.microsoft.com;...` (no `.test` entries)
- `HKLM\SOFTWARE\Policies\Google\Chrome`: same values.

The same policy applies to Chrome. The proxy 127.0.0.1:8888 is not running in this environment. The `.test` host names used by the test are not in the bypass list, so requests to them are sent to the proxy and fail to connect.

The test launches Edge with `--no-proxy-server`, `--proxy-server=direct://` and `--proxy-bypass-list=*`. The corporate policy overrides these flags. Elevation to change the policy was denied.

## 3. Run result

Command: `python tools/browser_website_acceptance_test.py --out tools/browser_website_acceptance_report_tmp.json`

Result: 122 PASS, 19 FAIL. Exit code 1.

All 19 failures are `request:` or `content:` checks whose result is `blocked: None` (page navigation did not complete within the timeout) or `card1: False` (page did not load, so the content check could not run). Example:

- `FAIL request: unrelated similarly named notenforce-sub.test is not blocked :: {'blocked': None, 'url': 'http://notenforce-sub.test:55679/'}`
- `FAIL content: custom keyword still hides matching text on a normal site (Phase 2A intact) :: {'card1': False, 'card2': False}`

The rule-level checks (saved, applied, match) all passed. The failures are caused by page loads not completing because the corporate proxy intercepts `.test` host requests and the proxy is not running.

## 4. Interpretation

- The 19 failures are environment failures, not product failures. The DNR rule logic, storage, dashboard and match checks passed.
- No change to extension source code or test assertions was made to convert failures to passes.
- The corporate proxy policy is a network security control. It was not bypassed.

## 5. Verdict

Website acceptance: BLOCKED.

The suite cannot be completed in this environment. The result is not reported as PASS. A documented risk assessment is provided in section 6.

## 6. Risk assessment

- Risk: the 19 navigation-level checks are unverified in this environment. They were previously verified as 141/141 PASS in `tools/browser_website_acceptance_report.json` (dated 2026-12-19 11:14:37, Edge 159.0.4402.55), recorded before the corporate proxy policy took effect or in a different environment. That report is inherited evidence, not a fresh run.
- Mitigation: the rule-level and storage-level checks passed in this run. The product logic is unchanged from the version that passed 141/141. The failures are confined to page navigation, which depends on the `.test` host resolution that the proxy policy blocks.
- Required to clear: run the suite in an approved clean environment (no forced proxy, or a proxy bypass that includes `*.test`), or document the limitation in the store submission. Elevation to change the policy was denied.
- No submission should be made until this is resolved or explicitly accepted by the owner as a documented limitation.

## 7. Owner decision required

- Provide an approved clean Edge testing environment (or an approved proxy bypass for `*.test`), or accept the documented limitation.
- Decide whether to include the inherited 141/141 report as supporting evidence with a clear inherited label.