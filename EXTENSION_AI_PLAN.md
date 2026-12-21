> **SUPERSEDED — historical implementation plan.**
> This plan describes the earlier NudeNet model and architecture. It must not
> be used to build or distribute the current product. PornGuard AI now selects
> NotSoSafety Nano v0.10-preview under the publisher-declared Apache-2.0
> licence; NudeNet is excluded. The model-backed build is a review candidate
> only and is not authorized for public distribution.
>
> Current sources of truth: README.md, LICENSING_RELEASE_DECISION.md,
> RELEASE_READINESS_REGISTER.md and the current build.py.
>
> ---
>
# PornGuard AI — AI inside the extension

Plan for version 1.0: no Python, no local server. A user installs the extension
from the store and it works.

Status: step 4 of 5, in part. The engine is in `offscreen.js` + `engine.js` and
matches `detector.py`. The worker uses it, keeps no server address, remembers
flagged media on disk, and builds all network rules in `rules.js`.

A new settings page, `options.html`, holds the feature cards: adult content,
Shorts and Reels, safe search, custom redirect, custom block message, quotes,
timer and sentence locks, block categories, and the user block and allow lists.
`blocked.html` is the block screen. Two cards and the premium block need a
server or the desktop app, so the page shows them as unavailable.

The browser check passed on 14 December 2026 in Edge 159: the extension loads,
the 9.4 MB ruleset is enabled, a listed site shows `blocked.html`, and the
engine answers through the real message path. See `ROADMAP_REVIEW.md` §10 and
`tools/browser_smoke_report.json`.

`manifest.json` says `0.14.0` after the policy split and a second browser pass
(17 of 17 checks, 15 December 2026). `1.0.0` waits for the quality numbers and
the store checks. A first-run page (`onboarding.html`) opens once at
install and explains the three facts a new user needs.

---

## 1. What changes

| Part | Today | After |
| --- | --- | --- |
| AI engine | `detector.py` on `127.0.0.1:8765` | `offscreen.js` + ONNX Runtime Web, inside the extension |
| Model file | `nudenet` package on the PC | `extension/models/nudenet-320n.onnx`, about 12 MB |
| Runtime | `onnxruntime` Python wheel | `extension/vendor/ort/`, about 15 MB of WebAssembly |
| Install | Python, `run.bat`, then the extension | One click in the store |
| Blocklist | Server `/blocklist` | List inside the package, plus a remote JSON later |
| `background.js` | Downloads an image, POSTs it to the server | Downloads an image, sends bytes to the offscreen document |
| Memory | None. A closed tab is forgotten | Flagged URLs kept in `chrome.storage.local` |
| `server.py`, `supervise.py` | Required | Not needed. Kept for a later desktop mode |

The verdict contract does not change: `explicit`, `suggestive` or `safe`, plus
`scores`, `reasons` and `ms`. All the scoring rules in `detector.py` move to
JavaScript unchanged.

---

## 2. New runtime shape

```
content.js  --"classify this URL"-->  background.js (service worker)
                                            |
                                            | fetch image bytes (host permission)
                                            | ask one question, get one answer
                                            v
                                  offscreen.html + offscreen.js
                                  ONNX Runtime Web (wasm, 1 thread)
                                  session reused, verdict cache
```

Why an offscreen document: a Manifest V3 service worker is stopped after about
30 seconds without work, and Chrome does not support WebAssembly there
reliably. The offscreen document is a normal page, so WebAssembly works and the
model stays loaded. `chrome.offscreen` needs one permission, already added.

Why not the content script: a page can set a content security policy that
blocks WebAssembly, and the model must load once, not once per tab.

---

## 3. Files and versions

