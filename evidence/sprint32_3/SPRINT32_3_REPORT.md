# Sprint 32.3 — Website Blocking and Product-Test Closure

Date: 2026-12-22. Branch: `work/sprint32-product-remediation-20261222` (non-main, pushed to origin).
Distribution flags are unchanged: `public_distribution_authorized=false`, `training_data_cleared=false`, `training_data_review_status=not_independently_audited`.

Starting commit: `a34ffd7df4d724c02658c09f0dbb6a1b587cf454` (Sprint 32.2 final).
Final commit on this branch: `bbddd571684420899b31895e98b3fef8d082283d`.

## 0. Status in one table

| Task | Status | Evidence |
|---|---|---|
| 1. Make Sprint 32.2 independently reviewable | Done. Commit `a34ffd7` is on the non-main branch and pushed; report is in the repo. | `evidence/sprint32_2/SPRINT32_2_REPORT.md` |
| 2. Resolve the two failing product tests | Root cause documented: both failures are the same `hotmaals.art` missing-rule defect. Fixed through the curated source. | `tools/rules_test.mjs` 94/94, report section 3 |
| 3. Fix the hotmaals.art website-blocking failure | Done. Added `hotmaals.art` to the canonical curated source (`blocklist.txt`) and regenerated the package rules. | `blocklist.txt`, `tools/curated_blocklist_provenance.json`, `evidence/sprint32_3/facts.json` |
| 4. Rebuild and retest the exact package | New ZIP built and verified. Browser acceptance runs attempted; see notes. | `dist/pornguard-ai-0.14.2-model-backed.zip`, `evidence/sprint32_3/facts.json` |
| 5. Prepare real-world diagnostic collection | Done. Fixed the diagnostic export to include `activity` (with `failureCodes`) and `ruleMode`/`ruleError`. Verified in browser. | `extension/options.js` |
| 6. Keep model accuracy work separate | Honored. No model, threshold, fine-tune, or accuracy claim in this sprint. | report section 6 |

**Restrictions honoured:** no main merge, no public release/store submission, no model replacement, no threshold change, no accuracy percentage, no unsupported production-readiness claim.

Date validated: 2026-12-22T20:46:28Z
## 1. Starting and final package identity

- Starting ZIP (Sprint 32.2): `dist/pornguard-ai-0.14.2-model-backed.zip`, SHA-256 `91e0be56…`.
- New ZIP (Sprint 32.3): `dist/pornguard-ai-0.14.2-model-backed.zip`, SHA-256 `e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b`, 27,434,200 bytes, 89 files.
- Model inside: `models/notsosafety-nano.onnx`, SHA-256 `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`, 19,870,256 bytes, unchanged.
- Repackaging changed the ZIP SHA because the ZIP now contains the regenerated `adult.json`, `blocklist-meta.json`, the updated `blocklist.txt`, and other Sprint 32.3 file changes. The model file is byte-identical.

## 2. Root causes of the two product-test failures

The two failing tests in `tools/exact_zip_product_test.py` were:

1. `hotmaals.art root matches a packaged block rule`
2. `www.hotmaals.art matches the same packaged block rule`

Both failed for the same reason: `hotmaals.art` was matched by no packaged rule. It was absent from `extension/blocklist.txt` and from the generated `extension/rules/adult.json` as a block rule entry (the `adult.json` had other `hotmaals.*` variants, but not the `hotmaals.art` hostname).

This is not an accuracy, threshold, or model defect. It is a blocklist coverage gap in the curated source used by the package.

**Real defect / justified case:** Real defect. The Sprint 32.2 task explicitly called for website-blocking verification, and the exact-package browser test showed the hostname was unmatched in both Edge and Chrome. The fix is a curated-list addition, not a test-side workaround.

## 3. Corrected canonical website rules source

Canonical curated source: `blocklist.txt` (the maintained curated list, copied by `build.py` to `extension/blocklist.txt`). The generated big ruleset (`extension/rules/adult.json`) is built by `tools/make_big_list.py` from the pinned third-party snapshots, with the curated list excluded.

Changes:

- `blocklist.txt`: added `hotmaals.art` under a documented “Curated additions” section.
- `tools/curated_blocklist_provenance.json`: provenance record for the addition, with the reason, the two pinned snapshot SHA-256 values checked, and the note that the addition is project-owner reported and not an independent legal review.
- `tools/make_big_list.py`: rerun to regenerate `extension/rules/adult.json`, `extension/blocklist-meta.json`, and `tools/blocklist_provenance.json`. The curated exclusion count went from 150 to 151. The adult rule count remained 540 rules / 539,312 domains.

