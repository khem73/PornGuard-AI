# Third-party notices for PornGuard AI

This inventory describes third-party material intended to ship in the
model-backed review candidate. The actual ZIP must be inspected before every
distribution. Licence texts must remain with their corresponding components.

## 1. Project licence

PornGuard AI source code is licensed under GNU AGPL-3.0. See the repository
LICENSE. The exact corresponding-source, modification-notice and
redistribution obligations must be reviewed for the actual package and
distribution method before any public distribution.

## 2. Model-backed candidate components

### 2.1 NotSoSafety vision nano — models/notsosafety-nano.onnx

- Release: v0.10-preview; training run: s1-v5.1-nano.
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx.
- Size: 19,870,256 bytes.
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- Upstream: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
- Publisher-declared licence: Apache-2.0.
- Written publisher clarification dated 2026-12-22 (Dan Soul, official
  Hugging Face discussion comment):
  https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
  confirms that v0.10-preview ONNX exports may be bundled in a publicly
  distributed browser extension, including a paid extension, without
  royalties or separate approval. The reply explicitly confirms that the
  same terms apply to the FP32 artifact listed above.
- Publisher packaging instructions: include the full pinned LICENSE and
  matching NOTICE. The publisher says CREDITS.jsonl.gz is not required when
  redistributing only the model and suggests linking to the pinned release
  files. The candidate build verifies the upstream archive hash but omits the
  archive itself from the distributable. Its provenance record marks it as
  excluded. Other bundled libraries retain their own licences.
- Scope limit: the model licence does not grant rights to underlying training
  images. The publisher cannot guarantee clearance of third-party rights for
  every use. This project has not independently audited every upstream
  training-data right; see LB-02.

### 2.2 ONNX Runtime Web — vendor/ort/*

- Component: ONNX Runtime Web WASM runtime.
- Version: 1.31.1 (pinned in build.py).
- Source: https://github.com/microsoft/onnxruntime
- Package source: https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/
- Shipped files and current recorded hashes:
  - ort.wasm.min.mjs: SHA-256
    c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234
  - ort-wasm-simd-threaded.mjs: SHA-256
    30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3
  - ort-wasm-simd-threaded.wasm: SHA-256
    4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d
- Licence recorded: MIT.
- Licence text: third_party_licenses/onnxruntime-LICENSE.txt.
- Bundled notices: third_party_licenses/onnxruntime-ThirdPartyNotices.txt.
- Preserve the upstream licence and bundled notices. Re-verify exact files
  and hashes from the final staged build.

### 2.3 Emscripten and musl

These are identified in the ONNX Runtime Web bundled third-party notices.
Retain the applicable notices and verify them against the exact runtime
artifacts shipped.

### 2.4 ONNX format reference

The project uses the ONNX file format; this does not by itself mean that the
ONNX library is shipped. If any ONNX library code is later added, inventory it
separately. The current notice text is stored as
third_party_licenses/onnx-LICENSE.txt.

### 2.5 Public Suffix List

- Source: https://github.com/publicsuffix/list
- Pinned snapshot commit: d55ac0cfb7319178f9a0fa26a12a5d259a553226.
- Recorded snapshot SHA-256:
  8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2.
- Licence: MPL-2.0.
- Licence text: vendor/public_suffix_list/LICENSE.
- The generated psl_data.js must remain associated with the required MPL-2.0
  notice. Verify the exact source snapshot and generated data.

### 2.6 StevenBlack/hosts domain data

- Source: https://github.com/StevenBlack/hosts, porn-only list.
- Recorded project licence: MIT; merged data may retain upstream source terms.
- Licence text: third_party_licenses/StevenBlack-hosts-license.txt.
- Verify the exact upstream revision and preserve all applicable source
  headers/attribution in the generated domain data.

#### 2.6.1 Six upstream inputs merged by StevenBlack/hosts (pinned revision)

All six inputs below are recorded in the pinned upstream revision
`8f043bbc6051809afd4507ccf145aa1e04a56695` of StevenBlack/hosts
(alternates/porn-only). Each row is verified against the upstream
`extensions/porn/<source>/update.json` file at that revision (and, for
BigDargon, `extensions/porn/bigdargon/update.json`). The upstream
`license.txt` at that revision has SHA-256
`8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5`
and is byte-identical to the packaged
`third_party_licenses/StevenBlack-hosts-license.txt`.

