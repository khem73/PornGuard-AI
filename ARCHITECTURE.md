> **SUPERSEDED — historical architecture document.**
> This file describes the earlier server-based NudeNet design. It is not the
> current implementation or a release guide. The selected implementation is
> the Chromium extension with NotSoSafety Nano v0.10-preview and local
> ONNX Runtime Web. NudeNet is excluded. The model publisher declares
> Apache-2.0 and free commercial use; training-data upstream rights have not
> been independently audited. The project source remains AGPL-3.0.
>
> Current sources of truth: README.md, LICENSING_RELEASE_DECISION.md,
> RELEASE_READINESS_REGISTER.md and extension/THIRD_PARTY_NOTICES.md.
> Public distribution is currently NOT AUTHORIZED.
>
> ---
>
# PornGuard AI — architecture

Version 0.2 · 10 December 2026

This document shows the parts of PornGuard AI, how they talk, how the AI makes a
decision, and which tools we need.

It describes the **desktop mode**: the Python detector on `127.0.0.1:8765`. The
store version runs the same AI inside the extension, with no server and no
Python. `EXTENSION_AI_PLAN.md` describes that version and the media memory that
keeps a flagged item blocked after the page is closed.

---

## 1. Goal and scope

**Goal:** stop nude content, porn video and porn sites on one Windows computer.
This includes soft porn on Instagram, Reddit and X.

**Scope for v1:** one user, one computer, Chrome or Edge.

**Out of scope for v1:** phones, other users, other browsers, a cloud account,
a parent dashboard.

**Rule that shapes all design choices:** the picture must never leave the
computer. All AI runs on the device. The network is used only to download the
list of blocked sites.

---

## 2. Design principles

1. **Local first.** No image goes to the internet. This keeps the user private
   and the cost at zero.
2. **Layers, not one lock.** Site blocking, image scanning and video scanning
   are separate. If one fails, the others still work.
3. **Fast path first.** A known bad domain is blocked in milliseconds. The AI
   runs only on content that passes the domain check.
4. **One contract.** Every part asks the detector the same question and gets
   the same three verdicts. We can change the model and keep the API.
5. **Say what happened.** Every verdict carries its reasons and the time it
   took. Without that, we cannot tune the thresholds.

---

## 3. System view

```
                        Windows computer (one machine)
+---------------------------------------------------------------------------+
|                                                                           |
|  Chrome / Edge                        PornGuard AI extension (MV3)            |
|  +---------------------------+        +-------------------------------+   |
|  | web page                  |        | content.js                    |   |
|  |  <img> <video>            |<-------|  sweep, observe, blur/hide    |   |
|  |                           |  CSS   |  canvas frame capture         |   |
|  +---------------------------+        +---------------+---------------+   |
|                                                   | messages            |
|                                       +-----------v---------------+     |
|                                       | background.js (worker)    |     |
|                                       |  settings, verdict cache  |     |
|                                       |  declarativeNetRequest    |     |
|                                       +-----+-------------+-------+     |
|                                             | HTTP        | fetch       |
|                                             |             v             |
|  +------------------------------------------v--+   +-----------------+   |
|  | Detector service  server.py  :8765          |   | image URLs on   |   |
|  |  Flask API: /classify /health /blocklist    |   | the web         |   |
|  |                /stats /demo                 |   +-----------------+   |
|  |  +---------------------------------------+  |                         |
|  |  | detector.py  (AI engine)              |  |                         |
|  |  |  cache -> NudeNet ONNX 320n -> score  |  |                         |
|  |  +---------------------------------------+  |                         |
|  |  blocklist.txt (150) + rules/adult.json (500k) |  |                      |
|  +---------------------------------------------+  |                         |
|             ^                                     |                         |
|             | start, restart, log                 |                         |
|  +----------+------------------------------+      |                         |
|  | supervise.py  (watchdog)                |      |                         |
|  |  started by Windows Task Scheduler      |      |                         |
|  +-----------------------------------------+      |                         |
|                                                   |                         |
|  Optional layer: proxy.py :8080  (blocks domains for other apps)          |
+---------------------------------------------------------------------------+
```

The extension is the only part that sees a page. The detector is the only part
that sees a picture. The watchdog is the only part that starts the detector.

### 3.1 The store version (no Python, no server)

The store build deletes the Python service and its watchdog. The AI moves inside
the extension:

```
content.js  --"classify url"-->  background.js (worker)
                                     |  memory: URL and picture hash on disk
                                     |  fetch the picture bytes
                                     v
                          offscreen.html + offscreen.js
                          ONNX Runtime Web (wasm), NudeNet 320 px
                                     |
                                     v
                          verdict: explicit / suggestive / safe
```

