# v0.15 Model-Independent Development and Model-Free Mode

Date: 17 December 2026
Base checkpoint: `c1549d7` (approved research checkpoint, v0.14.1 frozen)
Branch: `v015-model-independent`
Status: **development branch only. No new release ZIP. No model download, no
threshold change and no production model replacement.**

## 1. What problem is being investigated

PornGuard AI must keep useful protection without an unresolved AI model weight.
The project needs reliable domain and keyword blocking, honest status reporting
when AI image detection is absent, and a clean boundary between model
preprocessing, model output interpretation and policy. This work adds those
parts and a separate model-free development copy. It does not select a
production model.

## 2. What changed and why

| Area | Change | Why |
| --- | --- | --- |
| Domain filtering | New pure module `extension/domains.js`: `normalizeDomain`, `domainMatches`, `hostInList`, `mergeDomainLists`, `classifyHost`, `validateRemoteUpdate`. `rules.js` now uses one normalizer for all lists: lower case, strip scheme, path, port, wildcard, leading dots and a safe `www.` strip; invalid labels and bare public suffixes are rejected. `PUBLIC_SUFFIXES` is a documented curated subset of the Public Suffix List. `settings.cleanDomain` and `hostAllowed` use the same rules. | One domain rule set avoids mismatches such as `www.site.com` not matching `site.com`, removes duplicate entries before rule building, and stops an allow entry such as `www.co.uk` from allowing every `co.uk` site. |
| Domain rules at scale | `rules.js` keeps the named block page for the first 200 adult domains and switches the rest to `requestDomains` groups capped at 1000. | The old code built one small regex group per 5 domains for every domain. A merged list of 20,000 remote domains would exceed the browser limit of 5,000 dynamic rules and could fail as a whole. 20,000 domains now use fewer than 200 rules. |
| Domain updates | `refreshBlocklist` uses `validateRemoteUpdate`: accepts a list or `{domains: [...]}`, requires at least 50 valid domains, rejects a file where most lines are invalid, rejects a sudden shrink below half of the old list, keeps the old list on failure, and stores `remoteStatus`. Optional `settings.remoteBlocklistUrl` must be HTTPS. | A broken download must not wipe site blocking. The status shows why an update was rejected and how many domains were kept. |
| Keyword and text filtering | New pure module `extension/keywords.js`: NFKC, case folding, accent removal, zero-width removal, digit-for-letter folding (`p0rn`), separator handling, whole-token and phrase matching, URL percent-decoding. `keywordRegex` uses `asciiKeywords` so upper case and duplicates are folded. | Matching is more reliable across common text variations, while whole-token boundaries keep `essex`, `Sussex`, `pornfree`, `pornography`, `sextant`, `nudel` and `classroom` clear. Empty or invalid input returns `unknown`, not safe. |
| AI architecture | `policy.js` now owns `validateFreshResult`. New `ai_config.js` selects the provider. New `model_nudenet.js` holds NudeNet preprocessing, ONNX Runtime and inference. `offscreen.js` is now a provider-neutral runtime: queue, status, dispose, idle close and a dynamic provider import. NudeNet output interpretation remains in `engine.js`; verdict policy remains in `policy.js`. | A different properly licensed model can be added behind the provider interface without rewriting content, rules, settings or policy. `engine.js` thresholds and NudeNet math are unchanged. |
| Protection states | `protectionState` adds state `model_free` with `aiAvailable: false` and text that says AI image detection is unavailable while site and keyword filtering still work. Generic missing-model text is unchanged. Popup subtitle, popup status and the options card text show the limit. | Model-free operation must never look equal to full AI protection. |
| Content script reliability | Model-free answers stop picture scanning and show the model-free chip. No picture is marked checked or safe. Same-URL requests are shared in flight and cached (500 URLs per page); only valid `explicit`, `suggestive` or `safe` verdicts are cached or treated as clean. Stats writes are serialized. Disable clears marks, cache and scan state, stops the interval, stops all video timers and hides the chip; enable starts a new scan. A model-free or `aiMode` change is handled separately from the site allowlist. Stale in-flight results are ignored after a disable, allowlist change or mode change. Video sampling stops on ended video, sample limit, disable, allowlist, AI-unavailable response or verdict, and unavailable video frames show the model-free warning. | Less repeated work, correct counts, no stale mark or dead timer after a settings or AI-mode change, and malformed answers never look clean. |
| Model-free dev build | `python build.py dev [--out DIR]` creates an unpacked copy with provider `none`: no `models/`, no `vendor/ort/`, no `engine.js`, no `model_nudenet.js`. The copy manifest is named "PornGuard AI - Model-Free Dev", says AI image detection is off, removes the `offscreen` permission and removes `wasm-unsafe-eval`. `dev/` is ignored by Git. | Development can run with no unresolved weights in the folder. The frozen extension and v0.14.1 ZIP are not touched. |

