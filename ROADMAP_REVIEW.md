# Roadmap review and design

Review of `PornGuard_AI_Development_Roadmap.pdf` (v0.13 planning baseline)
against the real code in `extension/`. The roadmap says it was written without
looking at the source tree. This file is that look.

Status: 15 December 2026, package `0.14.0`. The browser gate in §6 is **passed**
(Edge 159, 17 of 17 checks, §10; repeated at 0.14.0 on 15 December). The policy
split (§7) is **done**. Quality measurement (§8 step 5) is **not started**.

---

## 1. Verdict

The roadmap is right about method and wrong about four facts.

Right: understand the pipeline before adding features; measure the model;
never call an unknown result safe; keep Edge and Chrome as one product.

Wrong: it treats the ONNX contract, error handling and tests as unknown. They
are already built and written down in `EXTENSION_AI_PLAN.md` §4 and §7. Read
§2 below before starting Phase 1.

Adopt the roadmap with the four decisions in §4. Do not start Phase 2 code
until the browser test in §6 passes.

---

## 2. Roadmap assumption -> what the code shows

| Roadmap says | Reality | Evidence |
| --- | --- | --- |
| Output shape `[1, 22, 2100]` "treat as an assumption" | **True.** Input `images` float `[batch, 3, h, w]`, output `output0` float `[batch, 22, anchors]`. 22 = 4 boxes + **18** NudeNet classes. At 320 px, anchors = 40² + 20² + 10² = **2100** | `python tools/onnx_meta.py` |
| "Read model metadata, log output names" | The code does not hardcode the name. `offscreen.js` uses `model.inputNames[0]` and `model.outputNames[0]` | `offscreen.js` |
| "Output validation not integrated" | Bound checks exist: `unavailable` sticks after a load failure, every request answers `{error}`, queue capped at 8, one retry after the offscreen page closes | `offscreen.js`, `background.js` |
| "Regression tests are illustrative only" | Real tests exist: `tools/rules_test.mjs` **60 passed, 0 failed**; `tools/parity_test.py` compares `engine.js` with `detector.py` (max move 0.007) | run them |
| "Browser tests not verified" | **No longer true** since 14 Dec 2026. Edge 159 loads the package, enables the ruleset and blocks a listed site | §10, `tools/browser_smoke_report.json` |
| "AI performance: no numbers" | **No longer true.** Cold 1216 ms, warm median 292 ms | §10 |
| "Chrome first, Edge second" | Contradicts our cost decision: the Edge store is free, the Chrome store costs 5 USD | decision D1 |

The preprocessing contract (black pad to bottom-right, BGR channel order, score
0.20, NMS 0.25/0.45, `int()` boxes) is fixed and tested. Do not "clean it up" in
Phase 2 without the parity harness.

---

## 3. Gaps the audit found

| # | Gap | Severity | State |
| --- | --- | --- | --- |
| G1 | **Fail-open.** `content.js` returned on any error and had already marked the item "done". A failed fetch, a busy queue or a timeout looked exactly like a clean picture, and it never asked again. This breaks roadmap principle 3 | High | **Fixed today** (§5) |
| G2 | The 9.4 MB static ruleset (502 rules, 501,245 domains) is packaged but never loaded by a real browser. If Chrome rejects it, site blocking silently drops to 150 domains | High, release blocker | **Closed.** Edge compiles it, 64 dynamic rules sit next to it, `getAvailableStaticRuleCount()` returns 329,498 |
| G3 | No measured load time or inference time. The 800 ms budget is a guess | Medium, Phase 1 gate | **Closed.** Cold 1216 ms, warm median 292 ms (§10) |
| G7 | **All dynamic rules were lost in the browser.** One long `regexFilter` failed the compiled-memory limit, the atomic update failed, so the curated list, the categories and safe search did nothing while the page looked protected | Critical | **Fixed in 0.13.0** (§10.2) |
| G8 | **The AI never answered in the browser.** Image bytes sent as `Uint8Array` arrive as a plain object through extension messaging, so every picture failed to decode | Critical | **Fixed in 0.13.0** (§10.3) |
| G9 | `WeakSet.add(string)` threw on every video poster and stopped the whole page sweep, so pictures after the first video were never checked | High | **Fixed in 0.13.0** (§10.4) |
| G4 | No labelled evaluation. Precision, recall and miss rate are all unknown, so the listing may not claim accuracy | Medium, Phase 4 gate | not started |
| G5 | Message schemas are implicit; the same object shape is built in three files | Low, Phase 2 | design in §7 |
| G6 | Thresholds lived in `engine.js` and were copied into `background.js` (`verdictFromScores`) | Low, Phase 2 | **Fixed in 0.14.0** (§7) |

G1 is the one correctness bug. Everything else is missing evidence.

---

## 4. Decisions that change the roadmap

**D1 - Edge first, one artifact.** Build once. Submit the same zip to Edge
(free) first, then Chrome (5 USD) when money is available. Phase 6 becomes
"one binary, two stores". Keep browser-specific code behind one helper file if
Edge ever differs. The exit gate is unchanged: the smoke test must pass **in
each store's build** before that store is called supported.

