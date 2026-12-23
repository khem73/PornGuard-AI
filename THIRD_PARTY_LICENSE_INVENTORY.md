# Third-Party Licence Inventory — PornGuard AI

Audit date: 20 December 2026

Branch: `feature/licensing-clearance-strike`

This is an engineering evidence record, not legal advice. It is based on the
repository state at starting SHA `78021db9391a9b6186b968f19d2f49793ad784c6`.

## 1. Project source

| Component | Version / identity | Source URL | Licence | Copyright owner | Distribution method | Required notices | Source-disclosure obligation | Commercial-use status | Unresolved rights |
|---|---|---|---|---|---|---|---|---|---|
| PornGuard AI source code | repository at starting SHA | https://github.com/khem73/PornGuard-AI | AGPL-3.0 | Not documented in repository | Public Git repository | `LICENSE`, copyright line | Publish corresponding source for distributed builds | Permitted under AGPL-3.0 | Copyright holder and ownership chain not documented |
| Browser extension package | manifest `0.14.1` in repo | repository | AGPL-3.0 | Not documented | Unpacked extension and ZIPs | `LICENSE`, `NOTICE.md`, `THIRD_PARTY_NOTICES.md` | Corresponding source for distributed object code | Permitted under AGPL-3.0 | Exact build commit not published as a stable tag |
| Build scripts | `build.py`, helper scripts | repository | AGPL-3.0 project code | Not documented | Repository and build environment | Licence text and notices | Publish scripts used for distributed builds | Permitted under AGPL-3.0 | Hash enforcement incomplete for some assets |
| Distribution ZIPs | private owner preview only | local build output | Mixed | Mixed | Private owner preview only | Licence and third-party notices | Publish exact source for any public object-code distribution | No public distribution cleared | All model-containing ZIPs are blocked |

## 2. AI model candidates

