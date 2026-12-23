# Sprint 32.3 — Final Harness Integration Repair: Chrome Product Acceptance Failure Report

Date: 2026-12-23 (UTC)

Branch: `work/sprint32-product-remediation-20261222`

Starting HEAD: `ae35d643e2892714a835a6a60fd5606705bd4a90`

## 1. ZIP identity verified before execution

- File: `dist/pornguard-ai-0.14.2-model-backed.zip`
- SHA-256: `e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b`
- Check file: `evidence/sprint32_3/zip_sha_check.txt`
- The ZIP was not modified, rebuilt, or replaced.

## 2. Harness work completed

- `tools/browser_smoke.py`:
  - `Browser.connect()` now only connects and records the id returned by `Extensions.loadUnpacked`. It does not create an unverified page session.
  - `send()`, `attach()`, `evaluate()`, and `targets()` have CDP timeouts.
  - `find_extension_by_origin_page()` always creates `chrome-extension://<id>/options.html`, waits for page ready, verifies `chrome.runtime.id == loaded id`, and verifies the manifest name. It returns `(ext_id, created, page_session)`.
  - Failed probe pages are closed.
  - `phase_one()` and `phase_two()` (model-free) both always use `find_extension_by_origin_page()`; no local `session` can be uninitialised.
  - `find_extension()` remains only as a compatibility wrapper that calls the new helper.
- Callers updated to always use `find_extension_by_origin_page()`:
  - `tools/exact_zip_product_test.py` (both browser discovery paths: exact ZIP and rules copy; the rules-copy browser is now headless, not headful)
  - `tools/exact_zip_ai_test.py`
  - `tools/exact_zip_video_test.py`
  - `tools/site_exit_acceptance_test.py`
  - `tools/ai_failure_probe.py` (also updated stale expected ZIP SHA to `e0854876…`)
  - `tools/browser_smoke.py`
- `tools/exact_zip_product_test.py` now logs every stage and applies timeouts. On failure it writes a partial JSON report with `failed_stage`, `last_completed_stage`, `timeline` with elapsed times, the exception, and copies of browser logs.

## 3. Runs executed

### 3.1 Chrome discovery smoke — PASS

Command: `python tools/browser_smoke.py --browser chrome --out evidence/sprint32_3/browser_smoke_chrome.json`

- Browser: Google Chrome 159.0.8154.113, headless `--headless=new`.
- Extension identified from `chrome-extension://<id>/options.html`, runtime id verified, manifest name verified.
- Result: 17/17 checks passed, including model-free phase (extension identified from origin page).
- Evidence: `evidence/sprint32_3/browser_smoke_chrome.json`, `evidence/sprint32_3/browser_smoke_chrome_stdout.txt`.
- Note: `browser_smoke.py` copies `extension/` from the repository. This smoke did **not** test the exact ZIP.

### 3.2 Edge discovery smoke — PASS

Command: `python tools/browser_smoke.py --browser edge --out evidence/sprint32_3/browser_smoke_edge.json`

- Browser: Microsoft Edge 159.0.4402.72, headless `--headless=new`.
- Result: 17/17 checks passed, including model-free phase.
- Evidence: `evidence/sprint32_3/browser_smoke_edge.json`, `evidence/sprint32_3/browser_smoke_edge_stdout.txt`.
- Note: this smoke also used `extension/` from the repository, not the exact ZIP.

### 3.3 Chrome exact-package product acceptance — FAIL

Command:
`python tools/exact_zip_product_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip --browser chrome --out evidence/sprint32_3/product_chrome.json --screenshots evidence/sprint32_3/screenshots`

- Exit code: 1. Partial JSON report written: `evidence/sprint32_3/product_chrome.json`.
- Elapsed: 209.15 s. Last completed stage: `DNR checks`. Failed stage: `allowlist check` (CDP evaluate timeout after 60 s).
- Browser logs preserved: `evidence/sprint32_3/product_chrome_exact_browser.log`, `evidence/sprint32_3/product_chrome_rules_browser.log`.
- Full log: `evidence/sprint32_3/product_chrome_stdout.txt`.

Stage timeline (from `timeline` in the partial report):