What replaces what:

| Desktop part | Store part |
| --- | --- |
| `server.py` on `127.0.0.1:8765` | `offscreen.js` in the extension |
| `detector.py` and the `nudenet` package | `engine.js` plus `models/nudenet-320n.onnx` |
| `/blocklist` from the server | `blocklist.txt` in the package, plus one optional remote JSON |
| `supervise.py` | `chrome.alarms` and the worker, which Chrome restarts |
| `proxy.py` for other apps | Not in the store build. Later desktop mode only. |

The block rules stay `declarativeNetRequest`, so the browser does the blocking.
A new user sees `onboarding.html` once at install, then the popup and the
settings page. `EXTENSION_AI_PLAN.md` has the full design of this version.

---

## 4. Components

| # | Component | File | Job | Talks to |
| --- | --- | --- | --- | --- |
| 1 | Detector service | `server.py` | HTTP API, blocklist, counters, demo page | extension, watchdog |
| 2 | AI engine | `detector.py` | Model, scoring, cache | server |
| 3 | Blocklist | `blocklist.txt` | One domain per line | server |
| 4 | Watchdog | `supervise.py` | Start, restart, log the detector | Task Scheduler, server |
| 5 | Auto-start | `install.ps1`, `install.bat`, `uninstall.bat` | Task at logon | Windows |
| 6 | Worker | `extension/background.js` | Settings, block rules, verdict cache, HTTP to detector | server, content script |
| 7 | Page agent | `extension/content.js` | Find media, capture frames, blur or hide | worker, page |
| 8 | Style | `extension/content.css` | Blur, hide, reveal, chip | page |
| 9 | Control panel | `extension/popup.html` + `popup.js` | On/off, sensitivity, style, status, counters | worker, storage |
| 10 | Network layer (optional) | `proxy.py` | Block domains for apps that use the Windows proxy | Windows proxy setting |

### 4.1 Why the worker does the network call

The content script runs on the page origin. The detector is `127.0.0.1`.
A page has no right to call it, so the request would fail. The service worker
runs on the extension origin and can call it. Also, the worker keeps one cache
for all tabs.

### 4.2 Why the watchdog is a separate file

`server.py` must stay easy to start by hand. The watchdog must survive a crash
of `server.py`. Two files keep both simple. The watchdog writes
`logs/guardian.log` so a crash leaves a trace.

---

## 5. Data flow

### 5.1 Image on a page

1. `content.js` sweeps `img` and `video` in or near the viewport. Small items
   (under 96 px) are skipped. The page is capped at 400 scans.
2. The worker receives `{type:"classify", url}`.
3. The worker checks its cache (800 entries, keyed by URL).
4. The worker downloads the image bytes with the site cookies.
5. The worker sends the bytes to `POST /classify?sensitivity=…`.
6. The detector checks its cache (2000 entries, keyed by image hash plus
   sensitivity).
7. On a miss, the detector writes a temp file and runs NudeNet.
8. The detector scores the labels and returns a verdict.
9. The worker returns the verdict to the content script and caches it.
10. The content script adds a CSS class: `guardian-explicit`,
    `guardian-suggestive` or nothing.

### 5.2 Video

1. A `video` element runs a timer every 2.5 s, up to 20 samples.
2. The frame is drawn to a 320 px canvas and sent as a JPEG data URL.
3. Only `explicit` stops and blurs the video. `suggestive` leaves it playing,
   because one odd frame must not kill a normal video.
4. A cross-origin video gives a tainted canvas. Then we get no frame, and only
   domain blocking applies.

### 5.3 Site block

1. The worker asks `GET /blocklist` at install, at browser start, and every
   12 hours.
2. It writes the list to `chrome.storage.local` and builds
   `declarativeNetRequest` rules, 100 domains per rule.
3. Chrome blocks the request itself. No page code runs. This is the fastest
   and strongest layer.
4. If the detector never answered, the worker uses the last saved list, or the
   20-domain seed list inside `background.js`.

---

## 6. AI integration

### 6.1 Model

| Item | Value |
| --- | --- |
| Model | NudeNet 320n, detector part only |
| Format | ONNX, about 10 MB, downloaded once to `~/.nudenet` |
| Type | Object detector. Finds body regions and labels them. |
| Classes used | 9 (5 exposed, 4 covered or skin) |
| Input | Any image. The model resizes to 320 x 320. |
| Runtime | `onnxruntime` CPU, no GPU needed |
| Measured speed | 60–130 ms per image on the test computer |
| Cost | Zero. No API key. No internet at run time. |

