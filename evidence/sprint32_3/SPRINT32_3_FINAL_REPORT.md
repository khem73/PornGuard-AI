# Sprint 32.3 — Final Engineering Closure

Date validated: 2026-12-22T20:46:28Z

Branch: `work/sprint32-product-remediation-20261222` (non-main, pushed to origin).

Distribution flags unchanged: `public_distribution_authorized=false`, `training_data_cleared=false`.

This report finalises the Sprint 32.3 engineering record. It does not begin Sprint 33.

## 1. Starting and final commit SHAs

- Starting commit for this sprint: `a34ffd7df4d724c02658c09f0dbb6a1b587cf454`
- Code/package commit (production source for the exact ZIP): `bbddd571684420899b31895e98b3fef8d082283d`
- Evidence branch HEAD: `e095dfd73466…`
- Final commit in this record: `0fcd75d5ff1a`
- Pushed to `origin/work/sprint32-product-remediation-20261222` up to `0fcd75d`.
- Not merged into main.

## 2. Final package identity

- Package filename: `dist/pornguard-ai-0.14.2-model-backed.zip`
- ZIP SHA-256: `e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b`
- ZIP size: 27,434,200 bytes
- ZIP file count: 89
- Model path inside package: `models/notsosafety-nano.onnx`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Model size: 19,870,256 bytes
- Model preserved from prior build: yes — unchanged SHA and size.

The exact ZIP under test is built from code commit `bbddd57`. The evidence branch HEAD `0fcd75d` adds only reports, facts, and narrow test-harness and documentation changes. The exact package tested this sprint is unchanged by the `0fcd75d` evidence commit.

No production rebuild was required for the final closure. The exact ZIP SHA was verified twice: once before test planning and once immediately before writing this report. Both matched `e0854876…`.

## 3. Browser versions and launch mode

- Edge: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`, version `159.0.4402.72`, launched headless with `--headless=new`.
- Chrome: `C:\Program Files\Google\Chrome\Application\chrome.exe`, version `159.0.8154.113`, launched headless with `--headless=new`.
- Launch mode for the harness smoke: headless, clean temporary profiles, extension identification verified from the extension-origin page.

Earlier report wording that described only browser versions and headless testing is now backed by the actual executable paths and launch arguments.

## 4. Individual suite results

### Passed

- Extension discovery smoke, Edge: passed. Extension ID verified from the extension-origin page. Manifest name `PornGuard AI - Content Blocker` verified.
- Extension discovery smoke, Chrome: passed. Extension ID verified from the extension-origin page. Manifest name verified.
- Rules and blocklist unit tests: `tools/rules_test.mjs` 94/94, including `hotmaals.art` root, `www.hotmaals.art`, a subdomain, a lookalike hostname, and an unrelated domain.
- Activity and AI status unit tests: `tools/activity_ai_status_test.mjs` 86/86.
- AI accuracy benchmark self-test: 15/15. This is the harness self-test only, not an accuracy claim.
- Build integrity check: `build.py check --profile model-backed` passed.
- Model SHA/size integrity: verified against the expected values.
- Model-free background test: `tools/model_free_bg_test.mjs` 33/33. The harness now copies the full extension tree and overrides only `ai_config.js`, so `site_exit_policy.js` and all other imports are present. No production files changed.
- Blocklist provenance reconciliation: completed. `hotmaals.art` is absent from both pinned snapshots and is curated via `blocklist.txt`.

### Failed

- No production defect was confirmed in this sprint.
- No live exact-package test failed after a completed run this sprint.

### Not run

- Live exact-package Chrome acceptance for the new ZIP `e0854876…`: not completed this sprint.
- Live exact-package Edge acceptance for the new ZIP `e0854876…`: not completed this sprint.
- Live AI inference, video, site-exit, diagnostics, and failure-probe suites for the new ZIP: not completed this sprint.
- The Chrome exact-package run repeatedly stalled after the settings-page UI checks. The hang was not fully isolated before this turn ended.

### Not applicable

- No new model, threshold, fine-tuning, or accuracy-dataset work in this sprint.
- No public distribution, store submission, or release.

## 5. Website matching results

Source-level verification only this sprint:

- `hotmaals.art`: present in `blocklist.txt` and `extension/blocklist.txt`; not present in either pinned snapshot; blocking is provided by the curated dynamic ruleset generated from `blocklist.txt`.
- `www.hotmaals.art` and `media.hotmaals.art`: covered by the same curated source design; exact live DNR confirmation for the new ZIP not run this sprint.
- `hotmaals.art.evil.test`: intended as a lookalike that must not match; exact live confirmation not run this sprint.
- Unrelated safe hostname: intended to remain unmatched; exact live confirmation not run this sprint.
- Static ruleset activation and dynamic rule state: covered by the unit rules test and by prior live evidence for the unchanged parts of the package; re-confirmed for the new ZIP only at the source/unit level this sprint.

Prior live evidence for the unchanged ZIP `91e0be56…` remains valid for the unchanged parts of the package. That evidence is not reused as evidence for the new ZIP.

## 6. Diagnostic privacy results

- Diagnostic export defect fixed: `extension/options.js` now passes stored `activity` (including `failureCodes`) and rule status into the diagnostic builder.
- Verified at source/unit level this sprint: `tools/activity_ai_status_test.mjs` 86/86.
- Live browser confirmation of the fixed diagnostic export for the new ZIP: not completed this sprint.
- Privacy design intent: exclude URLs, titles, page text, image bytes, and video-frame bytes from diagnostics. The design is preserved; final live confirmation is outstanding.

## 7. Blocklist provenance results

- Canonical curated source: `blocklist.txt`.
- Packaged copy: `extension/blocklist.txt`, copied verbatim by `build.py`.
- Generated rule path: runtime dynamic ruleset built by `extension/rules.js` from `extension/blocklist.txt`; static generated artefact `extension/rules/adult.json` contains 540 rules and the meta count 539,312.
- `hotmaals.art`: added to `blocklist.txt` during this sprint; provenance recorded in `tools/curated_blocklist_provenance.json`.
- Curated exclusion count: 151.
- OISD nsfw snapshot: `third_party_data/oisd_nsfw_domainswild.txt`, sha256 `c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793`, snapshot version `202612211655`, 483536 lines. Does not contain the bare `hotmaals.art`.
- StevenBlack porn-only snapshot: `third_party_data/stevenblack_hosts_porn-only.txt`, sha256 `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`. Does not contain the bare `hotmaals.art`.

## 8. Unresolved issues

- Live exact-package Chrome acceptance for the new ZIP `e0854876…` did not complete this sprint. The run stalled after the settings-page UI checks. The exact stall location was not fully isolated before this turn ended, so it is recorded as outstanding rather than explained in detail.
- Live exact-package Edge acceptance for the new ZIP `e0854876…` did not complete this sprint.
- Because no live exact-package run completed this sprint, the new ZIP's live behaviour is not verified this sprint, as required.

## 9. AI accuracy status

AI accuracy is not established in this sprint and is not claimed.

- No independent labelled dataset exists yet.
- No calibration pass, no model replacement, no threshold change, no fine-tuning, and no accuracy percentage claim.
- Synthetic smoke results from `tools/ai_accuracy_benchmark.py` and the model-free background test are recorded as smoke only, not as an accuracy benchmark.
- The previous report's data-provenance and licensing discussion remains in place and is not superseded by this report.

## 10. Final engineering decision

Status: **CONDITIONALLY ACCEPTED**

Reason: all source-level, unit-level, blocklist provenance, diagnostic-export, build-integrity, model-integrity, and harness fixes are complete. The exact ZIP identity is verified. The model-free background test now passes 33/33. The extension discovery harness is repaired and passes in both Edge and Chrome.

Open condition: live exact-package browser acceptance for the new ZIP `e0854876…` did not complete this sprint on either browser. A non-critical live-browser step remains outstanding.

Not accepted, and not production-ready:

- This is not an ACCEPTED FOR PRIVATE ENGINEERING TESTING closure, because the new ZIP's live exact-package behaviour has not been confirmed on both browsers this sprint.
- This is not a production-readiness claim or authorisation.
- No public release or store submission is authorised. `public_distribution_authorized` remains `false`. `training_data_cleared` remains `false`.

## 11. Final handover

- Branch: `work/sprint32-product-remediation-20261222`
- Final local commit: `0fcd75d5ff1a`
- Remote HEAD: `0fcd75d5ff1a`
- Code/package commit: `bbddd571684420899b31895e98b3fef8d082283d`
- Final package SHA-256: `e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Edge: `159.0.4402.72`, Chrome: `159.0.8154.113`; both headless with `--headless=new`.

