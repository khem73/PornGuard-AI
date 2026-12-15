# v0.14 Privacy and Security Report

Date: 15 December 2026
Scope: permissions, local data, network use, remote code, input validation and test-only files.
This is a project self-audit, not an independent penetration test.

---

## 1. Permissions and package policy

| Item | State | Status |
| --- | --- | --- |
| Manifest permissions | `storage`, `declarativeNetRequest`, `alarms`, `offscreen` | VERIFIED unchanged from 0.13.0 |
| Host permission | `<all_urls>` (needed for rule matching and content script) | VERIFIED unchanged |
| CSP extension pages | `script-src 'self' 'wasm-unsafe-eval'; object-src 'self'` | VERIFIED |
| `unsafe-eval` | Not present | VERIFIED, `build.py check` |
| `eval(`, `new Function(`, `document.write(` in shipped scripts | None | VERIFIED, `build.py check` |
| Remote code | None. All scripts, model and wasm are inside the package | VERIFIED |
| Store-only test permission | `declarativeNetRequestFeedback` exists only in throw-away test copies | VERIFIED |
| Helper extension with `management` | Exists only in the temporary lifecycle test folder | VERIFIED |
| Model file hash | Unchanged `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | VERIFIED |

## 2. Local data

The extension stores settings and media memory in `chrome.storage.local`.
It has no account, no analytics, no telemetry and no cloud service.

| Data | Where | Note |
| --- | --- | --- |
| Settings | `chrome.storage.local` | User choices: switches, sensitivity, lists, timer, messages |
| Media memory | `chrome.storage.local` `mediaMemory` | URL, explicit score, suggestive score, verdict, timestamp for flagged media only |
| Media memory limit | 5,000 URLs | Oldest entries removed |
| Labels and boxes | Not stored | `remember` strips them before save |
| Statistics | `chrome.storage.local` `stats` | Counts shown in popup |
| Images and video frames | Never stored or uploaded | Processed in the offscreen page with the local ONNX model |

The media memory contains full media URLs. On a shared computer this can reveal
which pages were visited. The popup has a **Clear media memory** button. This is
the same design as earlier versions.

## 3. Network use

| Network action | When | Status |
| --- | --- | --- |
| Fetch packaged blocklist, categories and metadata | `chrome-extension://` files | VERIFIED by code and smoke test |
| Fetch image bytes for a media URL | `classifyUrl`, with credentials from the page | Existing design. Image bytes go to the local offscreen page only |
| Remote blocklist | Only when `REMOTE_BLOCKLIST_URL` is set. It is empty in this build | NOT TESTED in this round |
| Remote blocklist input cleaning | `cleanRemoteDomains` limits count and length, drops bad lines | VERIFIED by `rules_test.mjs` |
| Any upload of images or verdicts | None | VERIFIED by code audit |
| Test network isolation | Test scripts map all DNS names to 127.0.0.1 | VERIFIED |

If an operator later sets `REMOTE_BLOCKLIST_URL`, the extension fetches an HTTPS
JSON data file. The comments and code treat it as data, not code. A failed
download keeps the packaged list.

## 4. Input and message validation

| Input | Validation | Status |
| --- | --- | --- |
| Model score | Finite number in `0..1`; else error, never safe | VERIFIED, `policy_test.mjs` |
| Label list and items | Array of plain records with a non-empty string class and valid score | VERIFIED |
| Remembered record | Plain object, valid scores, stored verdict `explicit` or `suggestive` | VERIFIED |
| Corrupted memory store | Dropped and rewritten; malformed store cleared | VERIFIED, memory phases 4 and 5 |
| Fresh engine result | Scores must agree with the verdict, or error | VERIFIED |
| Blocklist domains | Cleaned, lowercased, duplicates removed, length capped | VERIFIED, `rules_test.mjs` |
| Custom redirect URL | Must match `^https?://` with no spaces; invalid values are refused by Edge and fall back to block rules | VERIFIED in Edge fallback test |
| External web page messages | No `externally_connectable` in manifest; page scripts cannot call extension messages | VERIFIED by manifest |

A malformed score or record cannot become a clean/safe picture. It produces an
error or a fresh scan.

## 5. Findings

| Severity | Finding | State |
| --- | --- | --- |
| High | None found in the reviewed scope | - |
| Medium | Media memory stores full URLs on disk | Accepted design, user can clear memory |
| Low | The background message handler does not check `sender` for internal messages | Accepted for this build; no external messaging is enabled |
| Low | A custom redirect URL such as `http://[bad` passes the options check and is refused by Edge; the worker falls back to plain block rules and shows the error | Verified safe fallback. A stricter URL check in options could be added later |
| Informational | `host_permissions: <all_urls>` is broad | Needed for blocking and page media scanning; unchanged from earlier releases |

No new permission, remote code or network destination was added in v0.14.

## 6. Not tested and limits

| Item | Status |
| --- | --- |
| Independent security review or penetration test | NOT TESTED |
| Chrome extension security review | NOT TESTED |
| Store policy review for 0.14.1 | NOT TESTED; no new ZIP built |
| Remote blocklist server behaviour and TLS | NOT TESTED |
| Real attacker-controlled model output | Partially covered by invalid-input tests; no fuzzing run |
| Screen reader and OS-level privacy controls | NOT TESTED |
