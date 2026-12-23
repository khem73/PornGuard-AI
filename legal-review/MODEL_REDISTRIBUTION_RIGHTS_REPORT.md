# Model Redistribution Rights Report — NotSoSafety Nano v0.10-preview

Date: 23 December 2026 (legal and licensing closure update)  
Status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**; project public distribution remains NO-GO.

## 1. Scope

This report records the redistribution-rights evidence for the exact NotSoSafety model artifact (v0.10-preview, revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`, SHA-256 `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`, size 19,870,256 bytes) when bundled in the PornGuard AI Chrome/Edge extension.

## 2. Publisher confirmation (primary evidence)

Official Hugging Face discussion comment:
https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

- Author: Dan Soul (`@cakedan`), NotSoCompany org member.
- Date in page data: 2026-12-22T12:36:03Z.
- Verified from live page: 23 December 2026.

Publisher statements:

- Public redistribution in a publicly distributed browser extension, including a paid extension, is permitted.
- ONNX exports are licensed under Apache-2.0, same as original weights.
- No royalties, separate approval, or additional commercial restrictions on scores and labels.
- Same terms apply to the exact FP32 artifact and SHA-256.
- Include full pinned LICENSE and matching NOTICE.
- CREDITS.jsonl.gz need not be bundled for model-only redistribution; link to pinned release files is suggested.
- Bundled libraries such as ONNX Runtime keep their own licences.
- The model licence does not grant rights to underlying training images; publisher cannot guarantee third-party clearance for every use.

## 3. Redistribution questions — updated answers

| # | Question | Evidence status | Answer |
|---|---|---|---|
| 1 | Is the exact ONNX export redistributable? | CONFIRMED by publisher written comment | YES — public browser extension, including paid extension |
| 2 | Is commercial distribution permitted? | CONFIRMED | YES — Apache-2.0 and publisher explicit confirmation; no royalties or separate approval |
| 3 | Is advertising-supported/paid distribution permitted? | CONFIRMED for paid extensions; publisher states no additional commercial restrictions on scores/labels | YES for paid extension model use; no separate advertising restriction stated |
| 4 | Is browser-extension distribution permitted? | CONFIRMED | YES — publisher explicitly names publicly distributed browser extension |
| 5 | What notices must accompany the binary? | Apache-2.0 §4 + publisher instructions; exact ZIP verified | Full LICENSE, matching NOTICE, retain copyright/attribution notices; CREDITS optional for model-only and currently bundled |
| 6 | Are there separate model-card/metadata conditions? | None found; publisher comment is the clarification | No additional terms identified beyond Apache-2.0 and publisher packaging instructions |
| 7 | Restrictions from underlying training-data rights? | Publisher qualification recorded; independent audit not done | Model licence grants no rights to underlying images; publisher cannot guarantee third-party clearance; not a prohibition on model redistribution; training data rights UNRESOLVED |
| 8 | Excluded/restricted training data? | Publisher manifest: excluded NudeNet, Re-LAION-5B, NotSoBot user images; ISIC NC image-record question remains | Preserved as training-data provenance uncertainty |
| 9 | Additional terms beyond Apache-2.0? | Publisher comment: no extra restrictions on commercial use of scores/labels; no royalties/approval | No additional terms identified for model redistribution |

## 4. Exact packaging verification

Exact ZIP `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` (SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`):

- `third_party_licenses/notsosafety/LICENSE` = official `ae9a9240...` (byte match).
- `third_party_licenses/notsosafety/NOTICE` = official `16863a9c...` (byte match, unmodified).
- `third_party_licenses/notsosafety/CREDITS.jsonl.gz` = official `0bcfa6cd...` (byte match, bundled; release reference accessible).
- `models/notsosafety-nano.onnx` = official FP32 `28618498...`, 19,870,256 bytes; no modification.

Full table: `LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`.

## 5. Combined work with AGPL-3.0 project

- Apache Software Foundation: Apache-2.0 is GPLv3-compatible; https://www.apache.org/licenses/GPL-compatibility.html.
- GNU AGPLv3 §13 permits linking or combining any covered work with a GPLv3 work; https://www.gnu.org/licenses/agpl-3.0.en.html.
- Condition: retain Apache-2.0 LICENSE/NOTICE and satisfy AGPL corresponding-source and network-use obligations. No licence incompatibility identified from primary texts; independent legal opinion not obtained. LB-07 = CONDITIONAL.

## 6. Restrictions applied

- No model weights changed or replaced.
- No attribution removed.
- No package published.
- Legal flags unchanged: `training_data_cleared=false`, `training_data_review_status=not_independently_audited`, `public_distribution_authorized=false`.

## 7. Status

- Model commercial redistribution permission: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**.
- Training-data/underlying-image rights: **UNRESOLVED** (LB-02); not independently audited.
- Complete project public distribution: NO-GO.
