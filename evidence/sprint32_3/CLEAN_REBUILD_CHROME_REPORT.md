# Sprint 32.3 — Clean Package Recovery and Chrome Acceptance Report

Date: 2026-12-23 (UTC)

Branch: `work/sprint32-product-remediation-20261222`

## 1. Clean source environment

- Expected remote HEAD: `de4dd91380c1a2b6d9384eea8f31017c63a6c922`
- Verified remote HEAD: `de4dd91380c1a2b6d9384eea8f31017c63a6c922` (match)
- Fresh detached Git worktree: `../guardian-sprint27-clean-20261223`
- Worktree source commit: `de4dd91380c1a2b6d9384eea8f31017c63a6c922` (detached, no branch)
- `git status --porcelain` in the clean worktree: empty before build, after model asset copy, and after build output (dist/ is ignored)
- The previous dirty working directory was not used for the build. The existing main worktree and its unrelated changes were preserved.
- Only the pinned model asset was copied into the clean worktree from the existing verified asset (`extension/models/notsosafety-nano.onnx`); no source file was copied from the old ZIP or old staging.

## 2. Committed source audit (Phase 2)

- Packaged JavaScript files in the clean worktree: 52 (`.js` and `.mjs` under `extension/`)
- Conflict marker scan (`<<<<<<<`, standalone `=======`, `>>>>>>>`): **0 markers** in any committed JS file, including `background.js`, `blocked.js`, `settings.js`.
- Evidence: `evidence/sprint32_3/clean_source_audit.json`
- Syntax check:
  - Bun browser-target build check: 51 of 52 files pass. The only rejection is third-party `vendor/ort/ort-wasm-simd-threaded.mjs`, because Bun `--target=browser` rejects its Node detection branch `await import("worker_threads")` at bundle time. That is a bundle-target rule, not a syntax error.
  - Bun.Transpiler syntax parse: **52 of 52 pass, 0 failures**.
  - Evidence: `evidence/sprint32_3/clean_source_syntax.txt`, `evidence/sprint32_3/clean_source_syntax_bun_transpiler.json`

## 3. Build from clean committed source (Phase 3)

Commands run in the clean worktree:

1. `python build.py check --profile model-backed` — exit 0, `OK: the package looks ready to zip`
2. `python build.py zip --profile model-backed` — exit 0

Build output (from the clean worktree `dist/`):

- Package filename: `pornguard-ai-0.14.2-model-backed.zip`
- New ZIP SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`
- ZIP size: 27,432,154 bytes
- ZIP file count: 89
- Sidecar SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` (matches actual ZIP)
- Build manifest source commit: `de4dd91380c1a2b6d9384eea8f31017c63a6c922` (matches worktree HEAD)
- Build manifest archive SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` (matches)
- Model path: `models/notsosafety-nano.onnx`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` (matches expected)
- Model size: 19,870,256 bytes (matches expected)

The previous invalid ZIP `e0854876…` was not used. It is archived locally as `dist/pornguard-ai-0.14.2-model-backed.INVALID-e0854876.zip`.

## 4. New ZIP audit (Phase 4)

Audit results from `evidence/sprint32_3/clean_rebuild_zip_audit.json`:

- Conflict markers in packaged JS files: **none** (52 packaged `.js`/`.mjs` files scanned).
- Packaged JS syntax parse (Bun.Transpiler): **52 of 52 pass, 0 failures** (`evidence/sprint32_3/clean_rebuild_zip_syntax.json`).
- ZIP versus freshly created staging directory (`dist/staging/model-backed/extension`):
  - 89 files in ZIP, 89 files in staging
  - Files missing from ZIP: none
  - Extra files in ZIP: none
  - Content mismatches: none
  - `background.js`, `blocked.js`, `settings.js`: byte-for-byte match with staged source
- Build manifest versus ZIP:
  - Manifest member count 89 equals ZIP file count 89
  - No missing, extra, or mismatched member hash or size
- Build manifest source commit: `de4dd91380c1a2b6d9384eea8f31017c63a6c922` (correct)
- ZIP checksum equals `.sha256` sidecar (correct)
- Model SHA and size match expected values (correct)

All Phase 4 integrity checks passed.

## 5. Chrome exact-package product acceptance (Phase 5)

Command:

`python tools/exact_zip_product_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip --browser chrome --expected-zip-sha 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0 --out evidence/sprint32_3/product_chrome_clean_rebuild.json --screenshots evidence/sprint32_3/screenshots`

- Browser: Google Chrome 159.0.8154.113, headless with `--headless=new`, clean temporary profile.
- Exit code: 0
- Result: **29 of 29 steps passed, `all_pass: true`, `partial: false`**
- Report: `evidence/sprint32_3/product_chrome_clean_rebuild.json`
- Stdout log: `evidence/sprint32_3/product_chrome_clean_rebuild_stdout.txt`
- Browser logs: `evidence/sprint32_3/product_chrome_clean_rebuild_exact_browser.log`, `evidence/sprint32_3/product_chrome_clean_rebuild_rules_browser.log`
- Screenshots updated: `evidence/sprint32_3/screenshots/settings_desktop_chrome.png`, `ai_engine_chrome.png`, `settings_narrow_chrome.png`, `block_page_chrome.png`

