# v0.14.0 / proposed v0.14.1 Change Audit

Date: 15 December 2026
Scope: repository state, baseline, five implementation commits, visual verification fixes, release proposal.
No new feature, model, category or platform was added.

---

## 1. Git state

### As found before setup

| Check | Result |
| --- | --- |
| Repository root | `C:/Users/atnkh` (the Windows user profile, not the project) |
| Branch | `master` |
| Commits | **0** (`fatal: your current branch 'master' does not have any commits yet`) |
| `git status --short` in `guardian/` | `?? ./` (the whole folder is untracked) |
| `git diff --stat` | empty (nothing tracked) |
| `git diff --check` | empty (nothing tracked) |
| Tracked modified files | none (no tracked files exist) |
| Untracked | everything under `guardian/`; the home profile also shows many untracked personal folders |

The user-profile repository at `C:/Users/atnkh` had no commits and was left untouched.

### Repository set up for v0.14

- Git was initialized only inside the project folder `guardian/`, branch `master`
  (`C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian`).
- `git rev-parse --show-toplevel` must report this `guardian/` folder before every
  Git operation. It does.
- `dist/` (release ZIPs and unpacked copies), `__pycache__/` and `logs/` are ignored.
- **v0.13.0 is a reconstructed baseline, not original Git history.** No earlier
  commits existed. `extension/` was restored byte-for-byte from the preserved
  0.13.0 ZIP. The 0.13.0 package contains only the extension; tool and
  documentation files from 0.13.0 were not preserved separately.

## 2. Baseline identification

The release baseline is the preserved package, not a commit:

| Artifact | SHA-256 | Files |
| --- | --- | --- |
| `dist/pornguard-ai-0.12.0.zip` | `5f1a14261c1c24eb2247173c835bea1505e24e6e6e58ed8e6b9d697e245a75ce` | 29 |
| `dist/pornguard-ai-0.13.0.zip` | `eb62a2f53b78bd1f5fd993d69fbc35474f6282fd2f396da678cc1bc3ca60279d` | 29 |
| `dist/pornguard-ai-0.14.0.zip` | `124253691dd5347c08e1a22815e98c1f176010ed0ffb44913cdbfcf5bf5e8ac3` | 30 |

- **v0.13.0 baseline = `dist/pornguard-ai-0.13.0.zip`.** It matches commit 1 for all 29 files.
- Commit 3 matches `dist/pornguard-ai-0.14.0.zip` for all 30 files.
- The preserved 0.14.0 ZIP does **not** contain commits 4, 5 or 6. It is treated
  as an existing release, not as the verification target.
- No existing ZIP was rebuilt or overwritten in this work.
- The model file is unchanged in all packages:
  `extension/models/nudenet-320n.onnx` SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.

## 3. Change inventory

### 3.1 Extension 0.13.0 to 0.14.0 package (commits 1 to 3)

| File | Group | Change |
| --- | --- | --- |
| `extension/policy.js` | v0.14 policy architecture | New. Label sets, `SENSITIVITY`, `verdictFromScores`, `scoreVerdict`. Pure, no imports, no browser API |
| `extension/engine.js` | v0.14 policy architecture | Removes the moved labels/thresholds/`scoreVerdict`; imports `scoreVerdict` from `policy.js` |
| `extension/background.js` | v0.14 policy architecture | Imports `verdictFromScores` from `policy.js`; `memoryVerdict` uses it; `scheduleSave()` duplicate removed |
| `extension/offscreen.js` | Cleanup | `readBytes` byte-buffer branch removed |
| `extension/rules.js` | Test correction (bug fix) | `groupDomains` measures the real regex; `MAX_REGEX_CHARS` 110 to 120; curated list 33 groups (66 dynamic rules) |
| `extension/manifest.json` | Release packaging | Version `0.13.0` to `0.14.0`. Permissions unchanged: `storage`, `declarativeNetRequest`, `alarms`, `offscreen` |
| `tools/policy_test.mjs` | v0.14 policy architecture | New test file |
| `build.py` | Release packaging | `policy.js` in required files and store scan |

### 3.2 Commit 4: policy and memory hardening

| File | Change |
| --- | --- |
| `extension/policy.js` | `isScore` accepts only finite numbers in `0..1`. `verdictFromScores` returns `{error:"invalid-score"}`. `scoreVerdict` rejects malformed labels and scores. `rememberedVerdict` accepts only a plain record with valid scores and a stored `explicit` or `suggestive` verdict |
| `extension/background.js` | `loadMemory` drops corrupted records and schedules a save. `remember` rejects invalid scores and verdicts; it never changes a bad score to zero. `classifyUrl` deletes an invalid record and asks for a fresh scan. `freshResultError` requires scores that agree with the verdict. `cachedVerdicts` omits and removes invalid records |
| `tools/policy_test.mjs` | 26 tests to 127 tests: threshold boundaries, NaN, Infinity, missing, string, null, out-of-range scores, malformed labels, malformed records |
| `tools/memory_test.mjs` | New phases 4 and 5: corrupted records, corrupted memory store, fresh-scan path, invalid `rememberMedia` input |