### 6.2 Pipeline

```
bytes -> size check (12 MB) -> temp file -> NudeNet -> labels[]
      -> keep the best score for each class -> score -> verdict + reasons
```

`skin_ratio()` runs a second, cheap check: the share of skin-coloured pixels.
It is a hint for tuning, not a verdict, because walls and sand have skin tones.

### 6.3 Scoring rules

| Verdict | Rule | Effect in the browser |
| --- | --- | --- |
| `explicit` | An exposed class is above the explicit threshold | Blur, or hide, and pause videos |
| `suggestive` | Covered breast and covered genitalia, or a large covered area, is above the suggestive threshold | Blur, click to reveal |
| `safe` | No rule matched | Nothing |

Suggestive score = max of:
`min(covered breast, covered genitalia) x 1.2`, `covered breast x 0.85`,
`belly x 0.9`. The first term catches swimwear and lingerie, because those
pictures show both regions at once.

### 6.4 Sensitivity

| Level | Explicit threshold | Suggestive threshold | Use |
| --- | --- | --- | --- |
| low | 0.45 | 0.75 | Few false alarms |
| medium | 0.30 | 0.60 | Default |
| high | 0.18 | 0.45 | Strict, also blocks arm and shoulder shots |

A lower threshold blocks more and errs more. The user picks the level. The
level is part of the cache key, so a change takes effect at once.

### 6.5 Cost control

- Two caches: 800 URLs in the browser, 2000 image hashes in the service.
- Only items near the viewport are scanned, and only when the tab is visible.
- A page is capped at 400 scans and a video at 20 frames.
- Items under 96 px are skipped. They cannot be seen well anyway.

Budget per image: fetch 50–300 ms, POST 5–20 ms, model 60–130 ms. Target
total under 500 ms. A blurred placeholder covers the gap, so the user never
sees the raw image before the verdict.

### 6.6 Known misses (must be fixed by the model, not by the threshold)

- Drawn and anime content.
- Cropped pictures, where the model finds no full region.
- Heavy compression, dark scenes, small faces.
- Soft porn that looks like a normal photo to the model.
- Text-only pages and site names that no list contains.

### 6.7 Planned AI improvements, in order

1. **Text signal.** Score the page URL, the image `alt` text and the hashtags
   with a small word list. Add the result as a boost to the image score.
2. **Second pass.** If the score is between the two thresholds, run the image
   again at 640 px. Cost goes up, precision too.
3. **Bigger model.** Keep `Detector.classify()` as the contract. Put a better
   ONNX model behind it, for example a 640 px detector. The API does not change.
4. **Feedback loop.** Add `POST /report` for "this was wrong". Store the
   picture hash and the user's answer in SQLite. Use it to tune the thresholds
   and to test a new model before we ship it.
5. **Test set.** 500 labelled images from real social feeds. Measure precision
   and recall for each level before and after every change.

---

## 7. Interfaces

### 7.1 HTTP API (local only, port 8765)

| Method | Path | Body | Answer |
| --- | --- | --- | --- |
| GET | `/health` | — | `ok`, `version`, `model`, `blocklist_size`, `uptime_s` |
| POST | `/classify` | raw image bytes, multipart `image`, or JSON `{url}` | `verdict`, `score`, `explicit_score`, `suggestive_score`, `labels[]`, `reasons[]`, `skin_ratio`, `ms`, `cached` |
| GET | `/blocklist` | — | `count`, `domains[]` |
| GET | `/stats` | — | `scanned`, `explicit`, `suggestive`, `safe`, `uptime_s` |
| GET | `/demo/` | — | Test page |
| POST | `/classify` | `?sensitivity=low\|medium\|high` | Same as above |

Rules: JSON errors always (`{"error": …}`), CORS open for the extension
origin, 12 MB limit, 502 on a failed download.

### 7.2 Extension messages

| From | Message | Answer |
| --- | --- | --- |
| content | `{type:"classify", url}` | verdict or `{error:"detector-offline"}` |
| content | `{type:"classifyData", dataUrl}` | verdict |
| popup | `{type:"refreshBlocklist"}` | `{count}` |
| popup | `{type:"applyRules"}` | `{ok}` |

### 7.3 Storage keys (`chrome.storage.local`)

`settings` (enabled, mode, sensitivity, serverUrl, revealSuggestive),
`blocklistCache`, `stats` (scanned, blocked).

---

## 8. Failure behaviour

