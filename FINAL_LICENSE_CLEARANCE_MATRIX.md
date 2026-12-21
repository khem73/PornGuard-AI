# Final License Clearance Matrix — PornGuard AI

**Sprint:** 28 (Licensing Closure + Final Production Qualification)  
**Date:** 21 December 2026  
**Scope:** Engineering evidence record. Not legal advice or a legal opinion.

## Package profiles

- Model-free (public beta): `dist/pornguard-ai-0.14.1-public-beta.zip`
- Model-backed: `dist/pornguard-ai-0.14.1-model-backed.zip`

## Status legend

- CLEARED BY DOCUMENTED LICENCE EVIDENCE
- EXCLUDED FROM DISTRIBUTION
- PENDING INDEPENDENT REVIEW
- BLOCKED

## Components

| Component | Version / Revision | Licence | Evidence | Status |
|---|---|---|---|---|
| PornGuard AI source | 0.14.1 | AGPL-3.0 | LICENSE | PENDING INDEPENDENT REVIEW |
| NotSoSafety Nano model | v0.10-preview / 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 | Apache-2.0 (publisher-declared) | extension/third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz} | PENDING INDEPENDENT REVIEW |
| ONNX Runtime Web | 1.31.1 | MIT | onnxruntime-LICENSE.txt, onnxruntime-ThirdPartyNotices.txt | CLEARED BY DOCUMENTED LICENCE EVIDENCE |
| Emscripten (bundled in ORT WASM) | not pinned exactly | MIT / NCSA-style | emscripten-LICENSE.txt, ORT third-party notices | PENDING INDEPENDENT REVIEW |
| musl (bundled in ORT WASM) | not pinned exactly | MIT | musl-COPYRIGHT.txt, ORT third-party notices | PENDING INDEPENDENT REVIEW |
| Public Suffix List | d55ac0cfb7319178f9a0fa26a12a5d259a553226 | MPL-2.0 | vendor/public_suffix_list/LICENSE, public_suffix_list.dat | CLEARED BY DOCUMENTED LICENCE EVIDENCE |
| StevenBlack hosts porn-only | merged (revision not individually pinned) | MIT + upstream attributions | StevenBlack-hosts-license.txt | PENDING INDEPENDENT REVIEW |
| oisd nsfw | merged (snapshot not individually pinned) | GPL-3.0 (documented) | oisd-LICENSE.txt | BLOCKED |
| NudeNet | excluded | n/a | not shipped | EXCLUDED FROM DISTRIBUTION |
| Project icons / packaged assets | 0.14.1 | project licence (AGPL-3.0) | assets/ | PENDING INDEPENDENT REVIEW |

## Notes

- Licence files present are not legal clearance.
- Training data is not independently audited (training_data_cleared=false).
- OSV did not query the Hugging Face model PURL.
- Emscripten and musl exact upstream identities are not established.
- StevenBlack upstream attributions must be preserved.
- oisd GPL-3.0 compatibility with AGPL-3.0 distribution requires independent review.
- Legal flags remain false: training_data_cleared=false, public_distribution_authorized=false.
