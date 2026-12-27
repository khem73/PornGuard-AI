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

The current search-indexed Nano model card still presents the default public
Nano page as `v0.9-preview` / `s1-v3-nano-convnext`, while the Small model
card presents `v0.10-preview` / `s1-v5.1-small`. However, review of the
project mailbox recovered a direct publisher reply from Dan Soul
(@cakedan), dated 2026-12-22, that explicitly identifies the **Nano**
`v0.10-preview` release at revision
`2b91a4a71e722fd2029d9a6d06f63022a8750fe5` and confirms both the FP16 and
FP32 ONNX artifact hashes. The FP32 hash, size and revision exactly match the
project's `model_approval.json`. This written publisher confirmation resolves
the artifact-identity/redistribution question; the public default-page search
snippet appears stale or does not expose the pinned release.

The same publisher reply expressly states that the model licence does not
grant rights to underlying images, notes that its sources include artwork used
without artists' licences, and says it cannot guarantee third-party rights
clearance for every use. It therefore does **not** clear training-data rights.

The public Small v0.10-preview card describes 514,070 images and named sources
for `s1-v5.1-small`. It is not an item-level manifest for Nano's
`s1-v5.1-nano` run. Do not assume the Small corpus breakdown is identical to
Nano without a publisher-supplied lineage statement and run-specific inventory.

The project's follow-up request for the exact Nano dataset inventory,
licensing/permissions, credits discrepancies and synthetic-data provenance
was sent to `optout@notsocompany.com` on 2026-12-26. The mailbox search through
2026-12-27 found no response to that request.

### Updated finding

- Exact Nano v0.10-preview artifact identity and publisher-authorized
  commercial redistribution: **supported by direct written publisher reply**.
- Underlying training-image rights and exact Nano run provenance:
  **unresolved**.
- `training_data_cleared`: **false**.
- `public_distribution_authorized`: **false**.

Primary references:
- https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- https://huggingface.co/NotSoCompany/notsosafety-vision-small
- Publisher reply: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