| Stage | Result | Notes |
| --- | --- | --- |
| zip verify and extract | PASS | SHA matches `e0854876…` |
| browser connection (exact ZIP) | PASS | 3.3 s |
| extension identification (exact ZIP) | PASS | id `pheilnpcgcpdfgidiogbcmpjngehnogm`; runtime.id and name verified from options page |
| options page loading | PASS | 1.27 s |
| settings UI checks | PASS (7/7) | DOM structure checks pass |
| engine status before initialization | FAIL | `chrome.runtime.sendMessage({type:"engineStatus"})` returned `{"error":"status-timeout"}` after 15 s |
| engine warm-up | done | button clicked |
| engine ready-state polling | FAIL | 196 attempts over 100 s; text stayed `Checking packaged AI engine…` |
| engine status after initialization | FAIL | `status-timeout`; modelVersion/modelSha256/ready all null |
| screenshots and layout checks | PASS | narrow overflow check passes |
| site-exit setting persistence | FAIL | save returned `not-saved`; after reload value was `off` |
| console error check | FAIL | 2 `Uncaught` errors on the options page |
| AI block page check | FAIL | page shows the generic website-blocked page, not the AI redirect page |
| browser connection (rules copy) | PASS | 3.35 s |
| extension identification (rules copy) | PASS | |
| DNR checks | FAIL | adult static ruleset enabled, but `ruleMode: null`, `ruleError: null`, `dynamicRuleCount: 0`; xhamster.com root and hotmaals.art have no match |
| allowlist check | TIMEOUT | 60 s CDP timeout on `refreshRules` / storage evaluation |

## 4. Root cause of the Chrome product failures (production defect in the exact ZIP)

The Chrome product run did not stall at harness level. It completed each stage and failed because the background service worker never loads from this ZIP.

Direct inspection of the exact ZIP `e0854876…` found unresolved Git merge conflict markers in three shipped JavaScript files:

- `background.js`: markers at lines 243, 247, 252, 258, 262, 275, 412, 414, 417 (e.g. `<<<<<<< Updated upstream`, `=======`, `>>>>>>> Stashed changes`)
- `blocked.js`: markers at lines 45, 61, 71
- `settings.js`: markers at lines 1, 403, 796

Proof:

- Conflict marker scan: `evidence/sprint32_3/zip_conflict_marker_scan.json`
- ZIP vs repository `extension/` diff: `evidence/sprint32_3/zip_vs_repo_diff.json` — 7 shipped files differ: `background.js`, `blocked.js`, `commitment.js`, `content.js`, `dashboard.html`, `dashboard.js`, `settings.js`.
- The repository `extension/` at HEAD contains no conflict markers, and the same files compile cleanly with Bun.
- Extracted ZIP files fail to parse: `bun build` reports `error: Unexpected <<` at `background.js:243:1`, `blocked.js:45:1`, and `settings.js:1:1`.

Consequences seen in Chrome:

1. `background.js` cannot parse, so the MV3 service worker does not start. No `applyRules()` runs: dynamic rules are 0 and stored `ruleMode` is null. The static `adult` ruleset still works because the browser loads it from manifest.
2. No worker means `chrome.runtime.sendMessage` gets no answer: `engineStatus` and `refreshRules` time out.
3. `settings.js` has conflict markers at line 1, so the options page module graph fails: settings handlers do not save (`not-saved`), and the options page reports `Uncaught` console errors.
4. `blocked.js` has conflict markers, so the AI block page falls back to the generic page.

The ZIP does therefore not correspond to the clean repository source at HEAD (or to the previously claimed code commit `bbddd57`). It was built from a working tree that still held merge conflict text. This is a material production defect in the package itself.

## 5. What was not run (stopped as instructed)

- Edge exact-package product acceptance: not started.
- Chrome/Edge AI, video, site-exit, diagnostics, failure-probe suites: not started.
- No production extension code, model, or threshold was changed.
- The ZIP was not rebuilt. Its SHA remains `e0854876…`.

## 6. Decision

**NOT ACCEPTED.** The exact ZIP contains a material production defect (unresolved merge conflict markers that break the background service worker, the settings module, and the AI block page).

Required next action (needs authorisation because it changes package identity):

1. Rebuild the package from clean committed source with no conflict markers.
2. Confirm the new ZIP contains no conflict markers.
3. Compute the new SHA-256 and record it.
4. Rerun the Chrome product acceptance, then Edge product acceptance, then the remaining suites against that new ZIP.