| Failure | What the user sees | What still works |
| --- | --- | --- |
| Detector stopped | Chip: "detector offline" after 3 failures | Site blocking from the saved list |
| Model error on one image | No mark on that image | All other images |
| Detector slow (many tabs) | Images blur later | Queue is per request, cache helps |
| No internet | Blocklist falls back to the saved list | Image scanning is local, so it works |
| Cross-origin video | No frame check | Domain blocking |
| Watchdog stopped | Nothing | The detector keeps running until it crashes |
| Extension off | Nothing | Nothing. This is the main way to bypass. |

Decision: **fail open for pictures, fail closed for known domains.** A picture
we cannot check must not freeze the whole page. A known bad domain must stay
blocked even when the detector is down.

---

## 9. Security, privacy, tamper resistance

- The service listens on `127.0.0.1` only. It is not reachable from the LAN.
- Images stay in RAM, except for one short temp file for the model. That file
  is deleted after the call.
- The log stores verdicts and times, not pictures.
- No account and no telemetry. Nothing leaves the computer.

**Tamper resistance today: none.** The user can turn the extension off, end the
task, or open another browser. That is correct for a self-control tool and
wrong for a parental tool.

To make it strong, in this order:

1. Password lock on settings and on "off".
2. Windows service that runs before logon, with no tray icon.
3. Group Policy or registry policy to force the extension on, and to turn off
   incognito, so the extension cannot be silently bypassed.
4. Separate Windows account for the protected user, without admin rights.

---

## 10. Tools required

### 10.1 Needed today (already installed and used)

| Need | Tool | Why this one |
| --- | --- | --- |
| Language | Python 3.12 | Installed here. No Node on the machine. |
| AI model | NudeNet 3.4 (`nudenet`) | Free, local, ONNX, 18 body classes |
| Model runtime | `onnxruntime` | Fast CPU inference, no GPU |
| Image work | `pillow`, `numpy` | Decode, size checks, skin ratio |
| Web API | `flask`, `werkzeug` | Small and clear. Enough for one user. |
| HTTP client | `requests` | URL download in the service, health check in the watchdog |
| Browser shell | Chrome or Edge, Manifest V3 | The only place we can blur page content |
| Auto-start | Windows Task Scheduler via PowerShell | Starts at logon, no admin, no extra install |
| Proxy layer | Python `socket` in `proxy.py` | No extra dependency |
| Checks | `python -m py_compile`, `curl`, browser DevTools | Small and enough |

### 10.2 Needed for the next step (v0.3)

| Need | Tool | Why |
| --- | --- | --- |
| Production server | `waitress` | Flask's dev server warns and is single-purpose. Waitress is pure Python on Windows. |
| One file app | `PyInstaller` | User does not install Python. About 200–250 MB, because of the model. |
| Report history | `sqlite3` (in Python) | No server to run. One file on disk. |
| Test set and metrics | `scikit-learn` or a small script | Precision, recall, false-positive rate per level |
| Page tests | Playwright | Test Instagram and Reddit style pages without a live account |

### 10.3 Needed for the strong version (v1.0)

| Need | Tool | Why |
| --- | --- | --- |
| Windows service | WinSW or NSSM | Runs before logon, restarts on crash, no console |
| Policy lock | Group Policy / registry (Chrome and Edge ADMX) | Force extension, block incognito, stop uninstall |
| Phone and other devices | DNS filter such as AdGuard Home or Pi-hole | Covers the whole Wi-Fi, not only one PC |
| Installer | Inno Setup or MSIX | One click, clean uninstall |

### 10.4 Hardware

2 CPU cores, 4 GB RAM, about 300 MB free disk (Python packages plus the
model). No GPU. The service idles at about 40 MB of RAM.

---

## 11. Build order

| Step | Work | Done when |
| --- | --- | --- |
| A | Detector + API | `/classify` answers in under 500 ms (done) |
| B | Extension | A test image blurs on a real page (needs your check in the browser) |
| C | Always on | Watchdog plus logon task (done) |
| D | Text signal | Site names and hashtags add to the score |
| E | Report history | User can see and correct a verdict |
| F | One `.exe` | User installs no Python |
| G | Service plus policy | User cannot turn it off without the password |
| H | DNS filter | Phone and other devices are covered |

---

## 12. Main risks

| Risk | Effect | Answer |
| --- | --- | --- |
| Model misses soft porn | The main goal is not met | Test set, text signal, second pass, bigger model |
| False alarms on normal photos | User turns the tool off | Click to reveal, sensitivity level, report button |
| Bypass is easy | Protection is optional in practice | Service, policy, password, separate account |
| CPU cost on heavy pages | Slow browsing | Viewport only, caps, caches |
| Extension break after a Chrome update | No page scanning | Pin the version, test after each update |
