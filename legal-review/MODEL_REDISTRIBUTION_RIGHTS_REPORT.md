# Model Redistribution Rights Report — NotSoSafety Nano v0.10-preview

Date: 22 December 2026
Sprint: 38
Status: EVIDENCE PREPARATION ONLY. Not legal advice. No redistribution permission established. Public distribution remains NO-GO.

## 1. Scope

This report examines whether the exact NotSoSafety model artifact (v0.10-preview, revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5, SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675) may be included in a commercial and advertising-supported Chrome and Edge browser extension distributed to end users.

It does not assume that the presence of an Apache-2.0 declaration establishes every necessary redistribution right. It does not change the model or its evidence.

## 2. Licence evidence in hand (publisher-declared)

- Publisher-declared licence: Apache-2.0 (model card and LICENSE file).
- Publisher-declared commercial use: free for commercial use under Apache-2.0.
- Licence text shipped: extension/third_party_licenses/notsosafety/LICENSE (SHA-256 ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d, 11,284 bytes) — standard Apache-2.0 text. VERIFIED (presence and hash).
- NOTICE shipped: extension/third_party_licenses/notsosafety/NOTICE (SHA-256 16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307, 602 bytes). VERIFIED (presence and hash).
- CREDITS shipped: extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz (SHA-256 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec, 2,558,118 bytes). VERIFIED (presence and hash).

Status of all licence evidence: PUBLISHER-DECLARED. Not independently verified as accurate or complete.

## 3. Redistribution questions and evidence status

| # | Question | Evidence status | Answer |
|---|---|---|---|
| 1 | Does the publisher declare the exact ONNX export redistributable? | PUBLISHER-DECLARED (Apache-2.0 Section 2 grants reproduction, Derivative Works, public display, public performance, sublicense, and distribution of the Work and Derivative Works in Source or Object form, subject to Section 4 conditions) | Partially. The licence text grants distribution rights subject to conditions. Whether the publisher intends the ONNX export to be covered by that grant is not separately confirmed. ACTION REQUIRED (publisher clarification, question 1). |
| 2 | Is commercial distribution permitted? | PUBLISHER-DECLARED (Apache-2.0 has no non-commercial restriction; publisher's model card states free commercial use) | Partially. Apache-2.0 does not restrict commercial use. Publisher also states free commercial use. Neither is an independent legal opinion. ACTION REQUIRED (publisher clarification, question 2). |
| 3 | Is advertising-supported distribution permitted? | NOT ADDRESSED by the licence text or publisher statements found | Unresolved. Apache-2.0 does not mention advertising. The publisher's statements do not address advertising-supported distribution. ACTION REQUIRED (publisher clarification, question 3). |
| 4 | Is redistribution inside a Chrome and Edge extension permitted? | NOT ADDRESSED specifically | Unresolved. Apache-2.0 permits distribution in any medium, subject to Section 4. Whether browser-extension distribution triggers additional conditions (combined work with AGPL-3.0 project, store terms) is open. INDEPENDENT LEGAL REVIEW REQUIRED. |
| 5 | What notices must accompany the binary? | Apache-2.0 Section 4(a)-(d) require: (a) copy of the License; (b) prominent notice on modified files; (c) retention of copyright, patent, trademark, attribution notices; (d) readable copy of NOTICE contents. NOTICE file present and shipped. | Partially established. The required materials are present. Whether they are complete and accurate relative to Section 4 is an open question for the independent reviewer. See MODEL_ATTRIBUTION_COMPLIANCE_MATRIX.md. |
| 6 | Are any separate model-card or metadata conditions applicable? | Publisher model card and metadata (manifests/notsosafety-nano-v5.1.json) describe the model. No separate licence conditions found in the metadata beyond Apache-2.0. | Partially. The metadata does not add licence conditions. Whether the model card contains terms beyond the licence text is not verified. ACTION REQUIRED (publisher clarification, question 6). |
| 7 | Are there restrictions arising from underlying training datasets? | CREDITS.jsonl.gz records CC BY / CC BY-SA / CC0 / Apache-2.0 / MIT / Public Domain material. CC BY-SA material is present (see TRAINING_DATA_PROVENANCE_RECONCILIATION.md). | Unresolved. Whether a trained model is a derivative work of CC BY-SA training data, and whether redistribution of the model therefore requires share-alike, is an open legal question. INDEPENDENT LEGAL REVIEW REQUIRED. |
| 8 | Does the publisher identify any excluded or specially restricted training data? | Publisher manifest lists excluded: NudeNet dataset, Re-LAION-5B, user images sent to NotSoBot. Dataset record for ISIC declares CC-0 / CC-BY / CC-BY-NC per image; image records show only CC-BY and CC-0. | Partially. Exclusions are publisher-declared. The ISIC NC question is not resolved by the image records alone; publisher clarification needed. ACTION REQUIRED (publisher clarification). |
| 9 | Are there additional terms beyond Apache-2.0? | No additional terms found in the shipped LICENSE or NOTICE. Publisher model card not re-read this sprint beyond recorded evidence. | Unresolved. Whether the publisher imposes conditions beyond the licence text is not verified. ACTION REQUIRED (publisher clarification, question 6). |

## 4. Apache-2.0 obligations that would apply if redistribution is confirmed

If redistribution is ultimately confirmed, the following Apache-2.0 conditions must be met (Section 4):

1. Give any other recipients a copy of the License.
2. Cause any modified files to carry prominent notices stating that they were changed. (No modification of the model weights is made by this project; this applies only if the model is modified.)
3. Retain, in the Source form of any Derivative Works distributed, all copyright, patent, trademark, and attribution notices from the Source form of the Work, excluding those that do not pertain.
4. If the Work includes a NOTICE text file, include a readable copy of the attribution notices contained within it, in at least one of: a NOTICE text file distributed as part of the Derivative Works; the Source form or documentation; or a display generated by the Derivative Works where such notices normally appear.

Trademark restriction (Section 6): the licence does not grant permission to use the Licensor's trade names, trademarks, service marks, or product names, except as required for reasonable and customary use in describing the origin of the Work and reproducing the content of the NOTICE file.

## 5. Combined work with the AGPL-3.0 project

The model weights are shipped inside an AGPL-3.0 browser extension. Whether this creates a combined work with additional obligations is an open question. See AGPL_DISTRIBUTION_COMPLIANCE_REPORT.md (Section 6) and LEGAL_QUESTIONS_FOR_REVIEWER.md (questions 10-11). INDEPENDENT LEGAL REVIEW REQUIRED.

## 6. Advertising-supported distribution

Apache-2.0 does not address advertising. The publisher's statements do not address advertising-supported distribution. This is a specific gap not covered by either the licence text or the publisher's recorded statements. It must be resolved by the publisher clarification request before any advertising-supported distribution is considered.

## 7. What would change the status

- A written publisher response confirming redistribution, commercial use, and advertising-supported use, with no additional conditions, would reduce the publisher-side questions but would not by itself clear the training-data or combined-work questions.
- An independent legal review confirming the completeness of the attribution materials and the absence of blocking training-data restrictions would be required before the model-backed package could leave private status.
- No publisher response or review has been received. Status remains unresolved.

## 8. Restrictions applied

- No model weights changed. VERIFIED.
- No model replaced. VERIFIED.
- No attribution removed. VERIFIED.
- No legal flags changed. VERIFIED.
- No package published. VERIFIED.

Legal flags unchanged: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.