Stage results:

| Stage | Result | Elapsed |
| --- | --- | --- |
| zip verify and extract | PASS | 0.34 s |
| browser connection (exact ZIP) | PASS | 2.85 s |
| extension identification (exact ZIP) | PASS — id `nkoagjpaafnmkeglbigdnajpnenppabp`, `chrome.runtime.id` and manifest name verified from options page | 0.53 s |
| options page loading | PASS | 1.28 s |
| settings UI checks | PASS 7/7 | 0.01 s |
| engine status before initialization | PASS — `modelFree: false`, model SHA `28618498…` | 0.0 s |
| engine warm-up | PASS — warm button clicked | 0.0 s |
| engine ready-state polling | PASS — `AI engine ready` | 0.52 s |
| engine status after initialization | PASS — `modelVersion: v0.10-preview`, pinned SHA, `ready: true` | 0.0 s |
| screenshots and layout checks | PASS — no narrow overflow | 1.37 s |
| site-exit setting persistence | PASS — saves `explicit_only`, persists after reload | 1.14 s |
| console error check | PASS — 0 console errors | 0.0 s |
| AI block page check | PASS — AI Protection Triggered page loads | 2.15 s |
| browser connection (rules copy) | PASS | 2.94 s |
| extension identification (rules copy) | PASS | 0.51 s |
| DNR checks | PASS 12/12 | 1.52 s |
| allowlist check | PASS — priority-300 allow rule is the top match for allow-check.test | 0.34 s |

### Individual product-test results

1. zip sha256 matches expected — PASS
2. exact ZIP extension loaded in clean profile — PASS
3. obsolete model upload/install controls are absent — PASS
4. misleading no-model copy is absent — PASS
5. disabled desktop/partner placeholders are absent — PASS
6. automatic site-exit offers off, explicit_only and explicit_and_suggestive — PASS
7. Blur and Hide options still exist — PASS
8. diagnostics and settings backup sit under Advanced tools — PASS
9. no horizontal overflow on desktop settings page — PASS
10. settings engine status is not a missing-model state — PASS
11. packaged AI engine initializes and the settings page reports ready — PASS
12. engine reports pinned model revision and SHA — PASS
13. no horizontal overflow on a narrow viewport — PASS
14. automatic site-exit setting saves explicit_only — PASS
15. automatic site-exit setting persists after reload — PASS
16. no console errors on the settings page — PASS
17. AI block page explains the AI redirect — PASS
18. adult static ruleset is enabled in the browser — PASS (`['adult']`)
19. stored adult ruleset health is enabled with no error — PASS
20. dynamic rules are active in redirect mode with no rule error — PASS (`ruleMode: redirect`, 66 dynamic rules)
21. xhamster.com root matches a block rule — PASS (`_dynamic` rule 4)
22. www.xhamster.com matches the same block rule — PASS
23. media.xhamster.com subdomain matches the same block rule — PASS
24. clean domain example.org has no match — PASS
25. look-alike xhamster.com.evil.test does not match the adult domain-list rule — PASS
26. hotmaals.art root matches a packaged block rule — PASS (`_dynamic` rule 64)
27. www.hotmaals.art matches the same packaged block rule — PASS
28. look-alike hotmaals.art.evil.test does not match the adult domain-list rule — PASS
29. allowlisted website is allowed by a priority-300 allow rule — PASS

## 6. Website matching summary

- `hotmaals.art`: blocked by dynamic rule 64.
- `www.hotmaals.art`: matches the same dynamic rule 64.
- `xhamster.com`, `www.xhamster.com`, `media.xhamster.com` (subdomain): all match the same dynamic rule 4.
- `xhamster.com.evil.test` and `hotmaals.art.evil.test`: do not match the adult domain-list rule.
- `example.org`: no match.
- Allowlist entry `allow-check.test`: priority-300 allow rule is the top match.

All matching was done with the browser's `testMatchOutcome` API. No adult website was opened.

## 7. Remaining failures and open items

- No failure in this Chrome product acceptance run.
- Edge exact-package product acceptance for the new ZIP `5ccd83f6…`: not run.
- Chrome and Edge AI inference, video, site-exit acceptance, diagnostics privacy, and failure-probe suites for the new ZIP: not run.
- AI accuracy is not yet established and is not claimed.
- Provenance note: in the clean source commit `de4dd91`, `extension/blocklist.txt` contains the curated `hotmaals.art` entry and is packaged, while the canonical `blocklist.txt` in that commit does not contain it (the addition exists only as an uncommitted change in the old dirty worktree). The rebuilt ZIP is correct because `build.py zip` packages `extension/blocklist.txt`. Recording the curated entry in the canonical `blocklist.txt` should be done in a later authorized change.
- Distribution flags remain unchanged: `public_distribution_authorized=false`, `training_data_cleared=false`.
- No model replacement, threshold change, fine-tuning, feature work, main merge, public release, or store submission.

## 8. Status for this instruction

Chrome product acceptance passed against the clean rebuilt exact package `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`.

Stopped after this step as instructed. Edge acceptance and the remaining suites were not started.
