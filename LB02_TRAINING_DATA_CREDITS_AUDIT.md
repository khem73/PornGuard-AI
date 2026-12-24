# LB-02 Training-Data Credits Inventory Audit

Date: 24 December 2026
Scope: the exact NotSoSafety Nano v0.10-preview FP32 candidate provenance file; this is a metadata inventory, not a legal opinion or rights clearance.

## Artifact identity

- Candidate source commit: 3f7ed2d15d2e17e563b24e0a8946e64e2a14a4af
- File: extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz
- SHA-256: 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec
- Compressed size: 2,558,118 bytes
- Decompressed size: 23,408,313 bytes

## Parsed inventory

The gzip JSONL file parsed successfully into 62,391 records:

- 62,376 image-level records
- 15 dataset-level records
- 17 distinct source labels across the combined records
- 45 distinct license strings
- All 62,391 records have a non-empty license field and a non-empty URL field.

Image-level metadata gaps:

- 31,481 of 62,376 image records have no license_url field.
- 376 have no author field.
- 97 have no credit field.
- License strings use 37 distinct forms in the image-level records; these have not been normalized or independently validated against controlling terms.

These are metadata observations only. A missing license_url does not itself prove that a record is unlicensed; a present license string does not prove that the source terms permitted the training use.

## Reconciliation gap

The credits file contains 62,376 image-level records plus 15 dataset-level records. This inventory does not establish that the credits file is exhaustive for the exact s1-v5.1-nano training run, nor does it provide a reconciliation between the full training-set size and the credited records. Counts published for a related model variant must not be assumed to apply to this exact nano revision.

The publisher's model card also describes some copyrighted-art and research-frame sources as non-redistributed. Non-redistribution of images is distinct from establishing the legal basis for training on them and commercially deploying the resulting weights.

## Disposition

**LB-02 remains OPEN.** This audit improves traceability but does not establish the rights chain for the exact training run. Required evidence from the publisher or an independent qualified reviewer remains outstanding:

1. A complete source manifest for training run s1-v5.1-nano, with exact total counts by source, subset, and data category reconciled to the pinned training run.
2. The applicable terms or permissions for each source and any relevant subset, including the basis for commercial model training and commercial deployment.
3. A mapping from non-public/non-redistributed sources to the publisher's rights basis, opt-out process, and any restrictions.
4. Confirmation that the credits file is complete for all sources requiring attribution and an explanation of the missing license URLs/author/credit fields.
5. Confirmation that the evidence applies to the exact immutable revision and FP32 artifact pinned by PornGuard AI.

## Primary references

- Publisher model card: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Publisher's model-redistribution clarification: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

The model-weight redistribution permission is not treated as a grant of rights to the underlying training images. No distribution authorization flag is changed by this audit.