**D2 - Version numbers follow the roadmap.** `0.13.0` = engine verified in a
real browser. `0.14.0` = architecture split. `0.15.0` = measured AI quality.
`1.0.0` = store release. Reason: an investor sees `1.0.0` once, and it must
mean the tests passed. `0.12.0` stays until the smoke test passes.

**D3 - Unknown is not safe.** See §5. Conservative policy: blur nothing on
error, tell the user, retry twice, never store an error as a verdict.

**D4 - Evaluation data.** No explicit material in the repo, in tests, or in
chat. Use synthetic, licensed or consent-based images and record the source per
image. Report sample counts with every metric. Never write "blocks 100%".

---

## 5. Failure policy (now in `content.js`)

| Failure | Before | Now |
| --- | --- | --- |
| Image fetch fails, queue busy, engine down, no verdict | silent skip, never retried | counted, chip after 3, retried on the next sweep |
| Same item fails 3 times | never checked again | stays unblurred and unmarked, no false "safe" stored |
| Engine cannot load at all | popup says so | unchanged; site blocking still works |
| Model output malformed | `classifyTensor` can throw, answer is `{error}` | unchanged; now retried, not swallowed |

Retry budget: 2 per element. After that the element is left alone until the
page reloads, so a broken site cannot loop the engine.

---

## 6. Test ladder, mapped to real commands

| Layer | Command | Gate | Result 14 Dec 2026 |
| --- | --- | --- | --- |
| Model contract | `python tools/onnx_meta.py` | 22 = 4 + 18, anchors 2100 | **pass**: `images` (1,3,320,320), `output0` (1,22,2100) |
| Pure logic, rules | `"$FREEBUFF_BUN" tools/rules_test.mjs` | all pass | **pass**: 65 |
| Pure logic, page | `"$FREEBUFF_BUN" tools/content_test.mjs` | all pass | **pass**: 47 |
| Parity with Python | `python tools/parity_test.py` | boxes and scores within 0.05 | **pass**: 0.000 to 0.007, one border case at low |
| Package | `python build.py check` | OK, 502 static rules, 501,245 domains | **pass** |
| **Browser smoke (the gate)** | `python tools/browser_smoke.py` | 17 of 17 checks | **pass** (§10) |
| Latency | smoke test, 10 warm runs | median and max recorded | **pass**: 292 / 325 ms |
| Quality | 200 labelled pictures | precision, recall, miss rate | **not started** |

The browser gate for `0.13.0` is passed. The next gate is the quality set,
which blocks `0.15.0` and blocks every accuracy claim in the store listing.

---

## 7. Target design for `0.14.0` (done 15 December 2026)

Split by job, not by file size. Each box gets one purpose and a typed-ish
contract written in one table:

```
content.js      page reading, DOM marking, retry policy   (no maths)
   | messages: classify | classifyData | cachedVerdicts | rememberMedia
background.js   network rules, media memory, permissions  (no maths)
   | messages: classifyBytes | warmUp | status
offscreen.js    load, decode, resize, run the model        (no thresholds)
engine.js       tensor, NMS, boxes                          (pure, tested)
policy.js       thresholds, verdict, sensitivity, reasons   (new, pure, tested)
```

Done: `policy.js` holds `EXPLICIT_CLASSES`, `SUGGESTIVE_CLASSES`,
`SENSITIVITY`, `verdictFromScores` and `scoreVerdict`. `engine.js` imports
`scoreVerdict`, and `background.js` imports `verdictFromScores` for remembered
scores. One sensitivity change touches one file. `tools/policy_test.mjs` has 26
tests; `parity_test.py` and `memory_test.mjs` pass.

Keep `engine.js` browser-free. Keep `policy.js` browser-free. That is what makes
the tests cheap.

---

## 8. Work order from here

| Step | Work | Done when |
| --- | --- | --- |
| 1 | User runs Way A (USB, load unpacked) | 5 checks pass, or a fault is reported |
| 2 | Fix faults; measure load and inference time | numbers recorded in `EXTENSION_AI_PLAN.md` §8 |
| 3 | Set `0.13.0`, `python build.py zip` | zip uploads to Edge Partner Center |
| 4 | `policy.js` split + tests | rules and policy tests pass, no behaviour change |
| 5 | 200-picture measured set | precision, recall and miss rate written down |
| 6 | Tile scan + extra video frames (only if step 5 shows misses) | miss rate improves, FP rate does not grow |
| 7 | `1.0.0` when §6 gates pass | store listing says only what was measured |

Step 6 is a feature. It waits for step 5, as the roadmap says.

---

## 9. What this review changed today

- `extension/content.js`: unknown results are no longer treated as safe, and a
  failed check is retried (max 2). See §5.
- `tools/onnx_meta.py`: new. Prints the real model contract from the packaged
  file, so Phase 1 has evidence instead of an assumption.

Checks after the change: `content.js` parses; `rules_test.mjs` 60 passed, 0
failed; `build.py check` OK.

---

