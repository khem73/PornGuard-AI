# Model Rights Evidence — NotSoSafety Nano v0.10-preview

Closure phase status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**  
Record updated: 23 December 2026 (legal and licensing closure phase)

## Pinned artifact

- Publisher: NotSoCompany
- Repository: `NotSoCompany/notsosafety-vision-nano`
- Release: `v0.10-preview`
- Training run: `s1-v5.1-nano`
- Immutable revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Artifact path: `onnx/notsosafety-vision-nano.fp32.onnx`
- Local path in package: `models/notsosafety-nano.onnx`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Size: 19,870,256 bytes
- Publisher-declared licence: Apache-2.0

The official FP32 file was re-downloaded from the pinned revision on 23 December 2026. Its SHA-256 and size matched the approved artifact.

## Publisher written confirmation (primary evidence)

- Discussion: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1
- Exact comment: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Author: Dan Soul (`@cakedan`), NotSoCompany organization member
- Comment date in page data: `2026-12-22T12:36:03.000Z`

The publisher confirms:

- Public redistribution of Vision Nano v0.10-preview ONNX in a publicly distributed browser extension is permitted, including a paid extension.
- The ONNX exports use the same Apache-2.0 licence as the original weights.
- No royalties, separate approval, or extra restrictions apply to commercial use of scores and labels.
- The same terms apply to the exact FP32 artifact listed above.
- Include the full pinned `LICENSE` and the matching `NOTICE`.
- `CREDITS.jsonl.gz` need not be bundled for model-only redistribution; the pinned release files may be linked.
- Libraries bundled by the project, including ONNX Runtime, retain their own licences.

Status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**. Commercial redistribution permission itself is not unresolved.

## Required materials shipped in the package

| Material | ZIP path | SHA-256 | Size (bytes) | Official release match |
|---|---|---|---|---|
| LICENSE | `third_party_licenses/notsosafety/LICENSE` | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | 11,284 | YES — byte-identical |
| NOTICE | `third_party_licenses/notsosafety/NOTICE` | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | 602 | YES — byte-identical, unmodified |
| CREDITS.jsonl.gz | `third_party_licenses/notsosafety/CREDITS.jsonl.gz` | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | 2,558,118 | YES — byte-identical, bundled |
| Model | `models/notsosafety-nano.onnx` | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | 19,870,256 | YES — official FP32 LFS object |

Exact ZIP inspected: `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`, SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, 89 files. Full file-by-file compliance table: `legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json` and `legal-review/LEGAL_CLOSURE_PACKAGE_FILE_TABLE.md`.

No unexpected model modification occurred. The model is not tracked in Git and matches the official pinned artifact exactly.

## Attribution content (NOTICE)

- NotSoSafety Vision (Nano), Copyright 2026 NotSoCompany.
- Distilled from `NotSoCompany/notsosafety-vision-large` (Apache-2.0).
- Fine-tuned on ConvNeXt-Femto backbone (`timm/convnext_femto.d1_in1k`, Apache-2.0).
- Training dataset attributions in `CREDITS.jsonl.gz`.

Status: VERIFIED presence and official hash match.

## Training-data qualification (preserved)

The publisher states that the model licence does not grant rights to the underlying images, that training sources include artwork used without a licence from artists, and that the publisher cannot guarantee clearance of third-party rights for every use. Publisher attribution records are in CREDITS; the publisher does not require bundling CREDITS for model-only redistribution.

This is not a prohibition on commercial model redistribution and is not training-data clearance. `training_data_cleared=false`; `training_data_review_status=not_independently_audited`. See `TRAINING_DATA_PROVENANCE_RECONCILIATION.md`.

## What is confirmed

- Exact artifact identity, SHA-256 and size: VERIFIED.
- Publisher commercial redistribution permission for exact FP32 artifact: CONFIRMED by written publisher comment.
- Full LICENSE and matching NOTICE included in exact ZIP and unmodified: CONFIRMED.
- CREDITS included and release reference accessible: CONFIRMED.
- Model unmodified: CONFIRMED.
- Apache-2.0 NOTICE/licence presence in exact ZIP: CONFIRMED.

## What remains uncertain / open

- Independent audit of training-data and underlying-image rights: NOT DONE (`training_data_cleared=false`).
- Independent legal opinion on attribution sufficiency and combined-work obligations: NOT OBTAINED.
- Whether every upstream training-data right is cleared: NOT VERIFIED.
- Project-level contributor, AGPL source-delivery, notice remediation, privacy, security, platform and distribution gates: still open; see `LEGAL_BLOCKER_CLOSURE_REPORT.md`.

## Legal flags

- `training_data_cleared`: false
- `training_data_review_status`: `not_independently_audited`
- `public_distribution_authorized`: false

Status: **MODEL REDISTRIBUTION PERMISSION CONFIRMED FOR THE EXACT ARTIFACT; PROJECT PUBLIC DISTRIBUTION REMAINS NO-GO.**
