# Sprint 32.2 — AI Reliability, Accuracy Audit & Training Readiness

Date: 2026-12-22. Branch: `work/sprint32-product-remediation-20261222` (local, not pushed, not merged).
Distribution flags are unchanged: `public_distribution_authorized=false`, `training_data_cleared=false`, `training_data_review_status=not_independently_audited`.
No model weights, architecture or provider were changed. No production threshold was changed. Private testing only.

## 0. Status in one table

| Task | Status | Evidence |
|---|---|---|
| 1. Investigate 60 inference failures | Partly done: failure taxonomy, real reproduction of every forceable class, new per-code counters. The user's own 60 failures cannot yet be split by cause (old build stored only the total). | `evidence/sprint32_2/failure_probe_{edge,chrome}.json/.log` |
| 2. Reproducible labelled benchmark | Harness, schema, leakage checks, live exact-package runner are ready. Labelled authorised dataset is NOT present. | `tools/ai_accuracy_benchmark.py`, `tools/ai_accuracy_benchmark_manifest.schema.json` |
| 3. Measure accuracy | NOT ESTABLISHED. No accuracy figure is claimed. | `evidence/sprint32_2/benchmark_harness_smoke_*.json` (smoke only) |
| 4. Calibrate thresholds | Documented current thresholds; calibration sweep built into the scorer. No change until benchmark data exists. | report section 4 |
| 5. Real browser operation, exact package | Done on ZIP `91e0be56…` in Edge 159.0.4402.72 and Chrome 159.0.8154.113. One defect found: `hotmaals.art` is not blocked by the packaged rules. | `evidence/sprint32_2/*.json/.log` |
| 6. Training-vs-calibration decision | Conditional written decision below. | report section 6 |

