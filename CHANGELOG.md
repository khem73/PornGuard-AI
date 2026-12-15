# Change log

Every code change that touched behaviour, with the reason and the evidence.
Format: version, date, then one block per file.

---

## 0.14.0 - 15 December 2026

Policy split. No behaviour change. Browser smoke passes in Edge 159.0.4402.55:
17 of 17 checks, evidence `tools/browser_smoke_report.json`.

### extension/policy.js (new)
- **Reason:** the thresholds and the verdict lived in `engine.js`, and
  `background.js` had a second copy for remembered scores. A sensitivity change
  needed two edits.
- **New behaviour:** `policy.js` holds `EXPLICIT_CLASSES`, `SUGGESTIVE_CLASSES`,
  `SENSITIVITY`, `verdictFromScores` and `scoreVerdict`. Pure, no imports, no
  browser API. `engine.js` keeps the tensor, boxes and NMS and imports
  `scoreVerdict`.
- **Tests:** `tools/policy_test.mjs` (26 passed), `tools/parity_test.py` OK,
  `tools/memory_test.mjs` 8 of 8 in each phase.
- **Risk:** low. The formula is the same code, moved.

### extension/background.js
- **Reason:** use one verdict decision for a new scan and for memory.
- **Change:** imports `verdictFromScores` from `policy.js`. `memoryVerdict` no
  longer compares thresholds. Removed the extra `scheduleSave()` call in
  `rememberMedia`, because `remember()` already schedules the save.
- **Tests:** `tools/memory_test.mjs` phases 1 to 3.

### extension/offscreen.js
- **Reason:** simplification.
- **Change:** `readBytes` accepts `bytes64` (base64) or a real `Uint8Array`.
  Removed the byte-buffer branch, which no caller used.

### extension/rules.js
- **Reason:** the 0.13.0 group limit counted domain characters, but the test
  capped the whole regex. `rules_test.mjs` failed 2 checks.
- **Change:** `groupDomains` measures the real `regexFor` pattern, so a rule now
  holds at most `MAX_REGEX_CHARS = 120` characters in total (measured: 133
  accepted, 165 refused). The curated list now makes 33 groups, 66 dynamic
  rules in total.
- **Tests:** `tools/rules_test.mjs` 68 passed, 0 failed.

### extension/manifest.json
- **Change:** version `0.13.0` to `0.14.0`. No permission change.

### tools/
- `policy_test.mjs`: new, 26 tests.
- `browser_smoke.py`: phase two now waits until the worker has written
  `ruleCount` before it asks for rules. Without the wait, "rules work without
  the model" failed once on a slow start (race in the test, not the extension).
- `rules_test.mjs`: the 3000-domain check now proves that every domain matches a
  rule, instead of counting rules.
- `build.py`: `policy.js` added to the required files and to the store scan.

---

## 0.13.0 - 14 December 2026

Browser verification passed in Microsoft Edge 159.0.4402.55 on Windows 11.
Evidence: `tools/browser_smoke_report.json`, 17 of 17 checks passed.

### extension/background.js
- **Reason:** every dynamic rule was lost in a real browser, and every image
  failed to reach the engine.
- **Previous behaviour:** `updateDynamicRules` sent one regex per 1,000
  characters of domain list. Edge refused it with "Rule with id 4 was skipped
  as the regexFilter value exceeded the 2KB memory limit when compiled". The
  call is atomic, so **no** dynamic rule was added: the curated list, the
  categories and safe search were all off. Image bytes went to the offscreen
  page as a `Uint8Array`, which extension messaging turns into a plain object,
  so every picture answered `ai-failed: The source image could not be decoded`.
- **New behaviour:** each rule is checked with
  `chrome.declarativeNetRequest.isRegexSupported` before the update, and a
  refused rule is dropped and reported in `ruleError` instead of killing the
  whole set. Image bytes are sent as base64 (`bytes64`).