Thresholds did not change:
`low [0.45, 0.75]`, `medium [0.3, 0.6]`, `high [0.18, 0.45]`.

### 3.3 Commit 5: protection status and browser tests

| File | Change |
| --- | --- |
| `extension/settings.js` | New `protectionState({enabled, engine, ruleMode, ruleError})` helper. States: `disabled`, `error`, `rules_unavailable`, `ai_unavailable`, `partial`, `operational`, `starting`. Returns `{state, tone, done, text}` |
| `extension/popup.js`, `extension/options.js` | Use `protectionState`. Refresh status when settings or rule state changes |
| `extension/popup.html`, `extension/options.html` | Amber `.dot.warn` style. Status text for each state |
| `tools/status_test.mjs` | New. 54 tests of state precedence, tone, text and polling stop/continue |
| `tools/browser_status_test.py` | New Edge test. 18 checks across enabled, disabled, failed rules, partial rules, AI unavailable, both failed and disabled with unavailable AI |
| `tools/browser_lifecycle_test.py` | New Edge test with temporary profile. 22 checks |
| `tools/browser_smoke.py`, `tools/browser_smoke_report.json` | Updated smoke run and report |
| `tools/browser_status_report.json`, `tools/browser_lifecycle_report.json` | Evidence |

### 3.4 Commit 6: visual verification fixes and audit reports

Visual inspection of real Edge screenshots found three defects in the commit 5 UI:

1. **Options banners stayed visible in every state.** `.banner { display: flex; }`
   overrode the browser `hidden` rule. The "Protection is locked." banner and an
   empty rule banner with **Try again** showed in normal operation. This was a
   `FAILED` check before the fix. The fix is `.banner[hidden] { display: none; }`.
2. **Switches had no visible keyboard focus and no accessible name.** The checkbox
   input has `opacity: 0`. A keyboard user could tab to it but saw no ring. Screen
   readers had no label. The fix adds a `:focus-visible` outline on the visible
   switch and `aria-label` text for popup, options, category and disabled premium
   switches.
3. **The "Try again" button wrapped to two lines** in the long partial-protection
   banner. The fix adds `flex: none; white-space: nowrap` to `.banner button`.

New verification tools and evidence:

| File | Change |
| --- | --- |
| `tools/browser_ui_capture.py` | Captures real Edge screenshots of popup, options and block page states. Checks text overflow, hidden banners, tab order, focus outline and accessible names |
| `tools/browser_ui_report.json` | 24 checks, all pass |
| `V014_UI_SCREENSHOTS/*.png` | 16 screenshots: popup operational, disabled, AI unavailable, rules unavailable, partial, focused switch; options operational (viewport and full page), disabled, AI unavailable, rules unavailable (1280 and 760 px), partial, focused switch; block page desktop and mobile |
| `tools/browser_fallback_test.py` | Direct Edge test of the real rule-refusal fallback path |
| `tools/browser_fallback_report.json` | 9 checks, all pass |
| `tools/browser_perf_test.py` | Same-harness timing comparison of `0.13.0` ZIP against current code, 3 runs each, alternating order |
| `tools/browser_perf_report.json` | Timings and methodology |
| `tools/browser_smoke_report.json`, `tools/browser_status_report.json`, `tools/browser_lifecycle_report.json` | Reports from the final code |

### 3.5 Documentation and audit files

New in commit 6:
`V014_POLICY_AUDIT.md`, `V014_UI_AUDIT.md`, `V014_LIFECYCLE_REPORT.md`,
`V014_PERFORMANCE_REPORT.md`, `V014_PRIVACY_SECURITY_REPORT.md`,
`V014_TEST_REPORT.md`, `V014_RELEASE_PROPOSAL.md`.
Updated: `V014_CHANGE_AUDIT.md`, `CHANGELOG.md`.

## 4. Important implementation decisions