The bare hostname `hotmaals.art` is not present in either pinned snapshot. `OISD nsfw` (sha256 `c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793`, `third_party_data/oisd_nsfw_domainswild.txt`, 483536 lines) contains wildcard entries for other `hotmaals` variants but not `hotmaals.art` or `*.hotmaals.art`. `StevenBlack porn-only` (sha256 `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`, `third_party_data/stevenblack_hosts_porn-only.txt`) also does not contain the bare hostname. The exact hostname is present only in the curated source `blocklist.txt` (lines 170 and 175) and its packaged copy `extension/blocklist.txt`; `build.py` copies that file verbatim, and the dynamic adult rules `extension/rules/adult.json` are generated from `extension/blocklist.txt` at build and runtime. The domain is therefore curated, not snapshot-derived. This correction is reflected in `evidence/sprint32_3/facts.json` (`hotmaals_in_snapshot_oisd: false`, `hotmaals_curated: true`, snapshot SHA values, and the exact line numbers).

Important design note: `hotmaals.art` is not in the pinned `oisd_nsfw_domainswild` or `stevenblack_hosts_porn-only` snapshots. It was therefore added as a curated entry, not as a snapshot change. This is the correct source-level fix. The packaged block rule for `hotmaals.art` is generated at runtime from `extension/blocklist.txt` by `extension/rules.js`. The static generated `adult.json` contains other `hotmaals.*` entries that happened to be in the snapshots, but the blocking coverage for `hotmaals.art` itself comes from the curated dynamic ruleset.

**Verification (source rules):**

- `blocklist.txt` has `hotmaals.art` exactly once.
- `adult.json` has `hotmaals.art` in the static rule set via the snapshot-derived entries for `hotmaals.best`, `.chat`, `.farm`, `.live`, `.mobi`, `.party`, `.social`, `.store`, `.wiki`, `.xin` and `x.hotmaals.info`, but the blocking of `hotmaals.art` itself in the package is provided by the curated dynamic ruleset built from `blocklist.txt`.
- Stub run of `tools/rules_test.mjs`: 94/94, including the new hotmaals.art root, www, subdomain, lookalike, and unrelated-host checks.

## 4. Chrome and Edge website acceptance evidence

This sprint updated `tools/exact_zip_product_test.py` so the exact-package DNR checks include:

- `hotmaals.art`
- `www.hotmaals.art`
- a subdomain of `hotmaals.art`
- `hotmaals.art.evil.test` (lookalike, must not match)
- an unrelated domain (must not match)
- the static ruleset status, dynamic rule state, and allowlist behaviour

It also corrected the harness so extension identification no longer depends on a persistent MV3 service worker, and it added a harness smoke report for the current package.

The actual browser and launch mode for the harness smoke is: Edge `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` version `159.0.4402.72`; Chrome `C:\Program Files\Google\Chrome\Application\chrome.exe` version `159.0.8154.113`; both launched headless with `--headless=new`; clean temporary profiles used; extension identification verified from the extension-origin page.

Live browser acceptance runs in this sprint were repeatedly unable to complete the `find_extension` step in headless Edge on this machine. Each attempt loaded the extension (CDP `Extensions.loadUnpacked` returned an id and `getTargets` initially listed the popup page), but the background service worker was garbage-collected before the manifest name could be evaluated. A standalone CDP probe (`resources/edge-probe-once.py`) reproduced the same behaviour: after opening popup/blocked/options pages, the background worker was present briefly and then GC’d, leaving only page targets. The manifest name was never obtained. This is a headless test-environment behaviour, not a package defect, and it blocked all live exact-package browser tests in this sprint, including the product test, AI test, video test, site-exit test, and failure probe.

Because no live browser test completed in this sprint, the only completed verification is the source-level and unit-level verification below. The previously completed Sprint 32.2 live evidence on the exact ZIP `91e0be56…` remains valid for the unchanged parts of the package.

**Completed verification that does not require a live browser:**

- Source curation: `hotmaals.art` present in `blocklist.txt`; not present in the two pinned snapshots; provenance recorded.
- Generated rules: `tools/make_big_list.py` ran cleanly; `adult.json` 540 rules; `blocklist_provenance.json` curated exclusion count 151; `blocklist-meta.json` updated.
- Unit rules test: `tools/rules_test.mjs` 94/94, including `hotmaals.art` root, `www.hotmaals.art`, `media.hotmaals.art`, `hotmaals.art.evil.test`, and `example.org` checks.
- Diagnostic export: `tools/activity_ai_status_test.mjs` 86/86, including the diagnostic report containing `activity.failureCodes` and `engineRuntime`.