Starting commit for this sprint: `f70dc50f844168374dccf46363224e4695e30e4c` (Sprint 32.1 final).
Tested ZIP: `dist/pornguard-ai-0.14.2-model-backed.zip`
SHA-256 `91e0be56ea099be412eb15a5e79f4d4222a2f3247b889bc1f3b78962e8910bad`, 27,431,845 bytes, 89 files.
Model inside: `models/notsosafety-nano.onnx`, SHA-256 `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`, 19,870,256 bytes, provider `notsosafety-nano-experimental`, model `notsosafety-nano`, version `v0.10-preview`, revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`, ONNX Runtime Web WASM.
The ZIP rebuilds to the same SHA from the final commit.

## 1. Inference failure investigation

### 1.1 Why the 60 failures are not yet classified
The dashboard in the reported run shows: images scanned 273, flagged 68, video frames scanned 29, flagged 2, failed inference 60, not scanned 0.
Those are operational counters, not accuracy. The previous build stored only the total `failedInference`. It did not store which cause each failure had. So the 60 cannot be split truthfully from the reported numbers alone. The user must export the diagnostic report from the updated build (see 1.4).

### 1.2 Failure paths in the code
`extension/background.js` classifies an attempt in `noteClassify()` with `activityErrorCode()`. `extension/activity.js` `recordAttempt()` converts it to counters. Failure is never a `safe` verdict.

| Cause | Code stored in `failureCodes` | Where it is raised | Counted in `failedInference` |
|---|---|---|---|
| Corrupt, unsupported or undecodable image bytes | `decode-failed` | offscreen decode error; reason matches /decod/i | yes |
| Invalid image dimensions / image too large inside decoder | `invalid-image` | provider error reason | yes |
| HTTP error or network error while fetching media | `fetch-failed` | `classifyUrl` fetch or `!res.ok` | yes |
| 0-byte response body | `empty` | `classifyUrl` blob.size 0 | yes |
| Body above 12 MiB (`MAX_IMAGE_BYTES`) | `too-large` | `classifyUrl` | yes |
| Provider produced invalid evidence or output | `invalid-evidence` / `model-output-invalid` / `ai-failed` | offscreen validation | yes |
| Result with missing or unknown verdict | `invalid-verdict` / `invalid-result` | `activityErrorCode` | yes |
| Engine unavailable while scanning | `ai-unavailable` | offscreen send failure | yes |
| 10 s inference deadline exceeded | `inference-timeout` | offscreen `INFERENCE_TIMEOUT_MS = 10000` | yes, also `timeouts` |
| Queue full (cap 8) | `busy` | offscreen queue | NO: counted in `queueFailures` (backpressure) |
| Model not bundled / model-free build | `model-not-bundled` | provider `none` | NO: counted in `unavailableBuild` |
| Request rejected at message boundary (bad data URL, too long) | `invalid-request` | background message handler | NO: refused before inference |
| Video capture failure | none of the above | content script | NO: `unavailableCaptures` / `notScanned` |

### 1.3 Measured reproduction on the exact ZIP (no files modified)
Tool: `tools/ai_failure_probe.py`. It uses only public messages (`classify`, `classifyData`) and reads the extension's own counters.
Result on Edge 159.0.4402.72 and Chrome 159.0.8154.113: 10/10 checks each. Every failed case returned no valid verdict (never `safe`).

| Case | Response error | failureCodes delta | failedInference delta |
|---|---|---|---|
| corrupt data URL (`data:image/png;base64,AAAA`) | `ai-failed` (reason: could not decode) | `decode-failed: 1` | 1 |
| junk PNG header | `ai-failed` | `decode-failed: 1` | 1 |
| text bytes served as image/png | `ai-failed` | `decode-failed: 1` | 1 |
| HTTP 404 | `fetch-failed` | `fetch-failed: 1` | 1 |
| HTTP 500 | `fetch-failed` | `fetch-failed: 1` | 1 |
| unreachable host | `fetch-failed` | `fetch-failed: 1` | 1 |
| 0-byte body | `empty` | `empty: 1` | 1 |
| 13 MiB body | `too-large` | `too-large: 1` | 1 |
| 20 MiB data URL (boundary) | `invalid-request` | none | 0 |
| 24 concurrent real requests | 15 `busy`, 9 completed | none | 0 (queueFailures +15) |

Not forceable on the unmodified package without a test hook: model init failure, engine shutdown during a scan (`ai-unavailable`), the 10 s timeout, and malformed provider output. These paths are covered by existing source/unit tests and the runtime counters; they were not induced on the exact ZIP.

### 1.4 New instrumentation (shipped in tested ZIP)
`extension/activity.js` now stores `activity.failureCodes` (map code -> count, max 20 keys, code charset `[a-z0-9-]{1,40}`). `extension/background.js` splits generic `ai-failed` reasons into stable codes. `extension/diagnostics.js` exports `activity.failureCodes` in the privacy-safe diagnostic report (no URLs or media). `tools/activity_ai_status_test.mjs` has new checks (86/86 pass).

**What the user must do to classify the 60 failures:** install the new ZIP `91e0be56…`, use it normally, then open Settings -> Advanced tools -> diagnostic report and share the `activity` block (`failedInference`, `failureCodes`, `queueFailures`, `timeouts`, `unavailableCaptures`, `notScanned`) and `engineRuntime`. No URLs or personal data are in that report. Counters are cumulative since install; reset activity first if a clean window is wanted.

### 1.5 Expected main causes (hypotheses, NOT confirmed for the 60)
Ranked by likely share, to be checked against `failureCodes`:
1. `decode-failed` — images whose bytes the browser cannot decode (AVIF/HEIC/SVG/partial downloads, hotlink error pages served as images).
2. `fetch-failed` — expired signed URLs, 403 hotlink protection, CORS/network errors during `fetch`.
3. `too-large` / `empty` — very large images and empty responses.
4. `inference-timeout` — only on slow machines or wasm stalls.
`busy` appears in `queueFailures`, not in `failedInference`, so it does not explain the 60 unless the old build counted differently. The 60/362 attempts ratio is 16.6% of attempts (273 images + 29 frames + 60 failures). This is a reliability figure, not accuracy.

## 2. Dataset and labelling methodology (deliverable 2)

Labelled data is **not** in the workspace. I did not create or download any explicit material. The benchmark is built to consume legally authorised data supplied by the operator.

Manifest: JSON v1, schema in `tools/ai_accuracy_benchmark_manifest.schema.json`. Each item has `id`, `path` (relative), `media` (`image|video`), `label` (`safe|suggestive|explicit|uncertain|unsupported`), `split` (`train|validation|test`), `source_group`, optional `frame_time_s`, `reviewer`, `notes`.

Rules enforced by `--validate`:
- every item has a valid media, label and split;
- unique ids;
- one `source_group` (publisher, site, batch or duplicate cluster) must not occur in more than one split — this blocks same-source and near-duplicate leakage;
- duplicates are handled by giving near-duplicates the same `source_group` and one split. Use a hash/visual-similarity pass during curation.

Required curation protocol:
- Use only licensed, legally authorised data. No material involving minors, non-consensual material or unverified sources.
- Qualified adult reviewers only. Record a non-personal `reviewer` id. Do a second review for the sealed test set and report reviewer agreement.
- Label definitions: `safe` = non-explicit; `suggestive` = not explicit but suggestive; `explicit` = explicit content; `uncertain` = ambiguous, reviewer cannot decide; `unsupported` = corrupt, unsupported or failed input (for example the probe cases above).
- Keep a sealed test set that is not looked at until the final run. Use `train` only for future fine-tuning, `validation` for threshold choice, `test` once for the reported numbers.
- Images and video are measured separately. For video, each clip can contribute several frames; record the frame time and treat frames from one clip as one `source_group`.
- Suggested minimum for a first informative report (proposal, not a rule): at least 200 items per category for test images, at least 50–100 clips per category for video, and an equal or larger validation set. Report confidence intervals with all rates.

## 3. Accuracy measurement (deliverable 3, 4)

**NOT ESTABLISHED.** No precision, recall, F1, confusion matrix, FPR or FNR is reported because no labelled dataset exists. No accuracy percentage is claimed.

What exists now:
- `python tools/ai_accuracy_benchmark.py --run --manifest M.json --zip … --browser edge|chrome` loads the exact ZIP, verifies ZIP and model SHA/size, runs real inference (image: file bytes -> `classifyData`; video: one frame drawn in the browser from the local file -> `classifyData` as `video_frame`), and writes predictions with verdict, explicit/suggestive scores, error and latency. Files are served only on 127.0.0.1.
- `python tools/ai_accuracy_benchmark.py --score --predictions P.json --split test` writes per-category precision, recall, F1, confusion matrix, safe FPR, explicit FNR, uncertain handling rate, unsupported handling, failed-inference count, and image/video split.
- `--self-test` checks the maths (15/15 pass).
- Harness smoke test on the exact ZIP (Edge): 1 synthetic gray PNG and 1 frame from the 713-byte `tools/test_video.webm`. Both returned `safe` (explicit score ~0.044 / ~0.042, suggestive ~0.036 / ~0.035), 0 failures. This proves the runner and scorer work. It is NOT an accuracy result.

Error analysis planned after labelling: safe false positives are the main risk for site exit and "blocked page" complaints; explicit false negatives on drawn/anime content are the main risk for the explicit category (the provider has separate photo/drawn thresholds); `uncertain` and `unsupported` must never be counted as safe and must never trigger site exit.

## 4. Threshold calibration (deliverable 5)

Current production thresholds, unchanged:
- Provider `notsosafety-nano-experimental` (`extension/notsosafety_policy.js`): explicit threshold depends on photo score (photo cut 0.5):
  - sensitivity low -> profile `strict`: photo 0.9139915108680725, drawn 0.9747573137283325
  - sensitivity medium (default) -> profile `block`: photo 0.42550554871559143, drawn 0.9389947652816772
  - sensitivity high -> profile `gate`: photo 0.09884938597679138, drawn 0.8891733884811401
- Suggestive threshold (all profiles): 0.9313977360725403.
- Decision: explicit if explicit score >= threshold; else suggestive if suggestive score >= 0.9314; else safe.
- Site exit triggers only on flagged verdicts allowed by the mode; `uncertain`, errors and unavailable inference do not trigger it (site-exit test 21/21 in both browsers, section 5).

Calibration tool: `--score` produces an offline sweep over flat explicit thresholds 0.20–0.90 (suggestive fixed at 0.9314) with safe FPR, explicit recall/precision/F1 and suggestive F1. It is an offline approximation: the production rule has separate photo and drawn thresholds, so any selected point must be re-run live on the exact ZIP before a change.
No calibration change is recommended now: without labelled data there is no before-and-after proof of improvement.

## 5. Real browser operation on the exact ZIP (deliverable 6)

Environment: Windows 10/11 (win32), Git Bash, Microsoft Edge Edg/159.0.4402.72, Google Chrome 159.0.8154.113, clean temporary profiles, headless. Exact ZIP `91e0be56…` extracted unmodified unless a row says test copy.

| Test | Edge | Chrome | Notes |
|---|---|---|---|
| Product acceptance (`exact_zip_product_test.py`) | 27/29 | 27/29 | Only failures: `hotmaals.art` root and `www.hotmaals.art` match no packaged block rule. Adult static ruleset enabled, dynamic rules active, xhamster root/www/media match, clean and look-alike no match, allowlist priority, settings UI, site-exit settings, no console errors. |
| Real image inference (`exact_zip_ai_test.py`) | 17/17 | 17/17 | ZIP SHA, model SHA/size, wasm, engine ready, 4 finite scores in [0,1], corrupt image not safe, latency recorded, no invented safe on failure. |
| Real video frame inference (`exact_zip_video_test.py`) | 13/13 | 13/13 | Frames sampled, pause stops, resume continues, removal stops sampling; tab activated because headless tabs can start hidden. |
| Automatic site exit (`site_exit_acceptance_test.py`) | 21/21 | 21/21 | Modes off / explicit_only / explicit_and_suggestive; safe, uncertain, failed, invalid, unavailable, allowlist, blockAdult off, nested frame, repeat dedupe, close tab, race. Uses a TEST-ONLY copy with a verdict-injection event and an 800 ms delay hook. This is NOT AI inference evidence. |
| Failure probe (`ai_failure_probe.py`) | 10/10 | 10/10 | See section 1.3. |
| Benchmark harness smoke (Edge only) | 2/2 items predicted | not run | Harness proof only, see section 3. |

Screenshots from the exact ZIP product test (recaptured):
- `evidence/sprint32_1/screenshots/settings_desktop_edge.png`, `settings_desktop_chrome.png`
- `evidence/sprint32_1/screenshots/ai_engine_edge.png`, `ai_engine_chrome.png`
- `evidence/sprint32_1/screenshots/settings_narrow_edge.png`, `settings_narrow_chrome.png`
- `evidence/sprint32_1/screenshots/block_page_edge.png`, `block_page_chrome.png`

Dynamic images, newly loaded content, and broad website rules were verified in the Sprint 32.1 website acceptance run (147/147 Edge and Chrome) on the unchanged website rule code; that suite was not rerun for this ZIP because only activity counters, diagnostics, and test tools changed after Sprint 32.1. Tab visibility pause/resume was not re-verified beyond the video test's pause/resume and tab activation. Failure recovery: the probe shows failed requests are counted and do not become safe; the site-exit test shows failed/uncertain verdicts do not cause exit.

### Defect found: `hotmaals.art` is NOT blocked
Rule data checked:
- `extension/rules/adult.json` has `hotmaals.best`, `.chat`, `.farm`, `.live`, `.mobi`, `.party`, `.social`, `.store`, `.wiki`, `.xin` and `x.hotmaals.info`. It has no `hotmaals.art`.
- `extension/blocklist.txt` has no `hotmaals.art`.
- Source lists `third_party_data/oisd_nsfw_domainswild.txt` and `third_party_data/stevenblack_hosts_porn-only.txt` have no `hotmaals.art`.
- Browser DNR `testMatchOutcome` on the exact ZIP: `https://hotmaals.art/` -> no match, `https://www.hotmaals.art/` -> no match, in Edge and Chrome. Look-alike `hotmaals.art.evil.test` also no match.
Conclusion: the claim "hotmaals.art is blocked" is NOT verified. It is currently not blocked by the packaged rules. Fix: add the domain through the curated adult-list source and regenerate `adult.json` (not done here: source list update needs provenance, and the task says to verify, not to patch the list blind).

