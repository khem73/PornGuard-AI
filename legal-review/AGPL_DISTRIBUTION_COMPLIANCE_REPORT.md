# AGPL Distribution Compliance Report

Date: 22 December 2026
Sprint: 37
Scope: exact model-backed extension package (v0.14.2 review candidate)
Status: PENDING INDEPENDENT LEGAL REVIEW. No public distribution authorized.

## 1. Project licence

- Licence: GNU AGPL-3.0 (repository root LICENSE). VERIFIED (file present).
- No change to the project licence was made. VERIFIED.

## 2. Packaged licence files

- Root licence file present. VERIFIED.
- Packaged licence files present in extension/. VERIFIED (extension/LICENSE is AGPL-3.0).
- Copyright notices present (FSF copyright in LICENSE). VERIFIED.
- Third-party notices shipped: extension/THIRD_PARTY_NOTICES.md. VERIFIED.

## 3. Modification notices

- Status: MISSING. Modification notices must be added if source is modified. ACTION REQUIRED.
- The project has modified third-party-derived material (merged blocklist, model packaging). Whether modification notices are required in what form is an open question. INDEPENDENT LEGAL REVIEW REQUIRED.

## 4. Source-code correspondence

- Corresponding source availability: PENDING qualified review. ACTION REQUIRED.
- The source tree (this repository) is the candidate corresponding source. Whether it corresponds exactly to the packaged release (including all modified files and required notices) must be verified against the actual ZIP. ACTION REQUIRED.
- The reconstructed baseline commit (8e3b93315b2acc835de25b8ab791b7709a610150) reconstructs a prior state from a release ZIP and does not prove original authorship. NOT VERIFIED.

## 5. Distribution method

- Distribution method: browser extension (Chrome/Edge), Manifest V3, declarativeNetRequest.
- AGPL-3.0 network-use (Section 13) and corresponding-source obligations must be reviewed against this distribution method. INDEPENDENT LEGAL REVIEW REQUIRED.
- Whether browser-extension distribution constitutes "conveying" under AGPL-3.0, and what corresponding-source obligations follow, is an open question. INDEPENDENT LEGAL REVIEW REQUIRED.

## 6. Model distribution and separate licence

- Model: notsosafety-nano v0.10-preview, publisher-declared Apache-2.0.
- Model weights shipped under a separate licence (Apache-2.0) alongside AGPL-3.0 source. Combined work obligations require review. INDEPENDENT LEGAL REVIEW REQUIRED.
- Model licence materials (LICENSE, NOTICE, CREDITS.jsonl.gz) shipped at extension/third_party_licenses/notsosafety/. VERIFIED (presence and hashes).
- Whether shipping Apache-2.0 model weights inside an AGPL-3.0 package creates a combined work with additional obligations is an open question. INDEPENDENT LEGAL REVIEW REQUIRED.

## 7. ONNX Runtime Web

- Component: ONNX Runtime Web 1.31.1, MIT licence.
- Shipped files: extension/vendor/ort/ (ort.wasm.min.mjs, ort-wasm-simd-threaded.mjs, ort-wasm-simd-threaded.wasm).
- Licence text: extension/third_party_licenses/onnxruntime-LICENSE.txt (MIT). VERIFIED (presence).
- Third-party notices: extension/third_party_licenses/onnxruntime-ThirdPartyNotices.txt. VERIFIED (presence).
- Version pin: version string "1.31.1" recorded in THIRD_PARTY_NOTICES.md and embedded in the binary. No checksum pin or provenance file. NOT VERIFIED (P2).
- Emscripten (bundled) licence: extension/third_party_licenses/emscripten-LICENSE.txt. VERIFIED (presence).
- musl libc (bundled) licence: extension/third_party_licenses/musl-COPYRIGHT.txt. VERIFIED (presence).

## 8. Emscripten and other vendored components

- Emscripten: MIT/NCSA-style. Licence text shipped. VERIFIED (presence).
- musl libc: MIT. Licence text shipped. VERIFIED (presence).
- Public Suffix List: MPL-2.0. Licence text at vendor/public_suffix_list/LICENSE (and extension/vendor/public_suffix_list/). VERIFIED (presence).