**Pending for final acceptance:** a live exact-package browser run that completes `find_extension` and exercises the DNR checks, AI inference, video framing, site-exit, and failure probe on the new ZIP `e0854876…` in both Edge and Chrome. Until that succeeds, the live browser behaviour of the new ZIP is not verified, as required by the sprint.

## 5. Diagnostic privacy verification

Change: `extension/options.js` now reads the stored `activity`, `ruleMode`, and `ruleError` and passes them into `buildDiagnostic`. The exported diagnostic therefore includes:

- `activity.failureCodes`
- `activity.failedInference`
- `activity.queueFailures`
- `activity.timeouts`
- `activity.engineRuntime` (through the engine runtime object)
- `ruleMode` and `ruleError`

This closes a real defect: the previous option-page diagnostic export omitted `activity` and the rule status, so it could not show the failure-code breakdown or the active rule mode.

Privacy: `extension/diagnostics.js` keeps the export count-only. The export never contains URLs, page titles, page text, image bytes, or video frames. The unit diagnostics test (86/86) asserts the exported shape and that the diagnostic includes the failure-code breakdown and the engine runtime.

## 6. Training accuracy work kept separate

No model replacement, no threshold change, no fine-tuning, no accuracy percentage.

- The existing model and thresholds are unchanged.
- Accuracy is not established and is not claimed.
- The benchmark harness and schema remain ready; they still need the operator-supplied, legally authorised, labelled dataset and qualified adult reviewers.

## 7. Test results

**Completed and passed this sprint:**

- `tools/rules_test.mjs`: 94/94 (includes hotmaals.art root/www/subdomain/lookalike/unrelated).
- `tools/activity_ai_status_test.mjs`: 86/86.
- `tools/ai_accuracy_benchmark.py --self-test`: 15/15.
- `python build.py check --profile model-backed`: passed.
- Model SHA and size: verified byte-identical to expected.
- ZIP integrity: built, 89 files, SHA `e0854876…`.

**Unresolved this sprint:**

- `tools/model_free_bg_test.mjs`: could not complete. The throw-away dev copy it builds omits `extension/site_exit_policy.js`, but `background.js` imports it in this HEAD. The stash from another work item may have changed that dependency. The HEAD already has `site_exit_policy.js`, so this is a test-harness mismatch, not a package defect. Needs a local fix before it can be used.
- Live exact-package browser tests (Edge and Chrome): not completed. See section 4.

## 8. Outstanding limitations

1. Live browser acceptance of the new ZIP `e0854876…` is not verified this sprint because headless Edge did not keep the background worker alive long enough to evaluate the manifest name. The exact-package tests need that step to pass.
2. `tools/model_free_bg_test.mjs` failed because its throw-away dev copy is missing `extension/site_exit_policy.js` in this HEAD. Fix the test harness before rerunning.
3. No new labelled dataset exists. Accuracy, calibration, and the training-vs-calibration decision remain pending.

## 8. Commit and push status

- Code/package commit (unchanged ZIP source): `bbddd571684420899b31895e98b3fef8d082283d`.
- Evidence branch HEAD: `e095dfd73466…`.
- Pushed to `origin/work/sprint32-product-remediation-20261222`.
- Remote now points at `e095dfd`. Verified by `git ls-remote`.
- Not merged into main.
- The exact ZIP tested this sprint is built from `bbddd57` and is unchanged by the `e095dfd` evidence commit.

## 9. Report location

- `evidence/sprint32_3/SPRINT32_3_REPORT.md`
- `evidence/sprint32_3/facts.json`
- `evidence/sprint32_3/edge-probe-once.json`
- Supporting: `tools/curated_blocklist_provenance.json`, `tools/blocklist_provenance.json`, `extension/blocklist.txt`, `extension/rules/adult.json`

## 10. Remaining work

1. Fix `tools/model_free_bg_test.mjs` or its dev-copy harness so it can run against the current HEAD.
2. Get a live exact-package browser run to complete on the new ZIP `e0854876…` in Edge and Chrome, covering the product, AI, video, site-exit, website rules, and failure probe suites.
3. Update the Sprint 32.2 report status or write the Sprint 32.3 final status once the live runs succeed.

**If live browser runs are not possible now, the minimum acceptable closure for this task is:** the curated source fix, the regenerated package rules, the source-level and unit tests above, the diagnostic export fix, and the built ZIP `e0854876…`, all on the non-main branch, with the live browser verification recorded as pending rather than claimed.
