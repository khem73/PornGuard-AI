# Model Rights Final Evidence Report

Date: 23 December 2026 (legal and licensing closure update)  
Model: notsosafety-vision-nano v0.10-preview  
Status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`** for model redistribution; training-data rights remain unresolved; public distribution remains NO-GO.

## 1. Pinned artifact verification

| Field | Value | Verification |
|---|---|---|
| Publisher | NotSoCompany | Publisher-declared; official repo/discussion |
| Repository | NotSoCompany/notsosafety-vision-nano | Official Hugging Face repository |
| Release | v0.10-preview | Official pinned tree fetched |
| Training run | s1-v5.1-nano | Publisher-declared |
| Immutable revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` | Official release files fetched at this revision |
| Artifact path | `onnx/notsosafety-vision-nano.fp32.onnx` | Official HF tree and re-download |
| SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | VERIFIED: official FP32 download, official LFS oid, repo record, and ZIP member all match |
| Size | 19,870,256 bytes | VERIFIED |
| Declared licence | Apache-2.0 | Publisher declaration; official LICENSE text |

## 2. Required materials in exact ZIP

| Material | ZIP path | SHA-256 | Size (bytes) | Status |
|---|---|---|---|---|
| LICENSE | `third_party_licenses/notsosafety/LICENSE` | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | 11,284 | VERIFIED; byte-identical to official release |
| NOTICE | `third_party_licenses/notsosafety/NOTICE` | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | 602 | VERIFIED; unmodified official NOTICE |
| CREDITS.jsonl.gz | `third_party_licenses/notsosafety/CREDITS.jsonl.gz` | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | 2,558,118 | VERIFIED; bundled and byte-identical to official release; release reference accessible |

Exact package inspected: `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`, SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, 89 files. File-by-file evidence: `LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`.

## 3. Publisher written confirmation

Verified 23 December 2026 from the official pinned Hugging Face discussion comment by Dan Soul (`@cakedan`, NotSoCompany org member), comment id `6b2a6eb37fbb459844516feb`:

- Public redistribution in a publicly distributed browser extension, including a paid extension, is permitted.
- ONNX exports are Apache-2.0.
- No royalties, separate approval, or extra commercial restrictions on scores and labels.
- Same terms apply to the project's exact FP32 artifact and SHA-256.
- Include full pinned LICENSE and matching NOTICE; CREDITS is not required for model-only redistribution.
- Model licence does not grant rights to underlying images; publisher cannot guarantee third-party clearance for every use.

Status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**. This permission is no longer listed as unresolved.

## 4. Training data and upstream provenance

- Publisher declares 514,070 training images (248,517 synthetic + 265,553 real).
- CREDITS has 62,391 records (62,376 image + 15 dataset).
- Declared gaps preserved: e621/Danbooru absent from CREDITS, synthetic-data provenance undocumented, ~10,715 CC BY-SA records, possible ISIC CC-BY-NC per dataset record, dataset-level-only sources lack per-image records.
- The publisher expressly states the licence does not grant rights to underlying images and cannot guarantee clearance of third-party rights.
- Independent training-data audit: NOT DONE. `training_data_cleared=false`.

## 5. Remaining open questions (not model redistribution permission)

1. Independent audit of training-data provenance and third-party rights (LB-02).
2. Independent review of Apache-2.0 NOTICE/attribution sufficiency and combined-work obligations (LB-07).
3. AGPL corresponding-source publication and modification notices (LB-05, LB-06).
4. Contributor/AI ownership, blocklist attribution, privacy/security/platform gates (other blockers).

## 6. Conclusion

The exact model artifact is verified, the publisher's commercial redistribution permission is confirmed for the exact pinned FP32 artifact, and the required official LICENSE, NOTICE and CREDITS are present and unmodified in the exact ZIP. The model is not cleared as part of a publicly distributable project because training-data rights and project-level blockers remain unresolved.

Legal flags unchanged: `training_data_cleared=false`, `training_data_review_status=not_independently_audited`, `public_distribution_authorized=false`.