## 10. Browser verification report (14 December 2026)

Run with `python tools/browser_smoke.py`. Full data in
`tools/browser_smoke_report.json`.

| Item | Value |
| --- | --- |
| Browser | Microsoft Edge 159.0.4402.55 (headless, separate profile) |
| Operating system | Windows 11, Intel64 Family 6 Model 154 |
| Build | unpacked `extension/` from this repo, `0.13.0` after the fixes |
| Static ruleset | `adult`, 502 rules, 501,245 domains, 9.39 MB, **enabled** |
| Dynamic rules | 64, mode `redirect`, no rule error |
| Static capacity left | `getAvailableStaticRuleCount()` = 329,498 |
| Worker ready | 9.2 s after browser start (includes the ruleset compile) |
| Ruleset load error | none |

### 10.1 Matching (17 checks, all pass)

| Check | Result |
| --- | --- |
| A listed domain matches the static ruleset | 7 of 7, rule ids 1, 2, 251, 501, 502 |
| A harmless control domain matches nothing | 6 of 6 (`google.com`, `wikipedia.org`, `github.com`, `example.com`, `bbc.co.uk`, `reddit.com/r/pornfree`) |
| A blocked address lands on the block page | `https://0-0.asia/` to `chrome-extension://<id>/blocked.html` |
| A harmless page opens normally | `https://example.com/` not redirected |
| A search page gets safe search | `google.com/search` matches a dynamic rule |
| Ruleset off removes the big-list matches | yes, and the curated list still blocks |
| Ruleset on restores them | yes |
| Five pictures through the page, worker and engine | 1 verdict, 256 ms |
| 20 pictures at once | 9 verdicts, 11 `{error:"busy"}`, 0 invented verdicts |
| Model file missing | `{error:"ai-failed"}`, status `unavailable`, rules still block |
| Junk bytes | throws, no verdict |

No adult site was contacted. Matching used `testMatchOutcome`, one navigation
used a blocked address with every DNS name mapped to 127.0.0.1, and the
pictures were synthetic shapes drawn with a canvas.

### 10.2 G7, the dynamic rules that did not exist

Edge answered: *Rule with id 4 was skipped as the "regexFilter" value exceeded
the 2KB memory limit when compiled.* The call is atomic, so 0 of the 64 rules
were added. Measured limit with `tools/regex_probe.py` on our own list: 6
domains per pattern (133 characters) accepted, 8 (165 characters) refused.

Fix: at most 5 domains and 110 characters per regex; the category list uses
`requestDomains`; `isRegexSupported` checks each pattern before the update, so
one refused pattern can never delete the rest.

### 10.3 G8, the AI that never answered

20 of 20 pictures answered `ai-failed: The source image could not be decoded`.
Cause: extension messages are JSON, so a `Uint8Array` arrives as a plain
object. Fix: base64 (`bytes64`). The message path now returns a verdict.

### 10.4 G9, the sweep that stopped at the first video

`WeakSet.add(poster)` throws on a string. The throw left `sweep()` before the
remaining pictures were reached. Fix: a bounded `Set`. Pinned by
`tools/content_test.mjs`.

### 10.5 Measured performance

| Step | Value |
| --- | --- |
| Cold: model load + decode + resize + inference | 1216 ms |
| Warm, 10 runs | median 292 ms, min 241 ms, max 325 ms |
| Warm, 1280 x 720 picture | 255 ms |
| Postprocess and score (Bun) | 2 to 4 ms |

Under the 800 ms budget when warm. The first picture of a session is slower
because the model loads then. No second thread, no WebGPU.

### 10.6 What this test cannot prove

- The block page, the popup and the settings page were not looked at with a
  human eye. The block page URL was reached; its text was not read.
- Blur of a real picture on a real feed was not seen. The tests use synthetic
  pictures and a fake DOM.
- Extension disable and enable, and a browser restart with real user data, were
  not repeated after the fixes.
- Precision and recall are still unknown. No accuracy claim is allowed yet.
- The test adds one permission to a copy only. The shipped package was not run
  with `testMatchOutcome`.

---

## 11. State of the work after 0.13.0

| Item | State |
| --- | --- |
| Model contract, ONNX metadata, parity | **Done**, verified |
| Fail-closed result handling (`content.js`) | **Done**, 47 tests |
| Static ruleset in a real browser | **Done**, verified |
| Dynamic rules in a real browser | **Done**, verified |
| AI in a real browser, message path | **Done**, verified |
| Performance numbers | **Done**, recorded |
| Version `0.13.0`, zip | **Done** |
| Human look at the UI, blur on a real feed | **Pending**, needs the user |
| `policy.js` split (`0.14.0`) | **Done**, 26 policy tests, smoke 17 of 17 |
| 200 picture quality set (`0.15.0`) | **Not started** |
| Store items: support email, hosted privacy page, screenshots 3 to 5 | **Pending**, needs the user |

The user's own four checks in `store/EDGE_LAUNCH.md` §2b are still worth doing:
they are the only test with real sites and real pictures. The smoke test makes
them cheap to trust, not unnecessary.