## 9. Public Suffix List

- Component: Public Suffix List snapshot.
- Licence: MPL-2.0. VERIFIED (presence of licence text).
- Whether the MPL-2.0 file-level copyleft applies to the project's use is an open question. INDEPENDENT LEGAL REVIEW REQUIRED.

## 10. OISD and StevenBlack components

- StevenBlack/hosts: MIT (+ upstream). Licence text shipped. VERIFIED (presence).
- OISD: GPL-3.0. Licence text shipped. VERIFIED (presence).
- GPL-3.0 compatibility question: see BLOCKLIST_LICENSING_FINAL_REPORT.md. INDEPENDENT LEGAL REVIEW REQUIRED.

## 11. Exact source-availability plan

1. Identify the exact release-candidate ZIP and its manifest (LOCAL_RELEASE_CANDIDATE_MANIFEST.json, tools/final_release_manifest.json).
2. Verify the source tree at the release commit corresponds to the ZIP contents (file-by-file diff).
3. Add modification notices for all modified third-party-derived material.
4. Prepare the corresponding source package including LICENSE, NOTICE, all third-party licence texts, SBOMs, and the blocklist provenance.
5. Publish the corresponding source under the same distribution channel as the extension (or provide a written offer valid for three years, per AGPL-3.0 Section 6/13 as applicable).
6. Have the plan reviewed by a qualified independent reviewer before any distribution.

Status: PLAN PREPARED. Not executed. No distribution authorized.

## 12. SBOMs

- SBOMs generated for public, model-backed, and development profiles. VERIFIED (presence in tools/).
- Third-party inventory reconciled. VERIFIED (tools/third_party_inventory.json).
- Transitive runtime component verification against the actual staged build: MISSING. ACTION REQUIRED.

## 13. Reviewer questions

1. What are the corresponding-source obligations for a browser extension distribution? INDEPENDENT LEGAL REVIEW REQUIRED.
2. How do AGPL-3.0 obligations interact with shipping Apache-2.0 model weights? INDEPENDENT LEGAL REVIEW REQUIRED.
3. Are modification notices required, and in what form? INDEPENDENT LEGAL REVIEW REQUIRED.
4. Does the Public Suffix List (MPL-2.0) impose file-level obligations? INDEPENDENT LEGAL REVIEW REQUIRED.
5. Does the merged blocklist create a derivative work under GPL-3.0? INDEPENDENT LEGAL REVIEW REQUIRED.

Legal flags unchanged. No licence changed.

---

## 14. Closure-phase update (23 December 2026)

Exact package inspected: `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` (89 files; SHA-256 `5ccd83f6...`).

AGPL-covered code in package: project source code only (AGPL-3.0 `LICENSE` present, hash `0d96a4ff...`). No third-party AGPL code or model is included: NudeNet is excluded and no NudeNet weights/files exist in the ZIP (`models/` has only `notsosafety-nano.onnx`); Owen model weights are excluded (adapter JS files are project code).

Affected files/obligations: all project extension source and generated files; `LICENSE`; build scripts; generated `rules/adult.json`, `psl_data.js`, status JSON. 86 of 89 ZIP members match repository source; model matches official HF artifact; 2 status JSON are build-generated. Mapping: `LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`.

Compliant solution established: publish exact corresponding source archive (repository at release commit + build scripts + generated-file mapping) or written source offer with the release; keep source available to network users as applicable under AGPLv3 §13; add a modification notice file for transformed/generated files; retain GPL-3.0/Apache/MIT/MPL notices.

Combined work primary evidence: Apache-2.0 is GPLv3-compatible per Apache/FSF (https://www.apache.org/licenses/GPL-compatibility.html); AGPLv3 §13 permits combination with GPLv3 works (https://www.gnu.org/licenses/agpl-3.0.en.html). No licence incompatibility identified from primary texts; conditions must be satisfied and independent legal opinion is not obtained.

Gaps in exact ZIP: no `MODIFICATIONS.md`; no public corresponding-source archive/offer executed. Not changed in frozen ZIP.

- LB-03: **CONDITIONAL**; LB-05: **CONDITIONAL**; LB-06: **CONDITIONAL**; LB-07: **CONDITIONAL**.