## 3. Model-free mode: how to run and what it can do

```
python build.py dev
```

This writes `dev/model-free/extension`. Load that folder as an unpacked
extension in a Chromium browser for local development. It is not a store
package and no ZIP is made. `README_DEV.md` in the output states the limits.

**Works without AI:**

- Adult domain lists (`blocklist.txt`, `rules/adult.json`), categories,
  allow list, custom block list, safe search and URL keyword rules.
- Optional remote domain updates with validation and rollback of a bad file.

**Unavailable in this mode:**

- AI image detection and video frame checks. The popup and options page show
  a red status: "AI image detection is unavailable in this build. Site and
  keyword filtering still work, but pictures and videos are not checked."
- Pictures are not marked as checked or safe. After the worker records
  `aiMode: "none"`, the content script sends no picture requests. If a content
  page loads before that mark exists, the first unavailable answer stops
  further picture scanning and shows the same message.

**Clear limits:**

- Unlisted sites with no adult URL keyword are not blocked.
- Images on ordinary sites are not blurred or hidden.
- This mode is not equal to full AI protection.

## 4. Tests executed and actual results

Environment: Windows, Python 3.12.10, Bun 1.4.2, Edge available on the machine.
All fixtures are harmless synthetic data or domain/text strings.

| Command | Result | What it covers |
| --- | --- | --- |
| `bun tools/rules_test.mjs` | **83 passed, 0 failed** | Priorities, safe search, allow list (including public-suffix entries), plain fallback, custom redirect, regex limits, 20,000-domain rule count and coverage, keyword normalization, categories. |
| `bun tools/policy_test.mjs` | **127 passed, 0 failed** | Existing threshold, score, malformed label and remembered-record contracts unchanged. |
| `bun tools/status_test.mjs` | **70 passed, 0 failed** | Existing states plus `model_free`, partial, failed-rules and disabled states. |
| `bun tools/content_test.mjs` | **133 passed, 0 failed** | Existing failure/retry tests plus model-free chip and no-scan behaviour, known `aiMode`, same-URL single request, accurate counts, disable/enable lifecycle, video ended/max/unavailable timer cleanup, explicit SAFE verdict table, allowlist and AI-mode transitions, stale in-flight results. |
| `bun tools/domains_keywords_test.mjs` | **120 passed, 0 failed** | Domain normalization (including public suffixes and label validation), matching, merge, state classification, remote update rejection cases, keyword normalization, multilingual and false-positive fixtures, URL signal, browser regex words. |
| `bun tools/model_free_bg_test.mjs` | **35 passed, 0 failed** | Model-free worker: status, warm-up, classify, no offscreen call, rules still load, keyword and adult rules match, remote update accept/keep-old, mode mark. |
| `bun tools/memory_test.mjs --phase=1..5` | **8, 8, 8, 13 and 4 checks passed (41 total)** | Media memory save, restart, rule fallback, corrupted record rejection and malformed store recovery. |
| `python tools/model_free_build_test.py` | **47 passed, 0 failed** | Generator output, no `.onnx` or `.zip`, manifest/config checks, frozen hashes and tag checks. |
| `python tools/browser_status_test.py --out <temp>` | **18 passed, 0 failed** | Real Edge status for with-model and missing-model cases. |
| `python tools/browser_lifecycle_test.py --out <temp>` | **22 passed, 0 failed** | Fresh install, offscreen close/reopen, browser restart, reload, disable/enable, missing model and restore. |
| `python tools/browser_fallback_test.py --out <temp>` | **9 passed, 0 failed** | Redirect refusal falls back to plain block and restores. |
| `python tools/browser_smoke.py` | **17 checks passed** | Synthetic picture self-test, message path, queue, rules, missing model never safe. Report file was restored to its committed copy after the run. |
| `python tools/browser_model_free_test.py --out <temp>` | **18 passed, 0 failed** | Real Edge load of the generated model-free copy: status, popup, options, rules, adult and keyword matches, control clear, no offscreen page, disable/enable, and DNR public-suffix allowlist behavior for `www.co.uk`, `www.com.au` and `www.co.jp`. |
| `python tools/browser_content_test.py --out <temp>` | **16 passed, 0 failed** | Real Edge content-script checks on local synthetic fixtures: unavailable video frame stops after one sample and shows the warning, model-free disable/enable, allowlist normalization and public-suffix safety, `aiMode` none/model transitions, invalid verdict rejection, and ignored in-flight result after disable. |
| `python tools/browser_perf_test.py --runs 1 --out <temp>` | **all_runs_ok true** | Sanity only: one run, current extension cold 191.6 ms, warm median 133.95 ms. Not a benchmark; no speed claim. |
| `python build.py check` | **OK**, version 0.14.1 | Production package structure and manifest unchanged. |
| `python tools/model_research/owen_tests.py`, `bun tools/model_research/owen_scoring_test.mjs`, `python tools/model_research/tests.py` | **PASS after commit** (owen 289 PASS, scoring 54 PASS, research PASS) | Existing frozen release, policy and research isolation checks. |

