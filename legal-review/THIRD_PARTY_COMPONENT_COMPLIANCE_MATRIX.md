# Third-Party Component Compliance Matrix

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. No legal clearance claimed.

## 1. Purpose

This matrix lists every third-party component in the PornGuard AI package, its declared licence, shipped licence text, and unresolved obligations. Each component is assessed separately; no assumption is made that components share the same licence.

## 2. Component matrix

| Component | Declared licence | Licence text shipped | Version pin | Checksum pin | Status | Unresolved obligations |
|---|---|---|---|---|---|---|
| PornGuard AI source code | AGPL-3.0 | Root LICENSE + extension/LICENSE | n/a (project) | n/a | VERIFIED (presence) | Corresponding-source, modification notices, network-use (Section 13) |
| NotSoSafety vision nano (model) | Apache-2.0 (publisher-declared) | extension/third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz} | Revision 2b91a4a7... | SHA-256 28618498... | PENDING INDEPENDENT REVIEW | Redistribution, commercial, advertising-supported, combined work with AGPL |
| ONNX Runtime Web | MIT | extension/third_party_licenses/onnxruntime-LICENSE.txt + ThirdPartyNotices.txt | 1.31.1 (version string) | NOT PINNED (P2) | VERIFIED (presence) | Checksum pin missing; transitive runtime verification |
| Emscripten (bundled in ORT) | MIT/NCSA-style | extension/third_party_licenses/emscripten-LICENSE.txt | (bundled) | NOT PINNED | VERIFIED (presence) | Version and checksum pin missing |
| musl libc (bundled in ORT) | MIT | extension/third_party_licenses/musl-COPYRIGHT.txt | (bundled) | NOT PINNED | VERIFIED (presence) | Version and checksum pin missing |
| Public Suffix List | MPL-2.0 | vendor/public_suffix_list/LICENSE | Snapshot (not versioned here) | NOT PINNED | VERIFIED (presence) | File-level copyleft question (MPL-2.0) |
| StevenBlack/hosts (porn-only) | MIT (upstream-declared) | extension/third_party_licenses/StevenBlack-hosts-license.txt | Commit 8f043bbc... | Snapshot SHA 87111b33... | VERIFIED (pin) | Upstream contributor terms beyond MIT |
| OISD (nsfw) | GPL-3.0 (upstream-declared) | extension/third_party_licenses/oisd-LICENSE.txt | Snapshot 202612211655 | Snapshot SHA c2feab31... | VERIFIED (pin) | Compatibility with AGPL; derivative work question |
| Merged blocklist (combined) | Mixed (MIT data + GPL-3.0 data) | Both licence texts shipped | n/a (build output) | SHA-256 6d8a1e24... | VERIFIED (build) | Derivative work; attribution obligations |
| Alternative blocklist (StevenBlack only) | MIT data only | StevenBlack licence shipped | n/a (build output) | SHA-256 fe8babf0... | VERIFIED (build) | StevenBlack upstream contributor terms |

## 3. Notes

- Each component is assessed separately. No presumption that components share the same licence.
- Vendored ONNX Runtime components are not version-pinned by checksum (P2). Only the version string "1.31.1" is recorded.
- The model is shipped under a separate licence (Apache-2.0) alongside AGPL-3.0 source. Combined work obligations require review.
- The Public Suffix List (MPL-2.0) file-level copyleft question is open.
- The OISD (GPL-3.0) compatibility question is open and must not be characterized as automatically incompatible.

## 4. Outstanding reviewer questions

1. What are the corresponding-source obligations for a browser extension distribution?
2. How do AGPL-3.0 obligations interact with shipping Apache-2.0 model weights?
3. Are modification notices required, and in what form?
4. Does the Public Suffix List (MPL-2.0) impose file-level obligations?
5. Does the merged blocklist create a derivative work under GPL-3.0?
6. Are the vendored runtime components' licences satisfied by the shipped texts?

Legal flags unchanged. No distribution authorized.

---

## 5. Closure-phase update (23 December 2026)

Exact package inspected: `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`, SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, 89 files. Full file-by-file hashes: `LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json` and `LEGAL_CLOSURE_PACKAGE_FILE_TABLE.md`.

| Component | Exact package evidence | Closure status |
|---|---|---|
| Project code | AGPL-3.0 `LICENSE` `0d96a4ff...` present; 86 ZIP members match repository source | CONDITIONAL — source offer + modification notice required (LB-05, LB-06) |
| NotSoSafety nano | Official LICENSE/NOTICE/CREDITS byte-identical in ZIP; model `28618498...` matches official FP32 and approved artifact | Permission `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`; packaging RESOLVED; training-data rights UNRESOLVED (LB-02) |
| ONNX Runtime Web 1.31.1 | Three asset hashes match build.py pins and ZIP; MIT licence and ThirdPartyNotices present | RESOLVED (LB-18); Emscripten/musl exact bundled revisions remain unversioned |
| Emscripten / musl | Licence texts present in ZIP (`620a7808...`, `b870108e...`) | Notices present; exact bundled revision not recorded |
| Public Suffix List | MPL-2.0 LICENSE present `66a3107d...`; `psl_data.js` present | Present; MPL notice retained |
| StevenBlack/hosts | Snapshot `87111b33...`; upstream licence `8fea4b3d...` matches packaged MIT licence byte-for-byte; six pinned inputs: 4 MIT + 2 CC BY 4.0 | CONDITIONAL — per-input attribution table missing from packaged THIRD_PARTY_NOTICES.md; add before distribution (LB-04) |
| OISD | Snapshot `c2feab31...`; GPL-3.0 text present | CONDITIONAL — AGPLv3 §13/FSF primary compatibility evidence recorded; retain notices + AGPL source or exclude via alternative build (LB-03) |
| Merged blocklist | `rules/adult.json` `6d8a1e24...`; curated 151 domains separated in `blocklist.txt` and subtracted from imported rules | Separation verified |
| Curated blocklist | `blocklist.txt` `b3737119...`, 151 domains, `hotmaals.art` line 170 | Separate project-owned list verified |
| No NudeNet / no Owen model | ZIP `models/` contains only `notsosafety-nano.onnx`; no NudeNet/Owen files | Excluded third-party models confirmed absent |

Legal flags unchanged: `training_data_cleared=false`, `training_data_review_status=not_independently_audited`, `public_distribution_authorized=false`.