| Component | Version / identity | Source URL | Licence | Copyright owner | Distribution method | Required notices | Source-disclosure obligation | Commercial-use status | Unresolved rights |
|---|---|---|---|---|---|---|---|---|---|
| NudeNet 320n | `v3.4-weights`, `320n.onnx` | https://github.com/notAI-tech/NudeNet | UNRESOLVED; repository and model metadata say AGPL-3.0, PyPI metadata says MIT | notAI-tech / Ultralytics metadata | Private owner preview only | None cleared for public use | If AGPL applies, full corresponding source is required | UNKNOWN; Ultralytics may require Enterprise | Formal grant, PyPI conflict, training data, C3P risk |
| NotSoSafety vision nano | `v0.10-preview`, revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` | https://huggingface.co/NotSoCompany/notsosafety-vision-nano | Apache-2.0 published | NotSoCompany | Not yet distributed by PornGuard AI | Apache-2.0 `LICENSE`, `NOTICE`, `CREDITS.jsonl.gz` | Apache-2.0 is not copyleft | Publisher states free commercial use | Training-data rights not independently established |
| Desert Ant Moderator | terms dated 15 December 2026 | https://license.desertant.com/terms | Source-available terms plus SDK licence | Desert Ant Labs B.V. | Not integrated | Attribution credit and file notices | SDK and model files remain under vendor terms | Free tier, then paid | MV3, API key, privacy and counting questions |

## 3. Runtime and format components

| Component | Version / identity | Source URL | Licence | Copyright owner | Distribution method | Required notices | Source-disclosure obligation | Commercial-use status | Unresolved rights |
|---|---|---|---|---|---|---|---|---|---|
| ONNX Runtime Web | 1.31.1 | https://github.com/microsoft/onnxruntime | MIT | Microsoft Corporation | Shipped in model-backed builds | MIT copyright and permission notice | None beyond notice retention | Permitted | No unresolved rights identified |
| Emscripten | bundled in ORT WASM | https://github.com/emscripten-core/emscripten | MIT / NCSA-style | contributors | Compiled into WASM | Emscripten licence text | None beyond notice retention | Permitted | Exact bundled revision not pinned |
| musl libc | bundled in ORT WASM | https://musl.libc.org | MIT | contributors | Compiled into WASM | musl copyright text | None beyond notice retention | Permitted | Exact bundled revision not pinned |
| ONNX format | format only | https://github.com/onnx/onnx | Apache-2.0 | ONNX contributors | Not shipped as code | Apache-2.0 notice if code is shipped | Applies only if ONNX code is redistributed | Permitted | No code is shipped |

## 4. Lists, data and assets

| Component | Version / identity | Source URL | Licence | Copyright owner | Distribution method | Required notices | Source-disclosure obligation | Commercial-use status | Unresolved rights |
|---|---|---|---|---|---|---|---|---|---|
| Public Suffix List | commit `d55ac0cfb7319178f9a0fa26a12a5d259a553226` | https://github.com/publicsuffix/list | MPL-2.0 | Mozilla contributors | Shipped as `psl_data.js` | MPL-2.0 notice with data | MPL-2.0 file-level copyleft for modified files | Permitted | Snapshot and revision are pinned |
| StevenBlack/hosts porn-only | merged | https://github.com/StevenBlack/hosts | MIT plus upstream terms | StevenBlack and upstream contributors | Merged into `rules/adult.json` | Keep credit and upstream file header credits | None beyond notice retention | Permitted | Individual upstream sources not fully verified |
| oisd nsfw | merged | https://nsfw.oisd.nl/domainswild | GPL-3.0 | oisd contributors | Merged into `rules/adult.json` | GPL-3.0 notice | Combined work remains under AGPL-3.0 because source is public | Permitted | Exact upstream revision not pinned |
| Curated block list | project list | repository | AGPL-3.0 | project | Shipped as `blocklist.txt` | Project licence | Project source is public | Permitted | No independent unresolved rights |
| Icons | project assets | repository | AGPL-3.0 | project | Shipped PNG files | Project licence | Project source is public | Permitted | No independent unresolved rights |
| Fonts | browser system fonts | not applicable | not shipped | not applicable | None | None | None | Permitted | None |
| Browser platform APIs | Chrome/Edge extension APIs | host browser | not redistributed | browser vendors | Runtime dependency | None | None | Permitted | None |

## 5. Notices and attribution files

| File | Status | Purpose |
|---|---|---|
| `LICENSE` | AGPL-3.0 text present | Project licence |
| `NOTICE.md` | Present | Third-party material notes |
| `extension/THIRD_PARTY_NOTICES.md` | Present | Shipped component inventory |
| `extension/third_party_licenses/onnxruntime-LICENSE.txt` | Present | ONNX Runtime MIT notice |
| `extension/third_party_licenses/onnxruntime-ThirdPartyNotices.txt` | Present | Emscripten, musl and other ORT notices |
| `extension/third_party_licenses/emscripten-LICENSE.txt` | Present | Emscripten notice |
| `extension/third_party_licenses/musl-COPYRIGHT.txt` | Present | musl notice |
| `extension/third_party_licenses/onnx-LICENSE.txt` | Present | ONNX Apache-2.0 notice |
| `extension/vendor/public_suffix_list/LICENSE` | Present | MPL-2.0 notice |
| `extension/third_party_licenses/StevenBlack-hosts-license.txt` | Present | StevenBlack notice |
| `extension/third_party_licenses/oisd-LICENSE.txt` | Present | oisd notice |

## 6. Project-level gaps

1. No project-specific copyright holder or year was found.
2. No contractor, assignment, CLA or work-for-hire record was found.
3. The exact build commit is not published as a stable tag.
4. Production build hash enforcement is incomplete.
5. StevenBlack and oisd upstream revisions are not fully pinned.
6. The extension UI has no visible source-offer or licence link.
7. The project's AGPL-3.0 declaration does not by itself clear third-party
   component rights.

---

## 7. Closure-phase third-party licence inventory — exact ZIP (23 December 2026)

Exact package inspected: `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`, SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, 89 files. Full file-by-file hashes: `legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`.

| Component | Version / identity | Licence | Licence text / notice in ZIP | Closure status |
|---|---|---|---|---|
| PornGuard AI source | extension v0.14.2 | AGPL-3.0 | `LICENSE` `0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0` | CONDITIONAL — source offer + modification notice (LB-05, LB-06) |
| NotSoSafety vision nano | v0.10-preview; rev `2b91a4a7...`; model `28618498...` | Apache-2.0 | `third_party_licenses/notsosafety/{LICENSE ae9a9240..., NOTICE 16863a9c..., CREDITS 0bcfa6cd...}`; official byte matches | Permission `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`; packaging RESOLVED; training data UNRESOLVED |
| ONNX Runtime Web | 1.31.1 | MIT | `onnxruntime-LICENSE.txt` `2f07c727...`, `onnxruntime-ThirdPartyNotices.txt` `143764b9...`; asset hashes match pins | RESOLVED (LB-18) |
| Emscripten | bundled in ORT WASM | MIT/NCSA-style | `emscripten-LICENSE.txt` `620a7808...` | Notice present; exact revision unversioned |
| musl | bundled in ORT WASM | MIT | `musl-COPYRIGHT.txt` `b870108e...` | Notice present; exact revision unversioned |
| ONNX format | reference only | Apache-2.0 | `onnx-LICENSE.txt` `cfc7749b...` | No ONNX library code shipped |
| Public Suffix List | commit `d55ac0cf...` | MPL-2.0 | `vendor/public_suffix_list/LICENSE` `66a3107d...`; `psl_data.js` present | Present; MPL notice retained |
| StevenBlack/hosts porn-only | commit `8f043bbc...`; snapshot `87111b33...` | MIT; six inputs 4 MIT + 2 CC BY 4.0 | `StevenBlack-hosts-license.txt` `8fea4b3d...` matches upstream byte-for-byte | CONDITIONAL — add six-input attribution table to packaged notices (LB-04) |
| OISD nsfw | snapshot `202612211655`; snapshot `c2feab31...` | GPL-3.0 | `oisd-LICENSE.txt` `3972dc97...` | CONDITIONAL — AGPLv3 §13/FSF primary compatibility evidence; retain notices + source or exclude OISD (LB-03) |
| Curated blocklist | `blocklist.txt` 151 domains; `b3737119...` | Project (AGPL-3.0) | Delivered separately from imported `rules/adult.json` (539,312 domains) | Separation verified |
| Icons (package) | 4 PNGs | Project package assets | `icons/icon{16,32,48,128}.png` hashes recorded | CONDITIONAL — historical/store artwork not cleared (LB-16) |
| NudeNet 320n | excluded | AGPL-3.0 per metadata, blocked | Not in ZIP; `models/` has only `notsosafety-nano.onnx` | Excluded |
| Owen image-safety XS | excluded | unknown, blocked | No model weights in ZIP | Excluded |
| Dev Python deps (`requirements.txt`) | flask/pillow/requests/numpy | not shipped in extension ZIP | Not present in ZIP | Out of package scope |

Legal flags unchanged: `training_data_cleared=false`, `training_data_review_status=not_independently_audited`, `public_distribution_authorized=false`.