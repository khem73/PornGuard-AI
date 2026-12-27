# NotSoSafety Nano training-data rights audit

Date: 2026-12-27  
Scope: exact model artifact selected by `model_approval.json`:
- Repository: `NotSoCompany/notsosafety-vision-nano`
- Publisher revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Training run recorded by this project: `s1-v5.1-nano`
- ONNX artifact: `onnx/notsosafety-vision-nano.fp32.onnx`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`

## Findings

### 1. Weight-file redistribution evidence is separate and positive

The project has a publisher-written clarification recorded in `model_approval.json` dated 2026-12-22. It covers the pinned v0.10-preview ONNX export, Apache-2.0 redistribution in browser extensions (including paid extensions), and required LICENSE/NOTICE notices.

This supports the model-file redistribution question. It does not grant rights to the images or other source material used to train the model. The publisher's own clarification expressly limits its scope in this way.

### 2. Training-data clearance is not established

The project's earlier V027 rights ledger records that NotSoSafety's disclosed training sources included material from e621 and Danbooru, with the publisher relying on fair-use claims rather than a licence from the artists. It also records generated-image sources whose generators did not declare a licence, alongside a subset of licensed sources represented in attribution records.

The publisher's current v0.10-preview model-family documentation for the Small model describes a 514,070-image corpus, including synthetic/rendered images and real images from multiple named sources, and says copyrighted art and fair-use research frames are not redistributed. Attribution records cover CC BY, CC BY-SA and CC0 sources. Those statements describe the publisher's position and partial attribution; they are not a grant from every relevant rights holder.

The public Nano model page currently exposed to this audit does not provide a per-image rights manifest for the exact `s1-v5.1-nano` training run. The project therefore cannot independently map every training item to a licence, permission, public-domain status, or other documented legal basis. Do not assume that the Small model's corpus breakdown is a complete item-level manifest for Nano.

### 3. Required evidence to change the flag

The following primary evidence is still missing for the exact Nano training run:

1. A complete source/dataset inventory tied to `s1-v5.1-nano`, including dataset versions, item counts, and lineage from teacher to student.
2. For each source, the applicable licence/permission or other documented legal basis, including any restrictions on model training and commercial deployment.
3. Written confirmation from the publisher identifying any sources used under a fair-use position and explaining whether the publisher grants any rights it actually controls. A publisher cannot grant rights it does not own.
4. A documented treatment of opt-outs, removals, and downstream model-version effects.
5. Independent review of the exact evidence and intended distribution route before any clearance decision.

An attribution file, Apache-2.0 model-weight licence, model checksum, synthetic CI run, or publisher statement that source images are not redistributed does not replace these items.

## Decision

- `model_licence_verified`: supported for the exact ONNX artifact by the recorded publisher confirmation and pinned notices.
- `training_data_cleared`: **false — unresolved**.
- `public_distribution_authorized`: **false — unresolved**.

No flag has been changed. This is an evidence audit, not a legal opinion or release authorization.

## Primary references

- Exact model repository: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Publisher training-data source page: https://notsosafety.com/sources
- Publisher's written model-redistribution clarification recorded in `model_approval.json`: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Project's prior dated rights ledger: `V027_CURRENT_MODEL_RIGHTS_STATUS.md`
- Project's separate provider release-gate specification: `V027_PROVIDER_RELEASE_GATES.md`

## Addendum — public model-version reconciliation (2026-12-27)

A fresh public-source check found a version/provenance mismatch that must be
resolved before treating the exact Nano training lineage as established:

- The currently exposed public Nano model card identifies the published Nano
  artifact as `v0.9-preview`, training run `s1-v3-nano-convnext`, and describes
  the earlier 493,051-image corpus.
- The currently exposed public Small model card identifies `v0.10-preview`
  and `s1-v5.1-small`, and describes a 514,070-image corpus. It does not
  identify the Nano run `s1-v5.1-nano` as an independently documented public
  artifact or provide that Nano run's item-level manifest.
- The project's `model_approval.json` records Nano `v0.10-preview`, revision
  `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`, and the FP32 ONNX hash
  `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
  This project record and the publisher's written redistribution clarification
  are positive evidence for the selected model-file redistribution claim, but
  the current public Nano card does not independently reconcile that revision
  with the public v0.9 Nano release.

Required publisher clarification: confirm that the exact revision and ONNX
hash above are genuinely the publisher's v0.10-preview Nano artifact; provide
the exact `s1-v5.1-nano` training run identifier, teacher revision, source
inventory and dataset versions; and explain how that run relates to the
published `s1-v5.1-small` corpus. Until that primary evidence is supplied,
do not transfer the Small corpus disclosures to Nano or claim Nano's exact
training-data provenance is verified.

Primary public references checked on 2026-12-27:
- https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- https://huggingface.co/NotSoCompany/notsosafety-vision-small

This addendum does not change `training_data_cleared` or
`public_distribution_authorized`; both remain false.
