# Third-party notices for PornGuard AI

This file lists every third-party component actually shipped in the PornGuard AI
extension package, with source, version, licence and redistribution duty.
Licence texts that must be preserved verbatim are stored under
`extension/third_party_licenses/` and `extension/vendor/public_suffix_list/`.

## 1. Project licence

PornGuard AI source code is licensed under the GNU Affero General Public
License v3.0 (AGPL-3.0). See the repository `LICENSE` file. Keep the source
available under AGPL-3.0 to recipients.

## 2. Shipped components

### 2.1 NudeNet 320n model — `models/nudenet-320n.onnx`

- Component: NudeNet 320n object detector (sexual-content detector).
- Exact file: `models/nudenet-320n.onnx`
- Size: 12,150,158 bytes
- SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Upstream repository: https://github.com/notAI-tech/NudeNet
- Upstream release: `v3.4-weights`, file `320n.onnx`
- Upstream PyPI: `nudenet` 3.4.2
- Model metadata: `author: Ultralytics`, `license: AGPL-3.0 License`; README
  states 320n is based on Ultralytics YOLOv8n.
- Licence status: **UNRESOLVED / BLOCKED / NOT CLEARED FOR PUBLIC REDISTRIBUTION.**
  - Repository licence file: AGPL-3.0.
  - PyPI wheel `dist-info/LICENSE`: AGPL-3.0.
  - ONNX model metadata: AGPL-3.0.
  - Only PyPI project metadata and `setup.py` say MIT; a maintainer comment in
    upstream issue #177 (2026-01-07) states YOLOv8 requires AGPL and that the
    MIT label came from the older RetinaNet model.
  - Clarification issues #198, #200 and #204 have no replies as of 2026-12-16.
- Conclusion: the PyPI MIT metadata does not reliably cover this model file.
  The repository and model metadata point to AGPL-3.0. The model may also be
  subject to Ultralytics YOLOv8 terms.
- Handling: extension source is published under AGPL-3.0, consistent with the
  repository and model metadata. Written rights-holder clarification and
  qualified legal review are required before any public distribution of a
  package containing this model. This build is for the owner's personal testing
  only; do not publicly redistribute it.
- Modified: No (byte-identical to the upstream release file).

### 2.2 ONNX Runtime Web — `vendor/ort/*`

- Component: ONNX Runtime Web (WASM build), used to run the model on device.
- Version: 1.31.1 (pinned in `build.py` as `ORT_VERSION`).
- Source: https://github.com/microsoft/onnxruntime
- Package: https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/
- Files shipped:
  - `vendor/ort/ort.wasm.min.mjs` (SHA-256 `c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234`)
  - `vendor/ort/ort-wasm-simd-threaded.mjs` (SHA-256 `30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3`)
  - `vendor/ort/ort-wasm-simd-threaded.wasm` (SHA-256 `4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d`)
- Licence: MIT (Microsoft Corporation).
- Licence text: `extension/third_party_licenses/onnxruntime-LICENSE.txt`.
- Third-party notices bundled inside ORT: `extension/third_party_licenses/onnxruntime-ThirdPartyNotices.txt`
  (covers Emscripten, musl and other components compiled into the WASM).
- Modified: No (unmodified upstream files).
- Redistribution duty: retain the MIT copyright notice and permission notice.

### 2.3 Emscripten and musl (inside the ORT WASM)

- Component: Emscripten runtime and musl libc, compiled into `ort-wasm-simd-threaded.wasm`.
- Source: https://github.com/emscripten-core/emscripten ; https://musl.libc.org
- Licence: Emscripten (MIT/University of Illinois/NCSA-style) and musl (MIT).
- Licence texts: `extension/third_party_licenses/emscripten-LICENSE.txt`,
  `extension/third_party_licenses/musl-COPYRIGHT.txt`.
- Redistribution duty: retain the copyright and permission notices. They are
  preserved via the ORT third-party notices file above.

### 2.4 ONNX (model format reference)

- Component: ONNX (Open Neural Network Exchange) — format only, no ONNX
  library is shipped; the model is read by ONNX Runtime Web.
- Source: https://github.com/onnx/onnx
- Licence: Apache License 2.0.
- Licence text: `extension/third_party_licenses/onnx-LICENSE.txt`.
- Modified: n/a (format specification, not redistributed as code).

### 2.5 Public Suffix List — `psl_data.js`