| File | Version | Size | Source |
| --- | --- | --- | --- |
| `vendor/ort/ort.wasm.min.mjs` | ONNX Runtime Web 1.31.1 | 54 KB | jsDelivr |
| `vendor/ort/ort-wasm-simd-threaded.mjs` | same | 25 KB | jsDelivr |
| `vendor/ort/ort-wasm-simd-threaded.wasm` | same | 15 MB | jsDelivr |
| `models/nudenet-320n.onnx` | NudeNet 3.4 weights | 12 MB | GitHub release |

Total package about 27 MB before zip. The store limit is 2 GB, so size is fine.

Why the `wasm` build and not the default one: the default bundle includes
WebGPU code that uses `new Function`, which the Manifest V3 content security
policy blocks. The wasm-only build has none.

Files:

| File | Job |
| --- | --- |
| `offscreen.html` | Empty page that holds the engine |
| `offscreen.js` | Model load, decode, resize, queue, messages |
| `engine.js` | Pure maths: tensor, boxes, NMS. No browser API, so the parity test runs it directly |
| `policy.js` | Pure policy: label sets, thresholds, verdict from labels or from remembered scores. No imports |

Settings in `offscreen.js`:

```
ort.env.wasm.numThreads = 1;                          // no SharedArrayBuffer
ort.env.wasm.wasmPaths = chrome.runtime.getURL("vendor/ort/");
```

One thread means more speed is left on the table. Threads need a
cross-origin-isolated page (`cross_origin_embedder_policy` in the manifest),
and that would also require every image host to send a CORP header. Not worth
it for a 320 px model. We measure step 2 and only revisit if it is too slow.

---

## 4. Engine contract

```
classifyImage(bytes | ImageBitmap, sensitivity) -> {
  verdict, score, explicit_score, suggestive_score,
  labels: [{class, score, box}], reasons, ms
}
```

The browser version must give the same answer as `detector.py`. To get that,
the browser must copy these steps exactly:

1. Decode the image. Pad it to a square with **black on the right and bottom**
   only. The picture stays in the top-left corner.
2. Resize to 320 x 320, divide by 255, layout NCHW (channel first).
3. **Channel order is B, G, R, not RGB.** `nudenet.py` converts the picture to
   RGB and then `swapRB=True` swaps it back, so the model has always seen BGR.
   `engine.js` copies that. An RGB tensor moved the suggestive score by 0.075
   and changed a verdict, so this step is not optional.
4. Run the model. Output is `[1, 22, 2100]`: 4 box values and 18 class scores
   for each of 2100 anchors.
5. Keep a row only if its best class score is at least 0.20.
6. Convert the box from centre to top-left. Scale both axes by
   `max(width, height) / 320`. Clip to the picture.
7. Non-maximum suppression with score 0.25 and IoU 0.45, best box wins. Suppress
   when the overlap is **greater** than 0.45, and keep rows above 0.25, like
   `cv2.dnn.NMSBoxes`.
8. Round the box down to whole pixels, exactly like `int()` in Python.
9. Label order is the NudeNet label list. It must match, or the verdict flips.

Known difference: OpenCV resizes with its own filter, the canvas uses a
different one. Measured on 10 test images, the biggest move is **0.007**.
If a verdict sits on a threshold, the two paths can disagree. That is a border
case, not a bug. The test lists these cases and does not hide them.

---

## 5. Message protocol

| From | To | Message | Answer |
| --- | --- | --- | --- |
| content | background | `{type:"classify", url}` | verdict |
| content | background | `{type:"classifyData", dataUrl}` | verdict |
| background | offscreen | `{target:"offscreen", type:"classifyBytes", bytes64, mime, sensitivity}` | verdict |
| background | offscreen | `{target:"offscreen", type:"warmUp"}` | `{ready:true, ms}` |
| background | offscreen | `{target:"offscreen", type:"status"}` | `{ready, model, queue}` |

`bytes64` is the image as a base64 string, not a `Uint8Array`. Reason, measured
in Edge 159: extension messages are JSON, so a `Uint8Array` arrives at the
other side as a plain object. Every picture then failed with "The source image
could not be decoded". Base64 costs a third more bytes and works.

