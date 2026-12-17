# v0.15 Third-Party Dependency and Notice Record

Date: 17 December 2026
Status: **record only. No dependency was added, downloaded or purchased in this
phase. No licence request was sent.**

This is an engineering record, not legal advice. It follows the earlier audit
in `V015_ZERO_COST_LICENSING_AUDIT.md` and does not replace it.

## 1. New third-party components in this phase

**None.** The new code is our own work under the project licence (GNU
AGPL-3.0): `domains.js`, `keywords.js`, `ai_config.js`, `model_nudenet.js`,
the changed extension modules and the test tools. No new library, model,
dataset, font, API or paid service was introduced.

## 2. Components in the default build (`extension/`)

| Component | Version / identity | Licence | Role | Notice duty | Status |
| --- | --- | --- | --- | --- | --- |
| PornGuard AI code and icons | This repository, v0.14.1 working tree | AGPL-3.0 (`LICENSE`) | Extension code | Keep source available under AGPL-3.0 to recipients | VERIFIED |
| ONNX Runtime Web `vendor/ort/` | 1.31.1, pinned in `build.py`; files `ort.wasm.min.mjs`, `ort-wasm-simd-threaded.mjs`, `ort-wasm-simd-threaded.wasm` | MIT (microsoft/onnxruntime) | Runs the ONNX model | Copyright and licence notice must travel with copies; the v0.14.1 ZIP does not contain it | PARTIALLY VERIFIED |
| NudeNet 320n model `models/nudenet-320n.onnx` | SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`, 12,150,158 bytes | Repository, wheel licence files and model metadata say AGPL-3.0; PyPI metadata/setup.py says MIT | Frozen v0.14.1 image model | Written rights-holder clarification and qualified legal review missing; do not put the weight in a new public package | **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW** |
| `rules/adult.json` | 501,245 domains in 502 rules, metadata updated 2026-12-11 | StevenBlack/hosts porn-only (MIT with upstream credits) + oisd nsfw (GPL-3.0 data) | Static adult domain ruleset | Keep source credits; GPL-3.0 data combined with AGPL-3.0 stays AGPL-3.0; no fee due | PARTIALLY VERIFIED |
| `blocklist.txt` | 150 domains, built for this project | AGPL-3.0 | Curated adult domains | Source credits in `NOTICE.md` | VERIFIED |
| Public Suffix List snapshot | Commit `d55ac0cf...`, SHA-256 `8fbacf...`, MPL-2.0 | MPL-2.0 | Domain normalization in `domains.js` and `psl_data.js` | Keep MPL-2.0 notice; no dynamic update | VERIFIED |
| `categories.json` | Built for this project | AGPL-3.0 | Domain categories | None extra | VERIFIED |
| Fonts, other JavaScript libraries | None | — | UI uses system fonts and our own modules | None | VERIFIED |

The repository carries `LICENSE` and `NOTICE.md`. The frozen v0.14.1 package
does not contain a third-party notices file; changing it is not allowed in this
phase. Adding a notices file to a future approved release is still an open item.

## 3. Components in the model-free development copy

`python build.py dev` copies the extension without model or runtime files:

| Included | Excluded |
| --- | --- |
| Our own extension code | `models/nudenet-320n.onnx` (NudeNet weight) |
| `blocklist.txt`, `categories.json`, `rules/adult.json`, `blocklist-meta.json` | `vendor/ort/*` (ONNX Runtime Web) |
| `blocklist.txt` and static ruleset data only | `engine.js` (NudeNet output interpretation) and `model_nudenet.js` (NudeNet preprocessing and inference) |
| `offscreen.js` and `offscreen.html` |

The model-free copy still carries the two third-party domain lists (StevenBlack
MIT and oisd GPL-3.0 data). The same attribution duties apply before any wider
distribution. It is a local unpacked development copy, makes no ZIP, removes
the `offscreen` permission, and is not a public release or a redistribution
approval for any model.

## 4. Development and test-only components

These are not in the shipped extension package. Versions observed with
`python -m pip show` on this machine are shown; `requirements.txt` declares
lower bounds for the desktop tools only.

| Component | Declared in `requirements.txt` | Version observed | Licence | Use | Status |
| --- | --- | --- | --- | --- | --- |
| Python | — | 3.12.10 | PSF licence | Runtime and tools | VERIFIED |
| Bun | — | 1.4.2 | MIT | JavaScript test runner | VERIFIED |
| `nudenet` | `>=3.4` | 3.4.2 | Repository/wheel files say AGPL-3.0; PyPI metadata says MIT | Desktop detector and parity tools only | Licence conflict noted; PARTIALLY VERIFIED |
| `numpy` | `>=1.26` | 2.5.5 | BSD-3-Clause | Tests and tools | VERIFIED |
| `pillow` | `>=10.0` | 13.0.0 | HPND (permissive) | Tests and tools | VERIFIED |
| `flask` | `>=3.0` | 3.1.3 | BSD-3-Clause | Desktop server only | VERIFIED |
| `requests` | `>=2.31` | 2.34.2 | Apache-2.0 | Desktop server and watchdog only | VERIFIED |
| `onnxruntime` | not listed in `requirements.txt` | 1.32.0 | MIT | Research and parity tests | VERIFIED for observed install; packaging note open |
| `opencv-python` | not listed in `requirements.txt` | not found by pip on this machine | Apache-2.0 (OpenCV), MIT wrapper per earlier audit | Some parity and evaluation tools | NOT VERIFIED in this environment |
| `websockets` | not listed in `requirements.txt` | 17.4 | BSD-3-Clause | Browser test tools | VERIFIED for observed install; packaging note open |
| Edge (Chromium) | — | available; version string not reported by the test run | Proprietary browser used for testing | Browser tests | PARTIALLY VERIFIED |

No paid API, cloud inference, analytics SDK, subscription or paid hosting is
used. Hosting and remote list URL are not set up; the remote list URL default
is empty.

## 5. Model candidates kept out of distribution

| Candidate | Status | Distribution rule |
| --- | --- | --- |
| NudeNet 320n | UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW | Keep the frozen v0.14.1 files unchanged. Do not distribute its weights in a new public package until rights are established. |
| Owen XS | `LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION`; training-data provenance unresolved | Research only. No integration, no bundled weight, no provider entry in production. Requests stay **DRAFT / NOT SENT**. |
| Another permissively licensed model | Fallback path only, NOT TESTED | Do not download or add without approval and licence review. |

## 6. Required notices and open items

1. Keep `LICENSE` and `NOTICE.md` with the source. The project remains
   AGPL-3.0.
2. A `THIRD_PARTY_NOTICES.md` file now ships in `extension/` for the
   model-free development build and any future package. It records AGPL-3.0,
   the MPL-2.0 Public Suffix List, StevenBlack/oisd credits and the unresolved
   NudeNet status. **Done for model-free build; full model-containing build
   still needs its own notice review.**
3. Record `onnxruntime`, `opencv-python` and `websockets` in test setup notes
   before a future release. **Not done in this phase.**
4. Do not send licensing requests, sign agreements, make purchases or claim
   redistribution permission. No request was sent in this phase.

## 7. What remains uncertain

- The exact NudeNet weight licence and training-data rights.
- Owen XS weight/training-data rights and whether its weights are ever cleared
  for redistribution.
- Whether a future public package will include advertising or hosted updates;
  both need their own review before launch.
- Exact installed versions on other machines and the presence of
  `opencv-python` there.
