# Sprint 32.3 — Instruction 2/5: Edge Exact-Package Product Acceptance Report

Date: 2026-12-23 (UTC)

Branch: `work/sprint32-product-remediation-20261222`

## 1. Clean source and package verification

- Expected remote HEAD at start: `e4e2453696611fda9de963ce10f498a45f89c8fc`
- Fetched remote branch and verified remote HEAD: `e4e2453696611fda9de963ce10f498a45f89c8fc` (match)
- Fresh detached worktree: `../guardian-sprint33-instr2-20261223`
- Worktree commit at test start: `e4e2453696611fda9de963ce10f498a45f89c8fc`
- `git status --porcelain` before testing: empty
- The old dirty worktree was not used.

Archived verified ZIP taken byte-for-byte from the primary repository checkout and copied unmodified into the fresh worktree:

- Path: `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`
- SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` (matches required identity)
- Size: 27,432,154 bytes (matches required identity)
- File count: 89 (matches required identity)
- Model path: `models/notsosafety-nano.onnx`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` (matches required identity)
- Model size: 19,870,256 bytes

The ZIP was not rebuilt or modified. The build manifest for this ZIP records source commit `9749f64866a877147a5a2e840eab3124a7a06b25` (the canonical blocklist correction commit). The test worktree commit `e4e2453…` contains the same code and package sources; the commits after `9749f64…` changed only evidence and facts files.

## 2. Test command

```bash
python tools/exact_zip_product_test.py \
  --zip "<absolute path>/dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip" \
  --browser edge \
  --expected-zip-sha 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0 \
  --out evidence/sprint32_3/product_edge_clean_rebuild.json \
  --screenshots evidence/sprint32_3/screenshots
```

- The old default expected SHA (`e0854876…`, invalid archive) was not used. The correct `--expected-zip-sha` value was passed explicitly.
- Browser: Microsoft Edge **159.0.4402.72** (`Edg/159.0.4402.72`), headless with a clean temporary profile.
- Exit code: 0
- Started: `2026-12-23T04:36:40Z`; elapsed: 16.56 s
- The main run uses the unmodified exact ZIP in a clean profile. For rule-match inspection, the test script uses a separate temporary copy with a test-only DNR feedback permission. This copy is separate from the unmodified exact-ZIP browser run and does not change the ZIP or source.

## 3. Acceptance result

- **29 of 29 steps passed**
- `summary`: `{"passed": 29, "total": 29, "all_pass": true}`
- `partial`: `false`
- `failed_stage`: `null`
- `last_completed_stage`: `allowlist check`
- Failed checks: **none**
- Skipped checks: **none**

### Complete check list

| # | Check | Result |
| --- | --- | --- |
| 1 | zip sha256 matches expected | PASS (`5ccd83f6…`) |
| 2 | exact ZIP extension loaded in clean profile | PASS (extension id `cdllghbbfbhemhiabgddkdbbhkgomehi`) |
| 3 | obsolete model upload/install controls are absent | PASS |
| 4 | misleading no-model copy is absent | PASS |
| 5 | disabled desktop/partner placeholders are absent | PASS |
| 6 | automatic site-exit offers off, explicit_only and explicit_and_suggestive | PASS (`['off', 'explicit_only', 'explicit_and_suggestive']`) |
| 7 | Blur and Hide options still exist | PASS (`['blur', 'hide']`) |
| 8 | diagnostics and settings backup sit under Advanced tools | PASS (`True`) |
| 9 | no horizontal overflow on desktop settings page | PASS |
| 10 | settings engine status is not a missing-model state | PASS |
| 11 | packaged AI engine initializes and the settings page reports ready | PASS |
| 12 | engine reports pinned model revision and SHA | PASS (`v0.10-preview`, `28618498…`) |
| 13 | no horizontal overflow on a narrow viewport | PASS |
| 14 | automatic site-exit setting saves `explicit_only` | PASS |
| 15 | automatic site-exit setting persists after reload | PASS (`explicit_only`) |
| 16 | no console errors on the settings page | PASS (0 console errors) |
| 17 | AI block page explains the AI redirect | PASS (`AI Protection Triggered` page) |
| 18 | adult static ruleset is enabled in the browser | PASS (`['adult']`) |
| 19 | stored adult ruleset health is enabled with no error | PASS (`enabled: true`, `error: ''`, 329,460 remaining static rules) |
| 20 | dynamic rules are active in redirect mode with no rule error | PASS (`ruleMode: redirect`, `ruleError: ''`, 66 dynamic rules) |
| 21 | xhamster.com root matches a block rule | PASS (`_dynamic` rule 4) |
| 22 | www.xhamster.com matches the same block rule | PASS (`_dynamic` rule 4) |
| 23 | media.xhamster.com subdomain matches the same block rule | PASS (`_dynamic` rule 4) |
| 24 | clean domain example.org has no match | PASS |
| 25 | look-alike xhamster.com.evil.test does not match the adult domain-list rule | PASS |
| 26 | hotmaals.art root matches a packaged block rule | PASS (`_dynamic` rule 64) |
| 27 | www.hotmaals.art matches the same packaged block rule | PASS (`_dynamic` rule 64) |
| 28 | look-alike hotmaals.art.evil.test does not match the adult domain-list rule | PASS |
| 29 | allowlisted website is allowed by a priority-300 allow rule | PASS (allow rule id 1 is the top match) |

