# v0.14 Complete Test Report

Date: 15 December 2026
Code state: commit 6 (visual fixes and audit reports).
Browser: Microsoft Edge 159.0.4402.55 on Windows 11.

Every test below ran on the final code after the commit 6 UI fixes, unless a
different time is shown.

---

## 1. Automated unit and logic tests

| Command | Result | Status |
| --- | --- | --- |
| `"$FREEBUFF_BUN" tools/policy_test.mjs` | 127 passed, 0 failed | VERIFIED |
| `"$FREEBUFF_BUN" tools/status_test.mjs` | 54 passed, 0 failed | VERIFIED |
| `"$FREEBUFF_BUN" tools/rules_test.mjs` | 68 passed, 0 failed | VERIFIED |
| `"$FREEBUFF_BUN" tools/content_test.mjs` | 47 passed, 0 failed | VERIFIED |
| `GUARDIAN_TEST_STORE=<tmp> "$FREEBUFF_BUN" tools/memory_test.mjs --phase=1` | 8 passed, 0 failed | VERIFIED |
| Phase 2 (same store file) | 8 passed, 0 failed | VERIFIED |
| Phase 3 (fresh store file) | 8 passed, 0 failed | VERIFIED |
| Phase 4 (fresh store file) | 13 passed, 0 failed | VERIFIED |
| Phase 5 (fresh store file) | 4 passed, 0 failed | VERIFIED |
| `python tools/parity_test.py` | OK: engine matches detector within 0.001; browser path within 0.05. One known border case | VERIFIED |
| `python build.py check` | OK: version 0.14.0; 150 curated + 501,245 big-list domains; 502 static rules; package 35.4 MB; model 11.6 MB | VERIFIED |

### Parity border case (known limit, not a regression)

`suggestive-tall.jpg [low]`: the browser engine gives `suggestive` and the Python
detector gives `safe`. Scores are 0.7526 / 0.7454 and sit on the threshold. This is
the same case recorded in v0.13.0.

## 2. Edge browser tests

| Test | Command | Result | Evidence | Status |
| --- | --- | --- | --- | --- |
| Smoke test | `python tools/browser_smoke.py` | 17 of 17 | `tools/browser_smoke_report.json` | VERIFIED |
| Status states | `python tools/browser_status_test.py --out tools/browser_status_report.json` | 18 of 18 | `tools/browser_status_report.json` | VERIFIED |
| Lifecycle and recovery | `python tools/browser_lifecycle_test.py --out tools/browser_lifecycle_report.json` | 22 of 22 | `tools/browser_lifecycle_report.json` | VERIFIED |
| Real rule-refusal fallback | `python tools/browser_fallback_test.py --out tools/browser_fallback_report.json` | 9 of 9 | `tools/browser_fallback_report.json` | VERIFIED |
| UI screenshots and keyboard checks | `python tools/browser_ui_capture.py` | 24 of 24 | `tools/browser_ui_report.json`, `V014_UI_SCREENSHOTS/` | VERIFIED |
| Performance comparison | `python tools/browser_perf_test.py --runs 3` | 3 runs per version; timing gate passes | `tools/browser_perf_report.json` | VERIFIED |

### Smoke test details (15 December 2026 10:03:07)

- Dynamic rules: 66, mode `redirect`, no rule error.
- Static ruleset `adult` enabled, 501,395 blocked sites reported, 329,498 static
  rule slots left.
- Listed domains matched 7 of 7; control domains clear 6 of 6.
- A blocked address landed on `blocked.html`; a control page opened.
- Ruleset off removed big-list matches; curated list still blocked; ruleset on
  restored matches.
- Queue test: 20 requests, 9 verdicts, 11 `busy`, 0 invented verdicts.
- Selftest passed: cold 354.4 ms, warm median 154.2 ms, warm max 183.2 ms, wide
  117.8 ms, tall 105.8 ms. These smoke timings have an earlier warm-up step; see
  `V014_PERFORMANCE_REPORT.md` for the controlled comparison.
- Missing model: `ai-failed`, status `unavailable`, never safe; curated rules still
  block.

### Fallback test details (15 December 2026 10:04:05)

- Custom URL `http://[bad` makes Edge refuse the redirect rules.
- Worker falls back to 66 plain block rules, mode `block`, error kept.
- A curated domain matches a `block` action.
- Real navigation to a blocked domain stops with `net::ERR_BLOCKED_BY_CLIENT`, no
  block page.
- Popup shows amber partial protection; options shows the rule banner and error.
- Clearing the URL restores redirect mode and a green popup.

### UI test details (15 December 2026 09:59:29)

- 16 screenshots captured and inspected.
- Hidden lock and rule banners are not visible in operational and disabled options.
- Popup and options text wraps without horizontal overflow at 300 px popup,
  1280 px options and 760 px options.
- Keyboard tab order reaches the switches; switches show a 2 px blue focus outline
  and have accessible names.
- Block page shows a harmless `example.test` host on desktop and mobile sizes.

## 3. What this test set did not verify

| Item | Status | Note |
| --- | --- | --- |
| Google Chrome | NOT TESTED | Edge only |
| AI precision, recall and miss rate | NOT MEASURED | No labelled picture set. Do not claim accuracy |
| Real social feed blur or real site blocking | NOT TESTED | Synthetic pictures, fake DOM, DNS mapped to 127.0.0.1 |
| Real video playback and frame sampling | NOT TESTED | Content tests use a fake DOM |
| Screen reader, high contrast and OS display scaling | NOT TESTED | DOM and normal screenshots only |
| Store install and update flow from 0.14.0 to 0.14.1 | NOT TESTED | No new ZIP built |
| Remote blocklist download | NOT TESTED | URL is empty in this build |
| Long-duration timer lock and alarm across days | NOT TESTED | No long soak test |
| Independent security audit | NOT TESTED | Project self-audit only |

## 4. Existing release artifacts

| Artifact | SHA-256 | State |
| --- | --- | --- |
| `dist/pornguard-ai-0.12.0.zip` | `5f1a14261c1c24eb2247173c835bea1505e24e6e6e58ed8e6b9d697e245a75ce` | Unchanged |
| `dist/pornguard-ai-0.13.0.zip` | `eb62a2f53b78bd1f5fd993d69fbc35474f6282fd2f396da678cc1bc3ca60279d` | Unchanged |
| `dist/pornguard-ai-0.14.0.zip` | `124253691dd5347c08e1a22815e98c1f176010ed0ffb44913cdbfcf5bf5e8ac3` | Unchanged; does not contain commits 4 to 6 |

No new ZIP was created. The model file hash is unchanged:
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
