# Legal Blocker Closure Report — PornGuard AI

Date: 23 December 2026  
Phase: focused legal and licensing closure  
Starting remote HEAD observed: `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23`  
Remote branch: `work/sprint32-product-remediation-20261222`  
Worktree: fresh detached worktree `guardian-sprint35-legal-20261223`  
Target package inspected: `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`  
Package SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`  
Package size: 27,432,154 bytes; 89 files

Status: **EVIDENCE-BASED CLOSURE PHASE — NOT A LEGAL OPINION, NOT PUBLIC-DISTRIBUTION AUTHORIZATION.**  
Public distribution remains **NO-GO**.

Legal flags remain:

- `training_data_cleared`: `false`
- `training_data_review_status`: `not_independently_audited`
- `public_distribution_authorized`: `false`

This report records primary evidence, corrected project records, compliance checks, remediation performed, and residual uncertainty. It does not claim legal approval. It does not declare the project publicly cleared because NotSoSafety granted commercial redistribution permission.

---

## 1. NotSoSafety publisher confirmation — corrected project record

### 1.1 Primary evidence verified

The official NotSoSafety Hugging Face discussion was retrieved on 23 December 2026:

- Discussion: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1
- Exact comment: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Comment author: Dan Soul (`@cakedan`), account with `isOrgMember: true` for NotSoCompany
- Comment timestamp in page data: `2026-12-22T12:36:03.000Z`
- Pinned release tree: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5

The comment states, in the publisher's own words:

- "**Yes, you can bundle the Vision Nano v0.10-preview FP16 ONNX file in a publicly distributed browser extension, including a paid one.**"
- "We publish the ONNX exports under the same Apache 2.0 licence as the original weights."
- "We don’t charge royalties, require separate approval or place extra restrictions on using the scores and labels commercially."
- "If you decide to ship FP32 instead, the same terms apply. That file is 19,870,256 bytes and its SHA-256 is `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`."
- For an unchanged copy: include the full `LICENSE` from the pinned release and keep the matching `NOTICE`.
- "`CREDITS.jsonl.gz` lists training data attributions. We don’t require you to bundle that archive when distributing only the model. You can link to the release files so users can find it."

### 1.2 Exact artifact identity

| Field | Value |
|---|---|
| Publisher | NotSoCompany |
| Repository | NotSoCompany/notsosafety-vision-nano |
| Release | v0.10-preview |
| Training run | s1-v5.1-nano |
| Repository revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` |
| Upstream artifact | `onnx/notsosafety-vision-nano.fp32.onnx` |
| Integrated model SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` |
| Integrated model size | 19,870,256 bytes |
| Re-download verification | Official FP32 file fetched from the pinned revision; SHA-256 and size matched on 2026-12-23 |
| Declared licence | Apache-2.0 |

### 1.3 Corrected status

**`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**

Commercial redistribution permission for the exact FP32 model artifact is no longer unresolved or listed as a blocker. LB-01 is corrected from "publisher confirmation pending / scope-limited" to `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`.

This confirmation is specific to the model weights and commercial use of the model outputs. It does not clear the underlying training images, contributor ownership, project-level AGPL obligations, privacy, security, platform eligibility, or public distribution.

---

## 2. Exact model packaging compliance — file-by-file inspection

Full machine-readable 89-file inventory with SHA-256, size, category, repository match, and licence role: `legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`.  
Full human-readable file table: `legal-review/LEGAL_CLOSURE_PACKAGE_FILE_TABLE.md`.

Verification script: `tools/legal_closure_package_audit.py` (evidence-only; does not modify the ZIP or source).

### 2.1 Official release comparison

The official pinned release files were fetched from the exact revision on 23 December 2026 and compared byte-for-byte with the ZIP members:

| Official file | Official SHA-256 | Official size (bytes) | ZIP member | ZIP SHA-256 | Match |
|---|---|---|---|---|---|
| `LICENSE` | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | 11,284 | `third_party_licenses/notsosafety/LICENSE` | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | YES |
| `NOTICE` | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | 602 | `third_party_licenses/notsosafety/NOTICE` | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | YES |
| `CREDITS.jsonl.gz` | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | 2,558,118 | `third_party_licenses/notsosafety/CREDITS.jsonl.gz` | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | YES |
| `onnx/notsosafety-vision-nano.fp32.onnx` | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | 19,870,256 | `models/notsosafety-nano.onnx` | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | YES |

Findings:

- Full model `LICENSE` in the ZIP is byte-identical to the official pinned release.
- Matching `NOTICE` is present in the ZIP, byte-identical to the official pinned release, and unmodified.
- `CREDITS.jsonl.gz` is included in the ZIP and byte-identical to the official pinned release. The pinned release reference is also accessible at the official URL.
- Model SHA-256 and size match the approved artifact and the official upstream LFS object ID. No unexpected model modification occurred.
- The model is not modified, renamed inside the file, quantized, replaced, or otherwise changed. Only the package member path is `models/notsosafety-nano.onnx`.

### 2.2 Licence, notice, runtime and data compliance table

