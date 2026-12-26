# LB-02 Evidence Collection — NotSoSafety Nano v0.10-preview

Date: 2026-12-26  
Scope: public-source evidence and project-held records for the exact NotSoSafety Vision Nano v0.10-preview FP32 artifact.  
Disposition: evidence inventory only; **training-data rights are not cleared**.

## 1. Exact model identity and redistribution permission

Project-pinned artifact:
- Publisher repository: `NotSoCompany/notsosafety-vision-nano`
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Training run recorded by the project: `s1-v5.1-nano`
- File: `onnx/notsosafety-vision-nano.fp32.onnx`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Size: 19,870,256 bytes

Primary publisher reply:
- Dan Soul (@cakedan), Hugging Face discussion #1, comment `6b2a6eb37fbb459844516feb`, dated 2026-12-22.
- The reply expressly covers the pinned v0.10-preview FP16 ONNX and says the same terms apply to the FP32 file with the hash above.
- It permits public and paid browser-extension redistribution of the model export under Apache-2.0, with the matching LICENSE and NOTICE.
- It says the publisher does not impose additional training-data terms on redistribution of the weights.
- It also expressly says the model licence does not grant rights to the underlying images and the publisher cannot guarantee third-party rights clearance for every use.

Conclusion: **model-weight redistribution permission is evidenced; underlying training-image rights are not thereby cleared.**

## 2. Publisher-declared training inventory

The project's pinned manifest records the publisher's declaration:
- 514,070 images total.
- 248,517 synthetic/rendered and 265,553 real.
- 19 named real-data source categories.
- Exclusions declared by the publisher: NudeNet dataset, Re-LAION-5B, and user images sent to NotSoBot.
- Attribution archive: `CREDITS.jsonl.gz`.
- Artist opt-out contact: `optout@notsocompany.com`.

These are publisher declarations captured in the project manifest, not an independently verified inventory of every training record.

## 3. Packaged attribution archive audit

Project-held file:
- `extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz`
- SHA-256: `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec`
- Compressed size: 2,558,118 bytes.

Recorded parser results:
- 62,391 JSONL records: 62,376 image-level and 15 dataset-level.
- 17 distinct source labels across the combined records.
- 45 distinct licence strings.
- All records have a non-empty licence string and URL.
- 31,481 image-level records lack `license_url`; 376 lack author; 97 lack credit.
- Image-level records cover nine source labels; eight additional declared sources appear only as dataset-level entries.
- Two publisher-declared artwork-source categories are absent from the archive's source records.

Important limitation: the publisher's NOTICE describes the archive as attributions for CC BY and CC BY-SA material. Therefore, the archive's smaller record count does not by itself prove the other training records are unlicensed or unused. Conversely, a licence string or URL in the archive does not prove that the source terms permitted model training or commercial deployment.

## 4. Additional publisher metadata located

The project's 2026-12-24 public-source reconciliation records:
- A separate labels-only dataset is described as having approximately 514k rows and per-record provenance fields including SHA-256, source, subset, source ID, source URL, licence, author, synthetic flag, generator, label origin, dataset version and source run.
- The synthetic-data release metadata was reported to contain 244,713 rows marked as included in the s1-v5.1 training split, compared with 248,517 synthetic/rendered images in the model-card declaration: a 3,804-record difference.
- The synthetic release metadata references multiple generator families and licence/notice types, including Apache-2.0, CreativeML OpenRAIL++-M and SDXL fine-tunes whose notices were not declared in the reviewed metadata.

The complete immutable labels-only record export, a complete generator-to-training-record mapping, and an explanation for the 3,804-record difference have not been independently obtained or validated. The gated synthetic dataset's image content was not accessed or downloaded.

## 5. Public-source cross-check and version caution

The currently indexed Nano model-card landing page has surfaced v0.9-preview text, while the project's pinned artifact and the publisher's 2026-12-22 reply identify v0.10-preview. A related publisher model-family page for the v0.10-preview Small variant repeats the 514,070 / 248,517 / 265,553 counts and describes the related labels-only and gated synthetic datasets. That related Small card is corroborative context only; it is not substituted for exact Nano revision evidence.