| # | Creator / contributor (upstream) | Upstream source name | Exact source URL (raw hosts) | Licence | Required attribution / notice |
|---|---|---|---|---|---|
| 1 | BigDargon (bigdargon) | BigDargon's adult domain blocking hosts file | https://raw.githubusercontent.com/bigdargon/hostsVN/master/extensions/adult/hosts-VN | MIT | Retain copyright notice and permission notice; credit BigDargon/hostsVN (https://github.com/bigdargon/hostsVN/). |
| 2 | brijrajparmar27 | brijrajparmar27 - pornography | https://raw.githubusercontent.com/brijrajparmar27/host-sources/master/Porn/hosts | CC BY 4.0 | Credit brijrajparmar27 (https://github.com/brijrajparmar27/host-sources); link to CC BY 4.0; indicate changes made. |
| 3 | Clefspeare13 | pornhosts -- a consolidated anti porn hosts file | https://raw.githubusercontent.com/StevenBlack/hosts/master/extensions/porn/clefspeare13/hosts | MIT | Retain copyright notice and permission notice; credit Clefspeare13/pornhosts (https://github.com/Clefspeare13/pornhosts). |
| 4 | Sinfonietta | Sinfonietta's porn blocking hosts file | https://raw.githubusercontent.com/Sinfonietta/hostfiles/master/pornography-hosts | MIT | Retain copyright notice and permission notice; credit Sinfonietta/hostfiles (https://github.com/Sinfonietta/hostfiles). |
| 5 | Sinfonietta | Sinfonietta's snuff-site blocking hosts file | https://raw.githubusercontent.com/Sinfonietta/hostfiles/master/snuff-hosts | MIT | Retain copyright notice and permission notice; credit Sinfonietta/hostfiles (https://github.com/Sinfonietta/hostfiles). |
| 6 | tiuxo | Tiuxo hostlist - pornography | https://raw.githubusercontent.com/tiuxo/hosts/master/porn | CC BY 4.0 | Credit tiuxo (https://github.com/tiuxo/hosts); link to CC BY 4.0; indicate changes made. |

Notes:
- Counts: 4 MIT inputs (BigDargon, Clefspeare13, Sinfonietta x2) and 2 CC BY 4.0
  inputs (brijrajparmar27, tiuxo), as verified by the upstream `readme.md`
  "Sources of hosts data unified in this variant" table and the six
  `update.json` records.
- The packaged `StevenBlack-hosts-license.txt` reproduces the upstream MIT
  licence text byte-for-byte (SHA-256 `8fea4b3d...`). The two CC BY 4.0
  inputs require their own attribution; this notice records them. Full CC BY
  4.0 licence texts for those two inputs are not bundled as separate files;
  attribution is provided here and the upstream licence terms apply.
- The merged output is `extension/rules/adult.json` (539,312 domains, 540
  rules). The curated 151-domain `extension/blocklist.txt` is a separate
  project file and is not merged into `rules/adult.json`.
- Upstream metadata does not independently prove each upstream publisher's
  authority for every entry; this remains a residual uncertainty (LB-04).

### 2.7 oisd domain data

- Source: https://nsfw.oisd.nl/domainswild
- Recorded project licence: GPL-3.0.
- Licence text: third_party_licenses/oisd-LICENSE.txt.
- Verify the exact source snapshot and licence text used to generate the
  packaged list. Do not rely on an unrelated current upstream version.

### 2.8 Project assets

Project icons and original files are identified as project-created. Confirm
the creator and rights for every image, logo, font or other asset before
distribution. Do not bundle assets from unknown sources.

## 3. Model-free candidate

The model-free beta candidate contains no AI model weights and no ONNX Runtime
inference files. It must include only notices for the components actually
present in that package. The model's Apache notice files should not be
represented as shipped by a model-free ZIP.

## 4. Excluded components

NudeNet 320n is not part of the selected provider or current candidate
packages. It is excluded and must not appear in the final model-backed or
model-free ZIP. No redistribution permission is claimed for it.

## 5. Items requiring final review

1. Independently reconcile every component above against the actual staged
   directory and final ZIP, including transitive runtime components.
2. Verify exact commits, snapshots and notices for the merged domain sources.
3. Review the publisher's disclosed training-data provenance and upstream
   rights with a qualified reviewer.
4. Review the project's AGPL-3.0 obligations for the actual combined extension
   and distribution method.
5. Review contractor/contributor ownership and the rights to every contributed
   asset and source file.

This document is an inventory aid, not a legal opinion or release approval.
The model-backed ZIP generated before completion of these reviews must contain
MODEL_DISTRIBUTION_STATUS.json with public_distribution_authorized set to false.

---

## 6. Sprint 40 reconciliation update (22 December 2026)

- Blocklist sources pinned and verified: StevenBlack/hosts commit 8f043bbc6051809afd4507ccf145aa1e04a56695 (MIT, snapshot SHA-256 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7); OISD snapshot 202612211655 (GPL-3.0, snapshot SHA-256 c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793).
- Combined build: extension/rules/adult.json (SHA-256 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17, 539,312 domains, 540 rules).
- Alternative build (OISD excluded): tools/alt_build_stevenblack_only/adult.json (SHA-256 fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0, 76,702 domains, 77 rules).
- Vendored runtime components: ONNX Runtime Web 1.31.1 (MIT), Emscripten, musl, Public Suffix List (MPL-2.0). Version and checksum pins missing for vendored runtime (P2).
- Full component matrix: legal-review/THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md.
- Source availability plan: legal-review/AGPL_CORRESPONDING_SOURCE_PLAN.md.
- Package profile inventories: legal-review/PACKAGE_PROFILE_LICENCE_INVENTORY.json.
- No component is cleared for distribution by this update. Legal flags unchanged.