| ZIP path | Size (bytes) | SHA-256 | Required for / comparison | Status |
|---|---:|---|---|---|
| `LICENSE` | 34,523 | `0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0` | Project AGPL-3.0; byte-identical to repo `LICENSE` and `extension/LICENSE` | PRESENT / MATCH |
| `THIRD_PARTY_NOTICES.md` | 7,448 | `d5b98a9f2c910503981ab3aad6b1565db4c1f32503cf373b24f4fa7f1162cb8a` | Third-party inventory; byte-identical to repo source | PRESENT; upstream per-input attribution gap noted in Section 4A |
| `third_party_licenses/notsosafety/LICENSE` | 11,284 | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | Apache-2.0; official release byte match | MATCH |
| `third_party_licenses/notsosafety/NOTICE` | 602 | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | Official NOTICE; byte match | MATCH |
| `third_party_licenses/notsosafety/CREDITS.jsonl.gz` | 2,558,118 | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | Official CREDITS; byte match | MATCH / BUNDLED |
| `third_party_licenses/onnxruntime-LICENSE.txt` | 1,073 | `2f07c72751aed99790b8a4869cf2311df85a860b22ded05fa22803587a48922c` | ONNX Runtime MIT licence | PRESENT |
| `third_party_licenses/onnxruntime-ThirdPartyNotices.txt` | 338,088 | `143764b952fdb1a7c69ce653bfba74a7744d6a8a573bfb73e235fba356c83de3` | ONNX Runtime bundled third-party notices | PRESENT |
| `third_party_licenses/emscripten-LICENSE.txt` | 5,093 | `620a78084fc7ca97c0b5dea9abf891f3ffcadfdbf305276f099c9c4e12fc1d86` | Emscripten notice bundled with ORT | PRESENT |
| `third_party_licenses/musl-COPYRIGHT.txt` | 6,196 | `b870108ec5e7790e9f9919064f1b9421d62d5f9b0e6c230c6adf7ea2da62e97b` | musl notice bundled with ORT | PRESENT |
| `third_party_licenses/onnx-LICENSE.txt` | 11,358 | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` | ONNX format reference notice | PRESENT |
| `third_party_licenses/StevenBlack-hosts-license.txt` | 1,086 | `8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5` | StevenBlack MIT; byte-identical to upstream `license.txt` at pinned revision | MATCH |
| `third_party_licenses/oisd-LICENSE.txt` | 35,149 | `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986` | OISD GPL-3.0 | PRESENT |
| `vendor/public_suffix_list/LICENSE` | 16,727 | `66a3107d5ad6a058aab753eaac2047ccb2ed0e39465dd0fe5844da3e300d5172` | Public Suffix List MPL-2.0 | PRESENT |
| `vendor/ort/ort.wasm.min.mjs` | 53,725 | `c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234` | ORT Web 1.31.1 pinned asset | MATCH TO PIN |
| `vendor/ort/ort-wasm-simd-threaded.mjs` | 24,738 | `30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3` | ORT Web 1.31.1 pinned asset | MATCH TO PIN |
| `vendor/ort/ort-wasm-simd-threaded.wasm` | 14,848,852 | `4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d` | ORT Web 1.31.1 pinned asset | MATCH TO PIN |
| `rules/adult.json` | 10,493,840 | `6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17` | Imported third-party blocklist output | PRESENT / MATCH |
| `blocklist.txt` | 2,740 | `b373711998fc69ee0b397ca446aff8ad0ef167ea970d612650dcd791f8cea20a` | Project curated list (151 domains) | PRESENT / MATCH |
| `models/notsosafety-nano.onnx` | 19,870,256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | Approved model artifact | MATCH |
| `model_provenance.json` | 2,368 | `9c41dc8a70a16541f0b35cd0655a6e9a37b01e64d1e640436343d46c4dac7ae5` | Model provenance and publisher confirmation metadata | PRESENT |
| `DISTRIBUTION_STATUS.json` | 241 | `5efb802210da210e9400b6bdc942d4f8ef2cfda908cb5ea1e275891fa33f1a51` | Build-generated status | `public_distribution_authorized=false` |
| `MODEL_DISTRIBUTION_STATUS.json` | 788 | `a3edc9264ee74d017bffedce94f0a7a12b0e456804df8670b90cb9cc128f014f` | Build-generated model status | `public_distribution_authorized=false` |

### 2.3 Source-tree and package correspondence

- 86 of 89 ZIP members match repository source bytes at starting remote HEAD `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23` (extension files plus root `LICENSE`).
- 1 member (`models/notsosafety-nano.onnx`) is not tracked in Git and matches the official pinned Hugging Face artifact exactly.
- 2 members (`DISTRIBUTION_STATUS.json`, `MODEL_DISTRIBUTION_STATUS.json`) are build-generated status files, not tracked source.
- 0 members have a source mismatch.
- The ZIP contains the extension manifest v0.14.2, MV3, and the relevant licence and notice files.

### 2.4 Packaging compliance conclusion

`RESOLVED` for the exact model packaging checks requested:

- Official LICENSE match: CONFIRMED.
- Matching NOTICE present and unmodified: CONFIRMED.
- CREDITS archive included and official release reference accessible: CONFIRMED.
- ONNX Runtime and bundled dependency notices present: CONFIRMED for presence and hashes; Emscripten/musl exact bundled revisions remain unversioned (see LB-18 notes).
- Model SHA-256 matches approved artifact: CONFIRMED.
- No unexpected model modification: CONFIRMED.

Notice gaps that still limit public distribution are recorded in Section 4: the packaged `THIRD_PARTY_NOTICES.md` does not contain the six-input StevenBlack attribution table, and the package has no AGPL modification notice file.

---

## 3. Training-data provenance — publisher qualification recorded exactly

Primary source: the same official Hugging Face comment recorded in Section 1. The publisher states:

- `CREDITS.jsonl.gz` documents training-data attributions.
- The publisher does not require the archive to be bundled when distributing only the model; it may be linked from the pinned release files.
- "We don’t impose additional training data terms on redistribution of the weights."
- "The model licence doesn’t grant rights to the underlying images."
- "We document our training sources, including artwork used without a licence from the artists. We can’t guarantee clearance of third-party rights for every use."

This qualification is **not** a prohibition on commercial model redistribution. The publisher's separate permission for commercial redistribution of the model weights remains confirmed.

This qualification is **not** a clearance of training images or third-party rights. The project does not claim that every training image is licensed or rights-cleared.

Preserved provenance limitations (from `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`):

- Declared training data: 514,070 images (248,517 synthetic + 265,553 real).
- CREDITS contains 62,391 records (62,376 image + 15 dataset); it is not a complete image-by-image licence audit.
- e621 and Danbooru are declared sources but are absent from CREDITS; publisher states they are not redistributed and are copyrighted art.
- Synthetic-data provenance and licences are not documented in CREDITS.
- CC BY-SA records are present (Wikimedia Commons subset + SOHAS weapons, about 10,715 records); share-alike implication for trained weights is unresolved.
- ISIC dataset record mentions possible CC-BY-NC per image; image records show only CC-BY and CC-0.
- Dataset-level-only sources lack per-image records.
- Whether any training image contains identifiable persons or has consent/release documentation is not recorded.

Status of LB-02: **UNRESOLVED** (publisher qualification recorded; independent training-data rights audit not performed; `training_data_cleared=false`).

---

## 4. Remaining licensing blocker audits

### 4A. StevenBlack/hosts and blocklist sources

**Primary evidence verified**

| Item | Value | Verification |
|---|---|---|
| Repository | StevenBlack/hosts | https://github.com/StevenBlack/hosts |
| Pinned revision | `8f043bbc6051809afd4507ccf145aa1e04a56695` | Pinned commit tree fetched via GitHub API |
| Variant | `alternates/porn-only/hosts` | Blob size 1,961,698 bytes |
| Local snapshot | `third_party_data/stevenblack_hosts_porn-only.txt` | SHA-256 `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7` |
| Acquisition | 2026-12-21T17:18:25Z | Recorded in `tools/blocklist_provenance.json` |
| Parsed domains | 76,838 | Recorded and hash-verified |
| Upstream licence file | `license.txt` at pinned revision | SHA-256 `8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5`; byte-identical to packaged `third_party_licenses/StevenBlack-hosts-license.txt` |
| Variant readme | `alternates/porn-only/readme.md` at pinned revision | SHA-256 `fe06bf3cf2d04b6651c19db79fb108c0f4177ffebfa1022375b5cc019043d707`; lists the six inputs and declared licences |

**Pinned upstream inputs verified from pinned `update.json` records and variant readme**

| ID | Upstream metadata path | Declared licence | Attribution expectation |
|---|---|---|---|
| SB-P01 | `extensions/porn/bigdargon/update.json` | MIT | Retain MIT notice and source attribution; metadata says derived from hostsVN |
| SB-P02 | `extensions/porn/brijrajparmar27/update.json` | CC BY 4.0 | Creator/source/link/licence attribution |
| SB-P03 | `extensions/porn/clefspeare13/update.json` | MIT | Retain MIT notice and source attribution |
| SB-P04 | `extensions/porn/sinfonietta-snuff/update.json` | MIT | Retain MIT notice and source attribution |
| SB-P05 | `extensions/porn/sinfonietta/update.json` | MIT | Retain MIT notice and source attribution |
| SB-P06 | `extensions/porn/tiuxo/update.json` | CC BY 4.0 | Creator/source/link/licence attribution |

**Licence and redistribution conditions**

- MIT permits use, copy, modify, merge, publish, distribute, sublicense, and sale, provided the copyright notice and permission notice are included in all copies or substantial portions.
- CC BY 4.0 permits redistribution and adaptation, including commercial use, with attribution (creator, source link, licence notice, and indication of changes where applicable).
- The shipped StevenBlack MIT licence text is byte-identical to the upstream `license.txt` at the pinned revision.
- Upstream metadata is a declaration by the upstream aggregator; it is not independent confirmation of each upstream publisher's authority for every line. That residual authority question is recorded, but no non-commercial, no-derivatives, or unlicensed declaration appears in the six pinned metadata records.

**Attribution gap found in the exact model-backed ZIP**

- The packaged `extension/THIRD_PARTY_NOTICES.md` (7,448 bytes) contains the generic StevenBlack and OISD sections, but it does **not** contain the per-input attribution table for the six pinned upstream inputs (creator, source URL, licence) required for CC BY 4.0 inputs and for source attribution.
- Remediation performed: exact source, revision, metadata, licence hash, and attribution obligations recorded in this report and in `legal-review/STEVENBLACK_UPSTREAM_LICENSE_AUDIT.md` / `STEVENBLACK_ATTRIBUTION_VERIFICATION.md` / `BLOCKLIST_SOURCE_AND_LICENCE_AUDIT.md`.
- Not performed: no modification to the frozen ZIP or runtime; adding the per-input attribution to packaged notices requires a future build and is a prerequisite before public distribution.

**Separation of curated domains from imported third-party lists (verified)**

| List | File in package | Domains | Provenance |
|---|---|---:|---|
| Curated project list | `blocklist.txt` (`extension/blocklist.txt`) | 151 unique domains | Project-maintained; canonical source SHA-256 `b373711998fc69ee0b397ca446aff8ad0ef167ea970d612650dcd791f8cea20a`; additions recorded in `tools/curated_blocklist_provenance.json`; `hotmaals.art` at line 170 |
| Imported third-party lists | `rules/adult.json` | 539,312 unique domains in 540 rules | Merged from pinned StevenBlack (76,838 parsed) and OISD (483,519 parsed), curated domains subtracted, deduplicated, sorted |
| OISD snapshot | `third_party_data/oisd_nsfw_domainswild.txt` | 483,519 parsed | Snapshot version `202612211655`; SHA-256 `c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793`; GPL-3.0 |

- Verified that `hotmaals.art` and other curated domains are **not** in `rules/adult.json`; they are delivered separately in `blocklist.txt` and become runtime dynamic rules via `extension/rules.js`.
- `tools/make_big_list.py` fails closed on snapshot hash mismatch and has no live download.

**Blocker status**

- LB-04 (StevenBlack upstream terms/attribution): **CONDITIONAL** — source, revision, and upstream licence declarations verified from primary pinned records; MIT licence text matches upstream; per-input attribution table missing from the packaged notices and must be added before distribution. Residual upstream-publisher authority for every aggregated entry is a metadata limitation.
- Portion of LB-03 / blocklist licensing related to OISD GPL-3.0: see Section 4B.

### 4B. AGPL and copyleft obligations

**AGPL-covered code or model included in the package**

- The project's own extension source code is licensed AGPL-3.0 by the repository `LICENSE` and packaged `LICENSE` (both hash `0d96a4ff...`, 34,523 bytes). The project owner selected AGPL-3.0 for the project; it is the only AGPL-licensed code in the ZIP.
- No third-party AGPL-covered model or code is included in the exact model-backed ZIP.
  - NudeNet 320n is excluded: no NudeNet model file, weights, or `models/` entry exists; `models/` contains only `notsosafety-nano.onnx`. `model_capabilities.js` contains a blocked metadata descriptor for `nudenet-320n` naming its AGPL-3.0 licence, but no NudeNet code or weights are shipped.
  - Owen image-safety XS is excluded: no Owen model weights are present. Adapter source files (`ai_config_owen_xs.js`, `engine_owen_xs.js`, `model_owen_xs.js`) are project source code and are not an AGPL-licensed dependency; the model itself is not included.
  - All other shipped components are permissive or separately licensed: NotSoSafety Apache-2.0, ONNX Runtime MIT, Emscripten MIT/NCSA-style, musl MIT, Public Suffix List MPL-2.0, StevenBlack data MIT/CC BY 4.0, OISD data GPL-3.0.

**Affected dependencies, files, and obligations**

| Component / files | Licence | Obligation identified | Status in exact ZIP |
|---|---|---|---|
| Project source: all extension `.js`, `.html`, `.css`, `.json`, `.wasm` glue, generated `rules/adult.json`, `psl_data.js` | AGPL-3.0 | Include licence; provide corresponding source; modification notices where applicable | `LICENSE` present; source map built; `MODIFICATIONS.md` absent |
| Model `models/notsosafety-nano.onnx` plus `model_provenance.json` | Apache-2.0 | Apache-2.0 §4: include licence, retain notices, reproduce NOTICE, mark modified files if changed | LICENSE/NOTICE/CREDITS present and exact; model unmodified |
| ONNX Runtime Web files `vendor/ort/*` plus licences | MIT | Retain copyright and permission notice | Licence and third-party notices present; hashes pinned |
| Emscripten / musl notices | MIT/NCSA-style | Retain notices | Licence texts present |
| Public Suffix List `psl_data.js` and `vendor/public_suffix_list/LICENSE` | MPL-2.0 | Notice and file-level copyleft for modified MPL files | LICENSE present; generated data remains associated with notice |
| OISD data merged into `rules/adult.json` and OISD licence | GPL-3.0 | Retain GPL-3.0 notice; comply with AGPL-3.0 combined-work source terms | Licence text present; combined-work analysis recorded below |
| Project curated `blocklist.txt` | AGPL-3.0 (project) | Source available with project | Present in source and ZIP |

**Combined-work primary evidence (recorded, not a legal opinion)**

- Apache Software Foundation: "Apache License v2.0 and GPL Compatibility" — FSF considers Apache-2.0 compatible with GPLv3; "Apache 2 software can therefore be included in GPLv3 projects." https://www.apache.org/licenses/GPL-compatibility.html
- GNU AGPLv3 §13: "you have permission to link or combine any covered work with a work licensed under version 3 of the GNU General Public License into a single combined work, and to convey the resulting work." https://www.gnu.org/licenses/agpl-3.0.en.html
- FSF "The fundamentals of the AGPLv3": GPLv3/AGPLv3 §13 contains explicit permission to link or combine covered works. https://www.fsf.org/bulletin/2021/fall/the-fundamentals-of-the-agplv3
- GNU license list: AGPLv3 and GPLv3 can be combined in separate modules/source files; AGPLv3 terms apply to the combined work. https://www.gnu.org/licenses/license-list.en.html

Recorded conclusion from primary licence texts: no licence incompatibility is identified for combining the Apache-2.0 NotSoSafety model with the AGPL-3.0 project, or the GPL-3.0 OISD data with the AGPL-3.0 project, provided the Apache/GPL notice conditions and AGPL corresponding-source and network-use conditions are met. This is an evidence-based analysis, not an independent legal opinion.

**Compliant solution established (not yet executed because no distribution is authorized)**

1. Keep the exact corresponding source available under AGPL-3.0 with the release: repository at the release commit plus build scripts (`build.py`, `tools/make_big_list.py`, `tools/blocklist_sources*.json`, `tools/curated_blocklist_provenance.json`, `tools/blocklist_provenance.json`), licence and notice files, and mapping for generated files (`rules/adult.json`, `psl_data.js`, status JSON, icons).
2. Include a modification notice file (for example `MODIFICATIONS.md`) stating the generated/transformed files and dates, or otherwise satisfy AGPLv3 §5 notice requirements for modified versions.
3. Publish the corresponding-source archive or a written source offer with the distribution, and keep it available to users interacting with the extension over a network as applicable under AGPLv3 §13.
4. Retain the OISD GPL-3.0 licence and the AGPL-3.0 project licence; if the project prefers not to rely on the combined GPL-3.0/AGPL-3.0 analysis, use the existing StevenBlack-only alternative build (which excludes OISD data) and re-test before distribution.
5. Keep the Apache-2.0 model LICENSE and NOTICE with the model; no model modification has occurred.

The exact verified ZIP's 86 source matches and 2 generated files are mapped in `legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`. The plan was not executed as a public source offer because publication is not authorized.

**Blocker statuses**

- LB-03 (OISD GPL-3.0 compatibility): **CONDITIONAL** — primary licence combination evidence recorded; retain OISD GPL-3.0 notice, comply with AGPL corresponding-source terms, or exclude OISD via the alternative build. The current ZIP still contains OISD data.
- LB-05 (AGPL corresponding-source obligations): **CONDITIONAL** — compliant source-delivery solution and exact package-to-source map prepared; publication of source offer not executed.
- LB-06 (AGPL modification notices): **CONDITIONAL** — exact ZIP lacks `MODIFICATIONS.md`; notice content and placement defined for the next build; not changed in the frozen ZIP.
- LB-07 (combined work Apache-2.0 model + AGPL project): **CONDITIONAL** — Apache/FSF and AGPLv3 §13 primary compatibility evidence recorded; retain notices and source obligations. Exact model packaging checks are resolved.

### 4C. Contributor ownership

Reconciled at starting remote HEAD `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23` (372 commits; 0 merge commits; 0 pull-request records):

| Identity | Role / evidence | Commit count |
|---|---|---:|
| khem73 `<atnkhem73@gmail.com>` | Repository owner / developer; Git author and committer | 364 |
| Freebuff `<dev@freebuff.com>` | Git author and committer; identity behind account NOT VERIFIED | 8 |

AI co-author / generated-with markers at the same HEAD:

| Marker | Count |
|---|---:|
| `Co-Authored-By: Codebuff <noreply@codebuff.com>` | 33 |
| `Co-Authored-By: Freebuff <noreply@freebuff.com>` | 50 |
| `Co-authored-by: Buffy <buffy@freebuff.ai>` | 1 |
| `🤖 Generated with Codebuff` | 33 |
| `🤖 Generated with Freebuff` | 42 |
| Unique AI-marked commits (union, counted once) | 84 |
| AI-marked commits authored by khem73 | 79 |
| AI-marked commits authored by Freebuff dev account | 5 |

- AI-marked commits represent 84 of 372 commits (22.6%) at starting HEAD. Earlier 75-of-229 figures were from an earlier snapshot; the difference is later commits, including evidence commits.
- No commit subject mentions ChatGPT, OpenAI, Copilot, Claude, or GPT at starting HEAD. ChatGPT assistance remains owner-reported only and is not corroborated by Git metadata.
- The eight Freebuff-authored commits (all 2026-12-20): `0ff40e1b...`, `73a0ef6c...`, `76764360...`, `ad6225a9...`, `c13a3e74...`, `c3f337b6...`, `c46f0eff...`, `fd1956bf...`; 62 changed-file entries across extension modules and tools/reports. Extension files touched: `extension/ai_orchestrator.js`, `background.js`, `content.css`, `content.js`, `model_capabilities.js`, `model_consensus.js`, `moderation_policy.js`, `offscreen.js`, `policy.js`, `settings.js`, `temporal_moderation.js`.
- Reconstructed baseline commit `8e3b93315b2acc835de25b8ab791b7709a610150` reconstructs prior state from a release ZIP; it does not prove original authorship of every baseline file.
- No CLAs, contractor agreements, invoices, delivery records, written permissions, or human review records were found in the repository. Absence in the repository is not proof of absence outside it.
- Commit attribution is metadata. It is not proof of line-level authorship, human review, or copyright ownership. No ownership declaration, assignment, or agreement was invented.

Status: contributor inventory **CONFIRMED at commit-metadata level**; contributor ownership/rights **UNRESOLVED** (LB-12, LB-13). The owner is described as a minor in repository documents; confidential guardian/reviewer handling is required and recorded without exposing private records.

### 4D. AI tool provenance

**Freebuff and Codebuff**

- Primary sources recorded in `legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md`: official Freebuff/Codebuff pages, archived Terms of Service, Y Combinator company pages, GitHub organization, and public announcements.
- Freebuff and Codebuff are the same company/codebase renamed: Manicode (2024) → Codebuff (November 2024) → Freebuff (2026). Entity continuity between Codebuff, Inc. and Freebuff, Inc. (Delaware) is supported by official sources but not confirmed by a Delaware registry primary record in this phase.
- Applicable historical Terms during marked commit dates (2026-12-15 to 2026-12-21): version last updated 2026-10-13, effective 2026-11-12 (archived at https://web.archive.org/web/20261114061123/https://freebuff.com/terms-of-service). Current version effective 2026-12-26 was not yet in force during that period.
- Recorded output clause: "you own the output you create using Service, including generated code, text, and assets" — to the extent permitted by applicable law; Freebuff, Inc. does not claim ownership. Freebuff receives a limited licence to process Content as described in its Privacy Policy.
- Recorded eligibility clause: minimum age 18. Repository documents describe the owner as a minor. Eligibility requires confidential parent/guardian and qualified-reviewer assessment. No age misrepresentation or forged records are permitted.
- Recorded repository-contribution clause: if the repository was connected to Freebuff Cloud, contribution terms may apply; whether connected is **NOT VERIFIED**.
- Identity and authorization behind `Freebuff <dev@freebuff.com>` remain **NOT VERIFIED**. Clarification request is a draft and was not sent.

**ChatGPT**

- Primary terms recorded: OpenAI individual Terms of Use effective 2026-01-01; Usage Policies effective 2026-11-20; Sharing and Publication Policy; Visual Capabilities terms.
- Recorded output clause: user owns Output; OpenAI assigns all right, title, and interest, if any, to the extent permitted by applicable law; non-exclusive because other users may receive similar output.
- Recorded Codex warning: Output "may be subject to third party licenses, including open source licenses."
- Git evidence: no commit subject or trailer mentions ChatGPT/OpenAI/Copilot/Claude/GPT at starting HEAD. ChatGPT use is owner-reported only; no prompt logs, account records, plan details, or image-generation history are present in the repository.

**Tool usage versus copyright ownership conclusion**

- Commit trailers and "Generated with" markers are tool acknowledgements. They establish that the tool was named in metadata on those commits. They do not prove which lines were generated, who reviewed them, or who owns copyright.
- Terms output clauses are contractual allocations "to the extent permitted by applicable law". Whether local law recognises copyright in AI-generated material, and whether the clauses are effective for this owner, requires qualified review. No copyright ownership conclusion is claimed here.
- No per-file or per-block provenance exists; exact origin of generated code blocks cannot be reconstructed from Git alone.

Status: tool usage at commit-metadata level **CONFIRMED** for marked Freebuff/Codebuff/Buffy commits; ChatGPT usage **CONDITIONAL** (owner-reported, not Git-corroborated, no account records); copyright ownership conclusions **UNRESOLVED** (LB-08, LB-09, LB-10, LB-11, LB-14, LB-15, LB-17).

---

## 5. Evidence and decision register

| ID | Original issue | Primary evidence | Exact affected files/components | Remediation performed | Remaining uncertainty | Final status |
|---|---|---|---|---|---|---|
| LB-01 | Model commercial redistribution permission | Publisher comment (2026-12-22) at HF discussion `#6b2a6eb37fbb459844516feb`; official release files and model re-fetched 2026-12-23 | `models/notsosafety-nano.onnx`; `third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz}`; `model_provenance.json`; `model_approval.json` | Recorded exact confirmation; corrected status; verified packaging hashes | None for model-weight commercial redistribution permission itself | **PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED** |
| LB-02 | Training-data provenance not audited | Publisher comment (same); `manifests/notsosafety-nano-v5.1.json`; `CREDITS.jsonl.gz` parsed inventory | Model training data; `CREDITS.jsonl.gz` | Recorded publisher qualification verbatim; preserved gaps; did not claim clearance | e621/Danbooru terms; synthetic data; CC BY-SA; ISIC NC; per-image consent; completeness/accuracy | **UNRESOLVED** |
| LB-03 | OISD GPL-3.0 compatibility | https://www.gnu.org/licenses/agpl-3.0.en.html §13; https://www.fsf.org/bulletin/2021/fall/the-fundamentals-of-the-agplv3; https://www.gnu.org/licenses/license-list.en.html; OISD snapshot and licence | `rules/adult.json`; `third_party_licenses/oisd-LICENSE.txt`; `third_party_data/oisd_nsfw_domainswild.txt` | Recorded primary compatibility evidence; documented compliant path (retain notices + AGPL source, or exclude OISD) | Derivative-work scope/attribution sufficiency; current ZIP includes OISD | **CONDITIONAL** |
| LB-04 | StevenBlack upstream contributor terms beyond MIT | StevenBlack repo at `8f043bbc...`: `license.txt`, `alternates/porn-only/readme.md`, six `extensions/porn/*/update.json`; local snapshot hash | `rules/adult.json`; `blocklist.txt`; `third_party_licenses/StevenBlack-hosts-license.txt`; `THIRD_PARTY_NOTICES.md` | Verified exact source/revision/licences; matched MIT licence byte-for-byte; documented six-input attribution obligations | Packaged notices lack per-input attribution table; upstream metadata does not independently prove every entry's authority | **CONDITIONAL** |
| LB-05 | AGPL corresponding-source obligations unverified | Repository source; exact package audit; AGPLv3 §6/§13; `AGPL_CORRESPONDING_SOURCE_PLAN.md` | All project source files; `LICENSE`; build scripts; generated `rules/adult.json` and `psl_data.js`; status JSON | Built exact package-to-source mapping; defined source archive/offer solution | Source offer not published because no distribution authorized | **CONDITIONAL** |
| LB-06 | AGPL modification notices missing | Package inspection: no `MODIFICATIONS.md`; repo build transformations | Generated/transformed files in ZIP and source build scripts | Defined notice content and placement for next build | Frozen ZIP unchanged; notice not yet in package | **CONDITIONAL** |
| LB-07 | Combined work Apache-2.0 model + AGPL project | https://www.apache.org/licenses/GPL-compatibility.html; https://www.gnu.org/licenses/agpl-3.0.en.html §13; Apache LICENSE/NOTICE hashes | `models/notsosafety-nano.onnx`; `LICENSE`; `third_party_licenses/notsosafety/*` | Recorded primary licence compatibility evidence; verified Apache §4 files present | Independent legal opinion not obtained; conditions must be met at release | **CONDITIONAL** |
| LB-08 | Freebuff/Codebuff entity continuity unverified | Official Freebuff/Codebuff pages and archived terms in `AI_TOOL_TERMS_AND_CODE_PROVENANCE.md` | Tool terms record; AI-tool provenance | Reconciled official sources and history | No Delaware registry primary record in this phase | **UNRESOLVED** |
| LB-09 | Freebuff minimum-age compliance (owner described as minor) | Freebuff applicable Terms (18+); repository owner-described status | Account eligibility; ownership review | Preserved confidential flag; no invented eligibility | Requires parent/guardian and qualified reviewer; no personal records published | **UNRESOLVED** |
| LB-10 | Freebuff output-ownership clause under local law | Applicable Freebuff Terms output clause | Project source contributed under Freebuff terms | Distinguished contractual terms from copyright ownership | Local-law effect and AI copyright status unresolved | **UNRESOLVED** |
| LB-11 | Repository connection to Freebuff Cloud unverified | No connection evidence in repository; owner report absent | Repository contribution terms | Recorded as unverified; no assumption | Connection dates/terms acceptance unknown | **UNRESOLVED** |
| LB-12 | Eight Freebuff-authored commits identity/authorization | Git history: 8 commits by `dev@freebuff.com`; clarification draft not sent | 11 extension JS files plus tools/reports (62 changed-file entries) | Reconciled at start HEAD; updated counts; preserved clean-room contingency | Account identity, authorization, rights response absent | **UNRESOLVED** |
| LB-13 | Contractor/CLA/invoice records missing | Repository search found no agreements/invoices/CLAs | Contributor rights across repository | Recorded absence and private-document list | Private records not examined; no ownership invented | **UNRESOLVED** |
| LB-14 | No per-file/per-block AI origin tracking | Commit metadata; `AI_GENERATED_CODE_PROVENANCE_REGISTER.json` | 84 unique AI-marked commits of 372 | Reconciled current commit-level markers | Line/block origin not recoverable; no human review record | **UNRESOLVED** |
| LB-15 | Codex third-party licence warning | OpenAI Codex terms warning; no similarity scan | AI-assisted source files | Recorded warning and no specific infringement finding | No source-level similarity review completed | **UNRESOLVED** |
| LB-16 | Asset provenance (icons/logos) | ZIP icon hashes; `AI_GENERATED_ASSET_REGISTER.json`; `tools/generate_candidate_icons.py` | `icons/icon{16,32,48,128}.png`; historical `assets/*` | Recorded package icon hashes; separated package icons from historical/store artwork | Creation records and store-listing assets not cleared | **CONDITIONAL** |
| LB-17 | AI disclosure obligations | OpenAI Sharing and Publication Policy; tool terms | Release materials/disclosures | Recorded policy terms and evidence gap | Applicability to actual uses/release materials unresolved | **UNRESOLVED** |
| LB-18 | Vendored ONNX Runtime not pinned/checksummed | `build.py` ORT 1.31.1 pins; `tools/onnx_runtime_integrity.json`; ZIP hashes matched | `vendor/ort/*`; licence/notices | Verified all three asset hashes match pins and ZIP | Emscripten/musl exact bundled revisions remain unversioned | **RESOLVED** |
| LB-19 | Privacy policy and store declarations not published/reviewed | `FINAL_PRIVACY_POLICY_DRAFT.md`; Sprint 32.3 diagnostics evidence | Privacy policy, disclosures, permissions | Not changed in this licensing phase; preserved existing evidence | Independent privacy review and approved final policy/contact fields pending; out of scope of this phase | **UNRESOLVED** |
| LB-20 | Public distribution not authorized | `DISTRIBUTION_STATUS.json`, `MODEL_DISTRIBUTION_STATUS.json`, `model_approval.json` | Entire package | Confirmed `public_distribution_authorized=false` in ZIP and records | Remains false until all gates close | **UNRESOLVED** |

### 5.1 Final blocker matrix

| Final status | Blockers |
|---|---|
| **CONFIRMED** (publisher permission; no longer a blocker for that specific question) | LB-01 — `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED` |
| **RESOLVED** (artifact/packaging or technical pin check) | LB-18; exact model packaging compliance checks in Section 2 |
| **CONDITIONAL** | LB-03, LB-04, LB-05, LB-06, LB-07, LB-16 |
| **UNRESOLVED** | LB-02, LB-08, LB-09, LB-10, LB-11, LB-12, LB-13, LB-14, LB-15, LB-17, LB-19, LB-20 |

---

## 6. What still prevents public distribution

Public distribution remains blocked by these items, in precise terms:

1. **Training-data rights uncertainty (LB-02).** The publisher confirms no additional training-data terms on weight redistribution, but states the model licence does not grant rights to underlying images and cannot guarantee third-party clearance. e621/Danbooru terms, synthetic-data provenance, CC BY-SA implications, possible ISIC NC material, and per-image consent are not independently audited. `training_data_cleared=false`.
2. **Packaged blocklist attribution gap (LB-04).** The exact ZIP's `THIRD_PARTY_NOTICES.md` lacks the six-input StevenBlack per-input attribution table for the CC BY 4.0 and MIT inputs. The frozen ZIP must not be altered; a future build must add the attribution.
3. **AGPL corresponding source not published (LB-05).** A compliant source-delivery plan and exact package-to-source map exist, but no public corresponding-source archive or written offer is published with the package. AGPL-3.0 distribution obligations trigger on conveying.
4. **AGPL modification notice missing from package (LB-06).** The exact ZIP has no modification notice describing generated/transformed files.
5. **Combined-work and OISD conditions (LB-03, LB-07).** Primary licence texts support combination (AGPLv3 §13; Apache-2.0 GPLv3 compatibility), but the release must satisfy the notice and source conditions; independent legal confirmation is still advisable, and the current ZIP contains OISD GPL-3.0 data.
6. **Contributor ownership records (LB-12, LB-13).** The eight commits authored/committed by `Freebuff <dev@freebuff.com>` have unverified identity and authorization; no CLAs, contractor agreements, invoices, or written permissions are in the repository. The reconstructed baseline `8e3b933` has unknown individual provenance.
7. **AI-tool terms and eligibility (LB-08, LB-09, LB-10, LB-11).** Entity continuity is not registry-verified; the owner is described as a minor while the applicable Freebuff terms state 18+; output-ownership effect under local law is unresolved; repository connection to Freebuff Cloud is unverified.
8. **AI provenance and third-party-code risk (LB-14, LB-15, LB-17).** No per-file/per-block origin tracking exists; the Codex third-party licence warning has not been tested by a source-similarity review; AI disclosure obligations under the Sharing and Publication Policy are unreviewed.
9. **Asset provenance for non-package/store artwork (LB-16).** Package icon hashes are recorded, but historical source artwork (`assets/icon512.png`, `icon-crops.png`, `icon-preview.png`, `logo.png`) and store-listing artwork lack creation records and are not cleared.
10. **Privacy policy and platform/security gates (LB-19 and other release gates).** The final privacy policy, store declarations, contact/operator details, platform account eligibility, independent security review, and owner approval of exact package hashes are not complete in this phase.
11. **Public-distribution authorization (LB-20).** `public_distribution_authorized` remains `false` in `model_approval.json`, `extension/model_provenance.json`, and both status JSON files in the ZIP. No release, store submission, or publication was performed.

---

## 7. Constraint compliance and verification

- No extension runtime code changed.
- No model weights changed, replaced, quantized, or rebuilt.
- No thresholds or configuration changed.
- The verified ZIP `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` was not modified; its SHA-256 was re-verified as `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`.
- Existing acceptance evidence and historical legal evidence were preserved.
- No release was published or submitted; no purchase or legal counsel was engaged.
- `public_distribution_authorized=false`, `training_data_cleared=false`, `ai_accuracy_established=false`.
- Fresh worktree used: `guardian-sprint35-legal-20261223` at starting remote HEAD `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23`.

Verification results:

- `python tools/legal_closure_package_audit.py <ZIP> legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`: ZIP hash match; 89 members; 86 repository matches; 0 mismatches; model matches approved artifact; official LICENSE/NOTICE/CREDITS matches; all notice groups present.
- Official HF release re-fetch: LICENSE `ae9a9240...`, NOTICE `16863a9c...`, CREDITS `0bcfa6cd...`, FP32 model `28618498...` (19,870,256 bytes).
- StevenBlack pinned upstream: `license.txt` `8fea4b3d...` matches packaged MIT licence; six `update.json` records verified (4 MIT, 2 CC BY 4.0).
- Git history reconciled at starting HEAD: 372 commits, 2 authors, 8 Freebuff-dev commits, 84 unique AI-marked commits, 0 merge commits.

No claim of legal approval, accuracy certification, store approval, or public distribution authorization is made.
