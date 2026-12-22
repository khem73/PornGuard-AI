# Model Rights Final Evidence Report

Date: 22 December 2026
Sprint: 37
Model: notsosafety-vision-nano v0.10-preview
Status: NOT CLEARED — REQUIRES INDEPENDENT LEGAL REVIEW. No public distribution authorized.

## 1. Pinned artifact verification

| Field | Value | Verification |
|---|---|---|
| Publisher | NotSoCompany | Publisher-declared (NOT VERIFIED as legal entity) |
| Repository | NotSoCompany/notsosafety-vision-nano | Publisher-declared |
| Release | v0.10-preview | Publisher-declared |
| Training run | s1-v5.1-nano | Publisher-declared |
| Immutable revision | 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 | Publisher-declared; not independently verified as immutable |
| Artifact path | onnx/notsosafety-vision-nano.fp32.onnx | Publisher-declared |
| SHA-256 | 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 | VERIFIED (both repo and staged copy identical) |
| Size | 19,870,256 bytes | VERIFIED |
| Declared licence | Apache-2.0 | Publisher-declared |

The SHA-256 and size are independently verified. The revision, release, and training run are publisher-declared and not independently verified. Whether the revision is truly immutable (cannot be rewritten by the publisher) is NOT VERIFIED.

## 2. Required materials shipped in the package

| Material | Path | SHA-256 | Size (bytes) | Status |
|---|---|---|---|---|
| LICENSE | extension/third_party_licenses/notsosafety/LICENSE | ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d | 11284 | VERIFIED (Apache-2.0 text) |
| NOTICE | extension/third_party_licenses/notsosafety/NOTICE | 16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307 | 602 | VERIFIED |
| CREDITS.jsonl.gz | extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz | 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec | 2558118 | VERIFIED (present; contents not audited) |

All three materials are present in both the source tree and the staged model-backed package. The actual packaged ZIP must be re-inspected before any distribution; source-tree inventory alone is not proof of ZIP contents.

## 3. Attribution content (NOTICE)

- NotSoSafety Vision (Nano), Copyright 2026 NotSoCompany.
- Distilled from NotSoCompany/notsosafety-vision-large (Apache-2.0).
- Fine-tuned on ConvNeXt-Femto backbone (timm/convnext_femto.d1_in1k, Apache-2.0).
- Training dataset attributions in CREDITS.jsonl.gz (CC BY / CC BY-SA / CC0).

Status: EVIDENCE FOUND (publisher-declared). The upstream backbone licence (Apache-2.0) and the distillation source (Apache-2.0) are publisher-declared and not independently verified.

## 4. Licence and attribution audit

- The shipped LICENSE is the standard Apache-2.0 text. VERIFIED.
- The NOTICE contains the required attribution elements stated by the publisher. VERIFIED (presence only).
- CREDITS.jsonl.gz is present and large (2.56 MB). Its contents (individual attribution records) have not been audited line by line. NOT VERIFIED.
- Whether the NOTICE is complete and accurate relative to Apache-2.0 Section 4 is a question for the independent reviewer. INDEPENDENT LEGAL REVIEW REQUIRED.

## 5. Upstream model and training-data provenance

- Publisher states the model is distilled from notsosafety-vision-large (Apache-2.0) and fine-tuned on ConvNeXt-Femto (Apache-2.0).
- Training dataset attributions are shipped in CREDITS.jsonl.gz (CC BY / CC BY-SA / CC0).
- This project has not independently audited every upstream training-data right. NOT VERIFIED.
- The publisher's model card is the only source of training-data provenance. PUBLISHER-DECLARED.

## 6. Restrictions, exclusions and unresolved rights questions

1. Whether the exact ONNX artifact may be redistributed in binary form. ACTION REQUIRED (publisher clarification).
2. Whether commercial distribution is permitted. ACTION REQUIRED (publisher clarification).
3. Whether advertising-supported distribution is permitted. ACTION REQUIRED (publisher clarification).
4. Whether all required attribution notices are complete. INDEPENDENT LEGAL REVIEW REQUIRED.
5. Whether all upstream training-data licences (CC BY / CC BY-SA / CC0) permit the intended use and redistribution. INDEPENDENT LEGAL REVIEW REQUIRED.
6. Whether the ONNX export is subject to separate or additional conditions beyond Apache-2.0. ACTION REQUIRED (publisher clarification).
7. Whether the publisher's declared licence matches the actual rights held in the training data. NOT VERIFIED.

## 7. Package retention of required materials

The actual package retains LICENSE, NOTICE, and CREDITS.jsonl.gz at `extension/third_party_licenses/notsosafety/`. VERIFIED in source tree and staged copy. The final ZIP must be inspected before any distribution.

## 8. Publisher clarification request (draft, not sent)

The following request is prepared for the publisher (NotSoCompany). It is a draft only. It must not be posted or sent without owner/guardian authorization. See also `PUBLISHER_CLARIFICATION_REQUESTS.md`.

1. Does the exact v0.10-preview artifact at revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 permit redistribution in binary (ONNX) form?
2. Does the licence permit commercial distribution?
3. Does the licence permit advertising-supported distribution?
4. What notices and attributions must be retained, and in what form?
5. What is the publisher's stated training-data provenance, and what are its limits?
6. Are there any additional conditions or separate terms applying to the ONNX export?
7. Does the publisher confirm that the immutable revision cannot be rewritten or replaced?
8. Does the publisher confirm that all upstream training-data licences permit redistribution in a browser extension?

## 9. Conclusion

The model artifact hash and size are verified. The licence materials are present and their hashes verified. The licence itself is publisher-declared (Apache-2.0) and is NOT independently cleared. Training-data provenance is publisher-declared and not audited. The model-backed package remains private pending publisher clarification and independent legal review. The model and its weights are not removed or changed; only the legal status is recorded.

Legal flags unchanged: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.