---

## 6. Media memory (step 3)

A user closes a page and opens the same page again. The content must be
blocked again, and it must not wait for a scan.

| Question | Answer |
| --- | --- |
| Where is the memory? | `chrome.storage.local`, key `mediaMemory` |
| What is stored? | Flagged URLs only: `explicit_score`, `suggestive_score`, `verdict`, `ts` |
| What is not stored? | Pictures, and `safe` verdicts |
| How many? | 5000 URLs, oldest dropped first |
| When is it written? | 1.5 s after a change, and on every flag |
| Does it survive a browser restart? | Yes. `chrome.storage.local` is on disk |
| Does it survive a sensitivity change? | Yes. Only the scores are stored, so the verdict is worked out again with the new level |
| How does a page use it? | `content.js` asks `classify`, the worker answers from memory in a few milliseconds. A video asks `cachedVerdicts` with its `src` before it takes a frame |

A video is one URL and many frames, so a flagged frame stores the video URL.
The next visit pauses and blurs it at once.

Site blocking needs no memory: `declarativeNetRequest` dynamic rules stay in
Chrome across a restart, and the worker applies the packaged list again at
start-up and every 12 hours.

### 6.1 Lifecycle and memory


- Create the offscreen document on the first `classify` call, not at install.
  Model load takes 1 to 3 seconds; it must not slow the browser start.
- Show a "warming up" state in the popup and a quiet chip on the page.
- Keep the session alive, close the document after 5 minutes with no work.
- One request at a time. A queue of at most 8; drop the rest for that page.
- Hard cap stays: 400 images per page, 20 frames per video, items under 96 px
  are skipped.
- The worker answers from the disk memory first. That is the whole point of
  step 3: a known item is blocked with no model call.

---

## 7. Failure behaviour

| Failure | Result |
| --- | --- |
| WebAssembly blocked or unsupported | Domain blocking only. Popup says "AI not available on this browser" |
| Model file missing from the package | Same, plus a build check that stops this |
| Session create fails | One retry, then the same message |
| Offscreen document closed by Chrome | Recreated on the next request |
| Slow first scan | Blur the item on suspicion, re-check after the verdict |

---

## 8. Performance budget

| Step | Budget |
| --- | --- |
| Fetch image bytes in the worker | 50 to 300 ms |
| Send to offscreen | under 5 ms |
| Decode and preprocess | 10 to 30 ms |
| Inference, single thread, 320 px | 150 to 400 ms, guess |
| Postprocess and score | under 5 ms |
| **Total, cold** | **under 800 ms** |
| **Total, cached** | **under 5 ms** |

Measured in a real browser on 14 December 2026 (Edge 159.0.4402.55, Windows 11,
Intel64 Family 6 Model 154, single WASM thread, 320 px, `tools/browser_smoke.py`):

| Step | Measured | Where |
| --- | --- | --- |
| Postprocess and score, 3 sensitivity levels | 2 to 4 ms | `engine.js` under Bun |
| Full detection in Python | 127 ms | `detector.py` |
| Model load plus first picture (cold) | **1216 ms** | `selftest.html` in Edge |
| Inference plus decode, warm, 10 runs | **median 292 ms**, max 325 ms, min 241 ms | same |
| Inference, 1280 x 720 picture, warm | 255 ms | same |
| Extension worker ready after start | 9.2 s, includes the 9.4 MB ruleset compile | smoke test |
| Five pictures through the message path | 256 ms for one, single thread | same |

The budget of 800 ms holds for a warm engine. The first picture of a session
costs about 1.2 s because the model loads then. That is one slow picture, not a
miss. Inference is under 800 ms, so threads and WebGPU stay out of 0.13.0.

---

## 9. Work order