| Decision | Reason |
| --- | --- |
| Reconstruct 0.13.0 from the preserved ZIP in commit 1 | No original Git history existed. The ZIP is the only byte-exact baseline |
| Keep all Git work inside `guardian/` | The parent profile repository had no commits and personal files. It stays untouched |
| One pure policy file (`policy.js`) | Fresh scans and remembered scores must use one verdict rule and one threshold table |
| Reject an invalid score; never change it to zero | Zero looks like a clean picture. A bad score must be an error, not a safe verdict |
| Drop a corrupted memory record and ask for a fresh scan | A stored record is an optimisation only. It must never hide or invent a verdict |
| A fresh result must have scores that agree with its verdict | This stops a malformed engine answer from looking safe |
| Shared `protectionState` helper for popup and options | Both pages must agree on what "on", "off", "partial" and "unavailable" mean |
| Disabled wins over all other states | A user who turns protection off must not see an error or "AI ready" message |
| Rules unavailable is red; partial protection is amber | The user must see that site blocking failed or that only the block page is missing |
| Verify the existing UI in Edge before editing | Commits 4 and 5 had no visual proof. Screenshots found real defects that DOM text checks missed |
| Fix visual defects before recommending release | A banner that says "Protection is locked" in normal use is not acceptable in a release |
| Test copies may add `declarativeNetRequestFeedback`, `selftest.js`, `probe.html`, or a helper with `management` | Test-only tools. The release package does not contain them |
| Treat preserved 0.14.0 ZIP as an existing release | Its bytes do not contain commits 4 to 6. The fixes need a new patch version |
| Propose version 0.14.1, not 0.15.0 | No new model, category, platform or feature. Roadmap keeps 0.15.0 for measured AI quality |

## 5. Verified results

All checks below ran on the final code in this commit.

| Area | Result | Status |
| --- | --- | --- |
| `policy_test.mjs` | 127 of 127 | VERIFIED |
| `status_test.mjs` | 54 of 54 | VERIFIED |
| `rules_test.mjs` | 68 of 68 | VERIFIED |
| `content_test.mjs` | 47 of 47 | VERIFIED |
| `memory_test.mjs` phases 1 to 5 | 8, 8, 8, 13, 4 checks, all pass | VERIFIED |
| `parity_test.py` | Pass, math within 0.001, browser path within 0.05, one known border case | VERIFIED |
| `build.py check` | OK, version 0.14.0, 150 curated + 501,245 big list domains, 502 static rules | VERIFIED |
| Edge smoke test | 17 of 17 | VERIFIED |
| Edge status test | 18 of 18 | VERIFIED |
| Edge lifecycle and recovery test | 22 of 22 | VERIFIED |
| Edge real fallback test | 9 of 9 | VERIFIED |
| Edge UI screenshots and checks | 24 of 24, 16 screenshots inspected | VERIFIED |
| Edge performance comparison | 3 runs per version, all timing steps pass | VERIFIED |
| Existing ZIP hashes unchanged | Yes | VERIFIED |
| Model hash unchanged | Yes | VERIFIED |

## 6. Not verified or partially verified

| Item | Status | Note |
| --- | --- | --- |
| Google Chrome | NOT TESTED | Only Microsoft Edge 159.0.4402.55 is installed and used |
| AI precision, recall, miss rate | NOT MEASURED | No labelled picture set was used. Do not claim accuracy |
| Real social feed blur | NOT TESTED | Synthetic pictures and a fake DOM only |
| Screen reader use | NOT TESTED | Accessible names and tab order were checked in the DOM, not with a screen reader |
| High contrast and OS display scaling | NOT TESTED | Normal scale screenshots only |
| Chrome/Edge store update from 0.14.0 to 0.14.1 | NOT TESTED | No new ZIP was built |
| Remote blocklist download | NOT TESTED in this round | `REMOTE_BLOCKLIST_URL` is empty |
| Parity border case | KNOWN LIMIT | `suggestive-tall.jpg [low]` gives `suggestive` in JS and `safe` in Python (scores 0.7526 / 0.7454 at the threshold) |
| Rules-unavailable screenshot | PARTIALLY VERIFIED | The `failed` storage state is synthetic. The real refusal path is verified separately in `browser_fallback_report.json` |

## 7. Commit layout applied

| Commit | Hash | Contents |
| --- | --- | --- |
| 1 | `8e3b93315b2acc835de25b8ab791b7709a610150` | Reconstructed v0.13.0 baseline: `extension/` from the 0.13.0 ZIP plus preserved project files |
| 2 | `064d7a45858e98757d60d1f4b8b28369d8aee4dc` | v0.14.0 policy split: `policy.js`, `engine.js`, `background.js`, `manifest.json`, `tools/policy_test.mjs`, `build.py` |
| 3 | `d5bafdfa48b64e5a976177ee53e3935f3e305753` | v0.14.0 rules regex fix, offscreen cleanup, smoke wait fix, tool and doc updates |
| 4 | `887f9378a5351911c3de80abafb2a9fb5db14330` | Policy and memory hardening against invalid scores and corrupted records; expanded tests |
| 5 | `81ee698cb3129078ed3d09f655eda844d1d6a784` | Popup and options protection status; amber dot; status, lifecycle and smoke tests and reports |
| 6 | this commit | Visual verification fixes, Edge fallback/UI/performance tests, audit reports, changelog and release proposal |