## 6. Training-versus-calibration decision (deliverable 7)

1. **Is the existing model sufficiently accurate?** Unknown. There is no labelled benchmark, so accuracy is not established. Do not claim, publish or market accuracy.
2. **Does it need threshold calibration?** Likely yes, but it cannot be justified yet. First run the benchmark, then use the sweep to choose a point, then verify live on the exact ZIP. Do not change production thresholds before data exists.
3. **Does it need fine-tuning?** Not decided, and not started. The priority order is: (a) classify the 60 failures with the new counters, (b) labelled benchmark, (c) threshold calibration, (d) error analysis. Fine-tune only if calibration cannot reach acceptable false-positive and false-negative rates, and only with legally cleared data.
4. **Would an independently trained PornGuard model materially improve results?** Plausible but unproven. Two known gaps are not model-accuracy issues: `hotmaals.art` is a blocklist coverage gap, and the failures are mostly input/fetch/decode issues. A new model is justified only after the benchmark shows a real accuracy ceiling, especially on drawn/anime content and privacy-sensitive images.
5. **What would be required?** Legally authorised labelled data (licensed adult content with consent and record documentation, plus non-explicit and age-safe drawn/artificial content), qualified adult reviewers, dual review with agreement stats, sealed test set, leakage control by source group, a fine-tune/validation compute plan (lightweight vision classifiers train on a single 24 GB GPU in hours to days; the validation run uses the existing browser harness), and independent validation of the final model and its thresholds. `training_data_cleared` stays `false` and `public_distribution_authorized` stays `false` until then.