## 4. Engine status and inference counter

- Model provider: `notsosafety-nano-experimental`, allowlisted
- Model: `notsosafety-nano`, revision `v0.10-preview`
- Pinned model SHA-256 reported by the engine: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Execution provider: `wasm`; 1 thread; 4 labels
- Initialization: `success`, 444 ms
- Ready-state poll: ready on attempt 1, text `AI engine ready`
- Inference completed: **0**; inference failed: **0**; timeouts: 0; queue failures: 0
- The engine status was already `ready: true` on the first status read (fast automatic initialization before the pre-warm read). The warm-up button was clicked and the ready state was confirmed.
- No image inference was run in this stage. Model initialization does not prove image inference behavior or AI accuracy. AI accuracy is not established and not claimed.

## 5. Evidence files

Result and logs:

- JSON result: `evidence/sprint32_3/product_edge_clean_rebuild.json`
- Test stdout: `evidence/sprint32_3/product_edge_clean_rebuild_stdout.txt`
- Browser log (exact ZIP run): `evidence/sprint32_3/product_edge_clean_rebuild_exact_browser.log`
- Browser log (rules inspection copy run): `evidence/sprint32_3/product_edge_clean_rebuild_rules_browser.log`

Screenshots written by this run:

- `evidence/sprint32_3/screenshots/settings_desktop_edge.png`
- `evidence/sprint32_3/screenshots/ai_engine_edge.png`
- `evidence/sprint32_3/screenshots/settings_narrow_edge.png`
- `evidence/sprint32_3/screenshots/block_page_edge.png`

The browser logs contain Edge startup messages (a named pipe access message and an `EDGE_IDENTITY` image fetch failure). These are not extension settings-page console errors; the test recorded 0 settings-page console errors. The JSON `browser_logs` field is empty; the log files were written next to the report as listed above.

## 6. Metadata correction

`evidence/sprint32_3/facts.json` now distinguishes:

- Remote HEAD observed at test start / test worktree commit: `e4e2453696611fda9de963ce10f498a45f89c8fc`
- Code and package source commit (ZIP build manifest): `9749f64866a877147a5a2e840eab3124a7a06b25`
- Evidence parent commit: `e4e2453696611fda9de963ce10f498a45f89c8fc`

The facts file does not claim to contain its own final commit SHA. The final pushed branch HEAD is verified separately with `git ls-remote` after commit and push.

## 7. Result and scope

- Result: **PASS — Edge exact-package product acceptance 29/29 against ZIP `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`.**
- Chrome acceptance for the same ZIP SHA remains 29/29.
- AI inference, video, site-exit and diagnostics suites were not started. Stopped after Edge product acceptance as instructed.
- No model replacement, weight change, threshold change, retraining, feature development, rebuild or alteration of the verified ZIP, main merge, public release, or store submission.
- `public_distribution_authorized=false`, `training_data_cleared=false`.