- **Tests:** `tools/browser_smoke.py` (64 dynamic rules, mode `redirect`, no
  rule error, curated list matches, queue busy path), `tools/rules_test.mjs`.
- **Remaining risk:** `isRegexSupported` costs one call per rule at install
  (64 calls here). A browser without that API skips the check, and the
  `try/catch` fallback to the plain block rules then applies.

### extension/rules.js
- **Reason:** the browser's regex memory limit is real and small, and the
  category list does not need a regex.
- **Previous behaviour:** groups of up to 1,400 characters of domains, one
  pattern per group, for every block list.
- **New behaviour:** groups of at most 5 domains and 110 characters of pattern
  (measured in Edge: 6 domains accepted, 8 refused). The category list uses
  `requestDomains` with a fixed block page, because it is long and does not
  need the site name. The curated list and the user list keep the regex, so the
  block page can still name the site.
- **Tests:** `tools/rules_test.mjs` (65 passed), `tools/regex_probe.py`
  (measures the real limit), `tools/browser_smoke.py`.
- **Remaining risk:** the limit depends on the browser build. `isRegexSupported`
  in `background.js` is the guard, and the check reports what it dropped.

### extension/content.js
- **Reason:** a real bug found by the new fake-DOM test.
- **Previous behaviour:** `seenPosters` was a `WeakSet`, but a poster is a
  string. `WeakSet.add(string)` throws, and the throw escaped `sweep()`, so
  after the first video with a poster **no picture on the page was checked**.
- **New behaviour:** a `Set` with a cap of 400 entries. The sweep keeps going.
- **Tests:** `tools/content_test.mjs`, "a video with a poster does not stop the
  sweep".
- **Remaining risk:** none known. The set is cleared when it is full, so a very
  long feed can scan the same poster twice.

### extension/offscreen.js
- **Reason:** carry image bytes in a form that survives extension messaging.
- **Previous behaviour:** only accepted `msg.bytes` as a `Uint8Array`.
- **New behaviour:** `readBytes()` accepts `bytes64` (base64), a real
  `Uint8Array`, or a byte buffer, and throws `no image bytes in the message`
  when it has none, which becomes an `{error}` answer, never a verdict.
- **Tests:** `tools/browser_smoke.py` selftest: message path verdict, junk bytes
  rejected, missing model answered `ai-failed` with `status.unavailable`.

### extension/manifest.json
- **Reason:** the browser test passed.
- **Change:** version `0.12.0` to `0.13.0`. No permission change. The released
  package still has 4 permissions; `declarativeNetRequestFeedback` exists only
  in the throw-away copy that the smoke test makes.

### tools/ (test tooling, not shipped)
- `browser_smoke.py`: new. Launches Edge with a separate profile, loads the
  unpacked extension, checks the ruleset, matching, the block page, the ruleset
  switch, queue overflow, the AI timings, and the missing-model path. No adult
  site is contacted: matching uses `testMatchOutcome`, and every DNS name is
  mapped to 127.0.0.1.
- `browser_selftest.js`: new. The page the smoke test opens. Synthetic pictures
  only, drawn with a canvas.
- `content_test.mjs`, `fake_dom.mjs`: new. 47 tests of `content.js` with a fake
  DOM: errors, busy, timeouts and null answers never look safe, the retry
  budget is one try plus two retries, a known video is blocked from memory.
- `onnx_meta.py`: now runs one real inference, because the file only has
  symbolic shapes. Evidence: input `images` `(1, 3, 320, 320)` float32, output
  `output0` `(1, 22, 2100)` float32.
- `regex_probe.py`, `browser_probe.py`: new debug helpers. They print what the
  browser accepts and which targets it makes.

### Docs
- `ROADMAP_REVIEW.md` §10: the measured browser report and the corrected
  release gates.
- `EXTENSION_AI_PLAN.md` §5 and §8: base64 message field, measured timings.
