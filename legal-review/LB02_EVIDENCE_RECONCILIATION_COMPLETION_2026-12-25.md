# LB-02 Evidence Reconciliation Completion — 25 December 2026

**Scope result: PASS — existing evidence inventory reconciled and its limits recorded.**  
**Substantive training-data rights: UNRESOLVED / NOT CLEARED.**  
**Public distribution: NO-GO.**

This is a bounded evidence-work closure. It is not a legal opinion, a publisher warranty, an independent audit of all training records, or permission to distribute the model or project.

## 1. Exact model identity reused

The existing manifest `manifests/notsosafety-nano-v5.1.json` identifies:

- Publisher: NotSoCompany.
- Immutable revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- Training run: `s1-v5.1-nano`.
- FP32 ONNX SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- Size: 19,870,256 bytes.
- Declared model-weight licence: Apache-2.0.
- Publisher-declared training set: 514,070 images (248,517 synthetic/rendered; 265,553 real), 19 named sources.

The manifest marks the training-data rights review BLOCKED and the candidate EXPERIMENTAL_ONLY. Those flags are not changed by this report.

## 2. Existing attribution archive inventory

The prior parsed inventory in `LB02_TRAINING_DATA_CREDITS_AUDIT.md` identifies the exact archive:

- `extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz`
- SHA-256: `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec`
- Compressed size: 2,558,118 bytes.
- 62,391 JSONL records: 62,376 image-level and 15 dataset-level.
- 17 distinct source labels and 45 distinct licence strings.
- All records have a non-empty licence and URL field.
- 31,481 image records lack a `license_url`; 376 lack author; 97 lack credit.

These are metadata observations. A populated licence field does not prove that the licence permits the relevant training or downstream use. Missing fields do not, by themselves, prove that an image is unlicensed.

## 3. Material discrepancies preserved

The previous reconciliation `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md` documents the following unresolved gaps:

1. e621 and Danbooru appear in the publisher-declared source list but not in the CREDITS archive.
2. The 62,376 image-level credits records do not reconcile to the 514,070-image training-set count. The publisher's explanation that CREDITS covers only sources requiring attribution has not been independently verified.
3. The 248,517 synthetic/rendered count differs by 3,804 from 244,713 rows reported for the related synthetic release's s1-v5.1 training split; the scope difference is unexplained.
4. Synthetic generator provenance and licence/notice coverage, including undeclared SDXL fine-tune notices, remain unverified.
5. The ISIC dataset-level record mentions possible CC-BY-NC material, while the image-level records show CC-BY and CC-0 only.
6. Several sources have dataset-level records only, without per-image records sufficient to validate all applicable terms.
7. The CC BY-SA implications for model weights and attribution requirements have not received qualified independent legal review.
8. The credits archive and public metadata have not been independently sampled against every upstream source.

No inference is made that any of these gaps proves infringement; equally, none can be treated as cleared.

## 4. Publisher confirmation — correct scope

The existing record `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md` preserves the publisher's written confirmation for the exact pinned FP32 model: commercial redistribution of the unchanged weights in a public browser extension is permitted under Apache-2.0, with the specified LICENSE and NOTICE requirements.

The same publisher response expressly distinguishes model-weight licensing from rights to underlying images and says it cannot guarantee third-party clearance for every use. Accordingly:

- LB-01 model-weight redistribution permission: confirmed in its own evidence record.
- LB-02 training-data and underlying-image rights: separate and unresolved.
- The model-weight permission is not used as a substitute for training-data clearance.

## 5. Evidence-work acceptance checklist

| Evidence task | Result |
|---|---|
| Reuse exact model revision and artifact hash | PASS — recorded in manifest |
| Reuse publisher model-weight licence/permission evidence | PASS — scope limited to weights |
| Reuse parsed CREDITS archive inventory and checksum | PASS — prior audit records exact archive identity and counts |
| Compare declared source list with CREDITS representation | PASS — discrepancies explicitly listed |
| Preserve count, licence, attribution and synthetic-data gaps | PASS — unresolved items retained |
| Distinguish model-weight permission from underlying-image rights | PASS |
| Avoid claiming an independent all-record audit | PASS |
| Preserve legal and distribution flags as not cleared | PASS |

**Evidence reconciliation work: PASS.** This means the existing records are consolidated, internally scoped, and the known gaps are explicit. It does not mean that the underlying rights have been proven.

## 6. What remains necessary for substantive LB-02 closure

Substantive clearance still requires evidence tied to the exact immutable training run, including the complete record-level source/licence export and reconciliation of the count differences; publisher clarification of e621/Danbooru, synthetic generators, possible NC material and dataset-level-only sources; and qualified independent review of the relevant licences and CC BY-SA questions.

No training data was downloaded or newly acquired as part of this evidence reconciliation. No model weights or extension source were changed. No publisher response is represented as newly received.

## 7. Required machine-readable disposition

Keep these values unchanged:

- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `public_distribution_authorized=false`
- LB-02 `final_status=UNRESOLVED`

The bounded evidence task is complete and passes. The legal rights gate does not. No public release, store submission, or production distribution is authorized by this report.