This version discrepancy is retained as an evidence-quality issue. The exact pinned revision and publisher reply remain the controlling project references for the model file; the public landing page should not be used alone to infer the exact Nano v0.10 training run.

## 6. Rights questions still unanswered

1. Exact source/subset counts for the pinned s1-v5.1-nano run, reconciled to 514,070.
2. The legal basis and applicable terms for training on each source and subset, including commercial deployment of the resulting weights.
3. The publisher's rights basis for non-redistributed copyrighted artwork and any fair-use research frames; non-redistribution is not itself proof of lawful training.
4. Whether the attribution archive is complete for every record requiring attribution, and how missing licence URLs, authors and credits are handled.
5. Whether any non-commercial or other restricted material was used; in particular, clarification of the possible NC licence entry recorded in the ISIC dataset-level metadata.
6. Complete generator names, versions, model licences, notices and any fine-tune restrictions for all synthetic records.
7. Reconciliation of 248,517 declared synthetic records against the 244,713 rows reported for the s1-v5.1 split.
8. Whether any per-image or source-specific terms impose attribution, share-alike, opt-out, privacy, publicity or other downstream conditions.
9. Whether the publisher's evidence and answers apply to the exact immutable Nano revision and training run, rather than a related Small/Large model or later run.

## 7. Contact and response status

A consolidated request was sent from the project mailbox to `optout@notsocompany.com` on 2026-12-26. It asks for the exact revision's dataset inventory, training permissions, clarification of the credits discrepancy, synthetic-data provenance, third-party restrictions and written confirmation. The Gmail thread contains the sent request and the earlier publisher redistribution reply; no substantive response to the new rights questions was present in the mailbox review on 2026-12-26.

An earlier attempt to reply to a Hugging Face notification address bounced because that notification address was not a valid mail destination. The later request to the publisher's opt-out contact is the valid sent request recorded above.

## 8. Required closure evidence

The most efficient closure package from the publisher would be:
- a signed or otherwise authenticated rights/provenance statement tied to the exact revision and training-run ID;
- a complete machine-readable source manifest with per-record identifiers, source URLs, licences, synthetic/generator flags and source-run membership;
- an exact count reconciliation for all real and synthetic records;
- the terms/permissions relied upon for each source and generator, including any exceptions and opt-out handling;
- a clear statement of any known non-commercial, share-alike, attribution, redistribution or other downstream restrictions.

Then an appropriately qualified independent reviewer should validate a sample of source records and assess the relevant licence questions, including share-alike and any potentially non-commercial material.

## 9. Decision

- Model-weight redistribution permission: **EVIDENCED**.
- Publisher-declared training inventory: **DOCUMENTED, NOT INDEPENDENTLY VERIFIED**.
- Credits archive: **PARSED AND RECONCILED AS AN ATTRIBUTION INVENTORY; NOT PROOF OF COMPLETE TRAINING PROVENANCE**.
- Synthetic provenance and count reconciliation: **OPEN**.
- Source-level training rights: **OPEN**.
- Independent rights review: **OPEN**.
- `training_data_cleared`: **false**.
- `public_distribution_authorized`: **false**.

No dataset pixels were acquired in this evidence-collection step. No rights, permissions, licences or legal conclusions have been inferred or fabricated.

## 10. Sources

Project records:
- `manifests/notsosafety-nano-v5.1.json`
- `extension/model_provenance.json`
- `LB02_TRAINING_DATA_CREDITS_AUDIT.md`
- `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`
- `legal-review/FOUR_OPEN_BLOCKERS_PUBLIC_SOURCE_EVIDENCE.md`

Publisher sources:
- Exact pinned model revision: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Publisher redistribution reply: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Publisher labels-only dataset: https://huggingface.co/datasets/NotSoCompany/notsosafety-dataset-vision-images-labels
- Publisher synthetic-data dataset listing (gated; no image data accessed): https://huggingface.co/datasets/NotSoCompany/notsosafety-vision-media-images-synthetic
- Related v0.10-preview Small model card (corroborative context only): https://huggingface.co/NotSoCompany/notsosafety-vision-small

General legal-information reference:
- U.S. Copyright Office, How to Obtain Permission: https://www.copyright.gov/circs/m10.pdf