No accuracy, precision, recall, TP, FN or FNR measurement was made. They stay
**NOT MEASURED**.

## 5. Status of the work

- **VERIFIED:** domain normalization and matching rules; keyword normalization
  and harmless fixtures; rule count and coverage for 20,000 domains; remote
  update rejection and rollback logic; model-free status text; content script
  never marks a picture safe on unavailable AI; same-URL request sharing;
  disable/enable cleanup; generated model-free copy has no model or runtime;
  Edge startup, status, lifecycle, fallback, smoke and model-free checks;
  frozen v0.14.1 model and ZIP hashes unchanged.
- **PARTIALLY VERIFIED:** remote update handling in the worker was tested
  with a fake HTTPS JSON answer, not with a real hosted file; multilingual
  and non-Latin keyword matching is verified in the pure text module only;
  video timer cleanup and unavailable-frame handling are verified with a
  synthetic local video in Edge, not on real sites or real video feeds; the
  public-suffix set is a curated subset, not the full Public Suffix List.
- **NOT TESTED:** live adult or social sites; real image/video feeds; Chrome
  or Firefox; long browsing sessions; memory use after these changes; a real
  remote update server; DNR regex with non-ASCII keywords.
- **NOT MEASURED:** detection accuracy, precision, recall, true positives,
  false negatives, false-negative rate, speedup, or memory change.
- **PROPOSED:** adding a visible settings field for the remote update URL;
  adding a browser page-text keyword signal only after a privacy/disclosure
  review; adding a signed update manifest; connecting a future cleared model
  through the provider interface.

## 6. Remaining bugs and limitations

1. Model-free mode cannot find adult content on an unlisted site without an
   adult domain or URL keyword. It never claims otherwise.
2. Only the short ASCII URL keyword list is used by browser DNR rules.
   Accented, Cyrillic, Japanese, Chinese and Korean terms exist in
   `keywords.js` for text matching and tests, not in the browser rule.
3. `settings.remoteBlocklistUrl` has no settings-page field yet. It is a
   stored setting only, must be HTTPS, and has no hosted list in this project.
4. Content-script URL caching is per page and holds 500 entries. It is not a
   cross-page persistent cache.
5. A keyword can still block a harmless page if its URL contains an adult word
   as a whole token. The allow list overrides it.
6. The options page still shows the old feature cards for unavailable or
   planned services. Only the adult detection card and top status reflect the
   model-free limit.
7. Third-party notices are still not inside the release ZIP or model-free dev
   copy; see `V015_THIRD_PARTY_DEPENDENCIES.md`.
8. Public-suffix protection uses a curated internal subset of the Public
   Suffix List. Rare or unlisted multi-label registry suffixes are handled by
   the last-label fallback, so a rare suffix could still be over-broad.
9. Video frame checks are tested with a synthetic local video only. Real
   cross-origin video, DRM or canvas-tainted video still needs manual review.
10. NudeNet weight redistribution remains **UNRESOLVED / BLOCKED / PROFESSIONAL
   REVIEW**; Owen XS remains research-only with status `LICENSING REVIEW
   REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION`. All licensing requests
   stay **DRAFT / NOT SENT**.

## 7. Files changed or added in this branch

**Extension code:** `extension/domains.js` (new), `extension/keywords.js`
(new), `extension/ai_config.js` (new), `extension/model_nudenet.js` (new),
`extension/offscreen.js`, `extension/background.js`, `extension/content.js`,
`extension/settings.js`, `extension/rules.js`, `extension/policy.js`,
`extension/popup.html`, `extension/popup.js`, `extension/options.html`,
`extension/options.js`.

**Build and tests:** `build.py`, `.gitignore`,
`tools/domains_keywords_test.mjs` (new), `tools/model_free_bg_test.mjs` (new),
`tools/model_free_build_test.py` (new), `tools/browser_model_free_test.py`
(new), `tools/browser_content_test.py` (new), `tools/fake_dom.mjs`,
`tools/rules_test.mjs`, `tools/status_test.mjs`, `tools/content_test.mjs`.

**Documentation:** this file and `V015_THIRD_PARTY_DEPENDENCIES.md`.

**Not changed:** `extension/models/nudenet-320n.onnx`, `extension/manifest.json`,
`extension/engine.js`, v0.14.1 thresholds, `dist/pornguard-ai-0.14.1.zip`, all
historical ZIPs, the annotated `v0.14.1` tag, and all earlier research reports
and licensing requests.