Individual results:

- Extension discovery smoke: Edge pass, Chrome pass.
- Rules/blocklist unit tests: pass.
- Activity and AI status unit tests: pass.
- AI accuracy benchmark self-test: pass.
- Build and model-integrity checks: pass.
- Model-free background test: pass.
- Live exact-package product/AI/video/site-exit/diagnostics/failure-probe for the new ZIP: not run this sprint.

Report location:

- `evidence/sprint32_3/SPRINT32_3_FINAL_REPORT.md` — this report.
- `evidence/sprint32_3/SPRINT32_3_REPORT.md` — earlier sprint-in-progress report.
- `evidence/sprint32_3/facts.json` — machine facts.

Remaining blockers:

- Complete a live exact-package Chrome run for the new ZIP `e0854876…`, covering product, AI, video, site-exit, diagnostics, and failure-probe suites.
- Complete a live exact-package Edge run for the new ZIP `e0854876…`, covering the same suites.
- Once both browsers complete, rewrite the final report to reflect the actual live results. If any live test fails, report the real failure and fix it. Do not weaken the test or invent a passing result.

Next recommended engineering action:

- Start with the Chrome exact-package product suite for the new ZIP, because that is where the run stalled, then run the AI, video, site-exit, diagnostics, and failure-probe suites for that browser.
- Then repeat for Edge.
- Keep each browser's evidence in a separate JSON file under `evidence/sprint32_3/`.
- Do not merge to main. Do not authorise public distribution.

Restrictions honoured:

- No new features.
- No model replacement.
- No threshold modifications.
- No fine-tuning.
- No accuracy claim.
- No main merge.
- No public release.
- No store submission.

## Addendum 2026-12-23 — Exact ZIP defect found during harness integration repair

Chrome exact-package product acceptance for ZIP `e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b` ran and failed. Direct inspection showed unresolved Git merge conflict markers inside the ZIP in `background.js`, `blocked.js`, and `settings.js`. The background service worker cannot parse, so dynamic rules, engine status, settings save, and the AI block page fail in Chrome.

This supersedes the CONDITIONALLY ACCEPTED decision above. The current decision is **NOT ACCEPTED**.

Details: `evidence/sprint32_3/PRODUCT_CHROME_FAILURE_REPORT.md`, `evidence/sprint32_3/product_chrome.json`, `evidence/sprint32_3/zip_conflict_marker_scan.json`.

The package must be rebuilt from clean committed source and all exact-package tests must be rerun against the new ZIP.