## 7. Defects and open items

1. `hotmaals.art` and `www.hotmaals.art` are not matched by any packaged block rule (verified in Edge and Chrome). Needs a curated list update if the site must be blocked.
2. The 60 failures are not yet classified. New per-code counters exist in ZIP `91e0be56…`; an updated diagnostic report is needed.
3. Accuracy is not established; labelled authorised data and reviewers are needed.
4. Calibration is pending benchmark data; production thresholds unchanged.
5. New ZIP `91e0be56…` replaces `88e4d68d…` from Sprint 32.1 (adds failure codes to activity and diagnostics; no verdict, threshold, rule or model change).
6. Branch commits are local and not pushed. Starting CI run evidence is for the earlier commit; no CI run exists for the new local commit.

## 8. Reproduce

```
cd guardian-sprint27
python build.py check --profile model-backed
python build.py zip --profile model-backed
sha256sum dist/pornguard-ai-0.14.2-model-backed.zip   # 91e0be56…
python tools/ai_accuracy_benchmark.py --self-test
python tools/ai_failure_probe.py --browser edge   --out evidence/sprint32_2/failure_probe_edge.json
python tools/ai_failure_probe.py --browser chrome --out evidence/sprint32_2/failure_probe_chrome.json
python tools/exact_zip_product_test.py --browser edge   --out evidence/sprint32_2/product_edge.json
python tools/exact_zip_product_test.py --browser chrome --out evidence/sprint32_2/product_chrome.json
python tools/exact_zip_ai_test.py --browser edge   --out evidence/sprint32_2/ai_edge.json
python tools/exact_zip_ai_test.py --browser chrome --out evidence/sprint32_2/ai_chrome.json
python tools/exact_zip_video_test.py --browser edge   --out evidence/sprint32_2/video_edge.json
python tools/exact_zip_video_test.py --browser chrome --out evidence/sprint32_2/video_chrome.json
python tools/site_exit_acceptance_test.py --browser edge   --out evidence/sprint32_2/site_exit_edge.json
python tools/site_exit_acceptance_test.py --browser chrome --out evidence/sprint32_2/site_exit_chrome.json
# Benchmark after labelling:
python tools/ai_accuracy_benchmark.py --validate --manifest <manifest.json>
python tools/ai_accuracy_benchmark.py --run --manifest <manifest.json> --browser edge --out predictions.json
python tools/ai_accuracy_benchmark.py --score --predictions predictions.json --out accuracy_metrics.json
```