| Step | Work | Done when |
| --- | --- | --- |
| 1 | Plan, manifest, build script, icons, vendored files | `python build.py check` passes |
| 2 | `offscreen.html`, `offscreen.js`, `engine.js` | **Done.** Same verdict as `detector.py` on 10 test images, scores within 0.007 |
| 3 | `background.js`: remove the server call, route to offscreen, keep media memory | **Code done.** Worker test passes in two processes. Needs a browser check |
| 4 | UI: first-run page, popup status, errors, "warming up" | A new user can install and understand it in 30 seconds |
| 5 | QA matrix and numbers for the release checklist | Phase 4 of `RELEASE_CHECKLIST.md` is ticked |

Steps 2 and 3 can be one release, but they are tested separately: parity first,
then the real page.

---

## 10. Test plan

1. **Parity harness** (`tools/parity_test.py`): saves the model output for each
   test image, runs the real `engine.js` code on it under Bun, and compares
   boxes and scores with `detector.py`. It also runs a browser-like preprocess
   to measure the filter difference. Result on 10 December: 0.000 to 0.007,
   one border case at low sensitivity.
2. **Browser smoke test**: load the unpacked extension, open the demo page, and
   compare the verdict and the `ms` number with the Python service.
3. **False-positive set**: 50 normal photos. Record blur rate at Medium.
4. **False-negative set**: 50 soft-porn style images. Record the miss rate at
   High.
5. **Memory**: 300 images on one page, extension memory stays under 500 MB.

---

## 11. Risks

| Risk | Effect | Answer |
| --- | --- | --- |
| **Model licence: AGPL-3.0** | The NudeNet repository is AGPL-3.0. The weights come from Ultralytics YOLOv8, which is also AGPL-3.0 unless a paid licence is bought. Shipping the file inside an extension is distribution, so the source duty applies to the whole extension. | **Decided: option (a).** The extension source is published under AGPL-3.0 (`LICENSE`), so the duty is met at no cost. The other options were (b) buy the Ultralytics licence, about 200 USD per year, or (c) swap to a permissive model. The engine keeps one `classifyImage` entry point, so a model swap stays cheap if we change our mind. |
| Single-thread speed | Slow first scans | Measure in step 2. Then threads or WebGPU. |
| 27 MB package | Slower first install from the store | Acceptable. No remote model download, because the store forbids remote code. |
| WebAssembly op not supported | Model fails to load | Test in step 2 with the real file. If needed, use the 640m model or an older ONNX opset. |
| A store reviewer doubts "AI in browser" | Delay | The privacy policy and the listing say the model is local. No network calls to any server. |
| Canvas resize differs from OpenCV | Scores move a little | Tune thresholds on the test set, keep parity within 0.05. |

---

## 12. Not in this plan

- Full-device blocking (`proxy.py`) and the Windows service. Those stay for the
  desktop product, after the extension is live.
- Phone support. Needs a DNS filter.
- A cloud fallback. It would break the privacy promise and the store listing.

---

## 13. Commands

```
python tools/make_icons.py     # draw the icons
python build.py deps           # download ONNX Runtime Web, copy the model
python build.py check          # check the package before upload
python build.py zip            # dist/guardian-<version>.zip
python tools/parity_test.py    # browser engine against detector.py
python tools/onnx_meta.py      # real input/output contract of the model
"$FREEBUFF_BUN" tools/content_test.mjs   # content.js with a fake DOM
python tools/browser_smoke.py  # real Edge: ruleset, block page, AI, timings

export GUARDIAN_TEST_STORE=/tmp/store.json    # worker memory, two processes
"$FREEBUFF_BUN" tools/memory_test.mjs --phase=1
"$FREEBUFF_BUN" tools/memory_test.mjs --phase=2
```

`build.py zip` stops with an error when `offscreen.html`, `offscreen.js` or
`engine.js` is missing. A package without the engine has no detector, so it
must not reach a store.

`build.bat` does all four. No Node.js and no `npm` are needed.