- Component: derived from a pinned snapshot of the Public Suffix List.
- Source repository: https://github.com/publicsuffix/list
- Pinned commit: `d55ac0cfb7319178f9a0fa26a12a5d259a553226`
- Snapshot SHA-256: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`
- Licence: Mozilla Public License 2.0 (MPL-2.0).
- Vendored snapshot and licence text: `extension/vendor/public_suffix_list/LICENSE`.
- Modified: Yes (compiled into `psl_data.js` for runtime use).
- Redistribution duty: keep the MPL-2.0 notice with the data. The MPL-2.0 applies
  to the Public Suffix List data and to `psl_data.js`.

### 2.6 StevenBlack/hosts (porn-only) — part of `rules/adult.json`

- Component: adult domain list (merged).
- Source: https://github.com/StevenBlack/hosts → `alternates/porn-only/hosts`
- Licence: MIT for the project; merged sources keep their own free licences
  (MIT, CC BY 3.0 and similar).
- Licence text: `extension/third_party_licenses/StevenBlack-hosts-license.txt`.
- Modified: Yes (merged and deduplicated).
- Redistribution duty: keep this credit and the credits in the upstream file
  header.

### 2.7 oisd nsfw — part of `rules/adult.json`

- Component: adult domain list (merged).
- Source: https://nsfw.oisd.nl/domainswild, project https://oisd.nl
- Licence: GPL-3.0 (https://github.com/sjhgvr/oisd/blob/main/LICENSE).
- Licence text: `extension/third_party_licenses/oisd-LICENSE.txt`.
- Modified: Yes (merged and deduplicated).
- Redistribution duty: a GPL-3.0 work may join an AGPL-3.0 work; the result
  stays under AGPL-3.0. Source is public, so this duty is met. No payment is due.

### 2.8 Curated block list — `blocklist.txt`

- Component: 150 adult domains written for this project.
- Licence: AGPL-3.0 (same as the project). The list is facts about sites, so
  it is not creative work.
- Modified: n/a (original work).

### 2.9 Icons

- Component: extension icons (`icons/icon16.png`, `icon32.png`, `icon48.png`,
  `icon128.png`).
- Source: `assets/logo.png`, made for this project.
- Licence: AGPL-3.0 (same as the project).

### 2.10 Fonts and colours

- No font file ships. The pages use the fonts already installed in the browser.
- No third-party icon font or image library is bundled.

### 2.11 Browser platform APIs

- Chrome/Edge extension APIs (`chrome.*`) are provided by the host browser and
  are not redistributed. No polyfill or third-party extension library is bundled.

## 3. Development-only / not shipped

- `tools/*` test scripts and Python helpers are development-only and are not
  included in the distributable ZIP.
- `dev/model-free/` is a separate model-free development build; it carries its
  own `THIRD_PARTY_NOTICES.md` (see `DEV_NOTICES` in `build.py`).

## 4. Unresolved licensing questions

1. **NudeNet model weights and training data** — UNRESOLVED. See section 2.1.
   Public redistribution of any package containing `nudenet-320n.onnx` remains
   blocked pending written rights-holder clarification and legal review.
2. **StevenBlack merged sources** — individual upstream sources merged into the
   porn-only hosts file may carry their own licences (MIT, CC BY 3.0 and
   similar). The upstream file header credits are preserved in `rules/adult.json`
   provenance where present; verify headers are intact in the shipped file.
3. **oisd licence text completeness** — the downloaded text is the oisd
   repository LICENSE; confirm it matches the exact upstream commit used to
   generate the list.

## 5. Component inventory (summary table)

| Component | Version | Licence (SPDX) | Shipped path | Licence text |
|---|---|---|---|---|
| PornGuard AI source | V031 | AGPL-3.0 | whole package | `LICENSE` |
| NudeNet 320n | v3.4-weights (320n.onnx) | UNRESOLVED | `models/nudenet-320n.onnx` | none (blocked) |
| ONNX Runtime Web | 1.31.1 | MIT | `vendor/ort/*` | `third_party_licenses/onnxruntime-LICENSE.txt` |
| Emscripten (in ORT WASM) | (bundled) | MIT/NCSA-style | `vendor/ort/*.wasm` | `third_party_licenses/emscripten-LICENSE.txt` |
| musl (in ORT WASM) | (bundled) | MIT | `vendor/ort/*.wasm` | `third_party_licenses/musl-COPYRIGHT.txt` |
| ONNX (format) | n/a | Apache-2.0 | not shipped (format only) | `third_party_licenses/onnx-LICENSE.txt` |
| Public Suffix List | commit d55ac0cf | MPL-2.0 | `psl_data.js` | `vendor/public_suffix_list/LICENSE` |
| StevenBlack/hosts porn-only | merged | MIT (+ upstream) | `rules/adult.json` | `third_party_licenses/StevenBlack-hosts-license.txt` |
| oisd nsfw | merged | GPL-3.0 | `rules/adult.json` | `third_party_licenses/oisd-LICENSE.txt` |
| Curated block list | project | AGPL-3.0 | `blocklist.txt` | `LICENSE` |
| Icons | project | AGPL-3.0 | `icons/*` | `LICENSE` |
| Fonts | system | n/a (not shipped) | none | n/a |
