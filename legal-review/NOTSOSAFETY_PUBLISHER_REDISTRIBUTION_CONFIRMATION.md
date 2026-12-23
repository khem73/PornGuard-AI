# NotSoSafety publisher redistribution confirmation

**Recorded:** 22 December 2026  
**Closure verification:** 23 December 2026  
**Project:** PornGuard AI  
**Component:** NotSoSafety Vision Nano v0.10-preview, FP32 ONNX export  
**Status:** **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**

## Primary evidence

A publisher response was received in the official Hugging Face discussion:

- Discussion: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1
- Exact comment: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Author: Dan Soul (`@cakedan`), NotSoCompany organization member (`isOrgMember: true` in page data)
- Comment timestamp in page data: `2026-12-22T12:36:03.000Z`
- Pinned release: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5

The reply states that the Vision Nano v0.10-preview ONNX export may be bundled in a publicly distributed browser extension, including a paid extension; that the ONNX exports are under the same Apache-2.0 licence as the original weights; and that the publisher charges no royalties, requires no separate approval, and imposes no additional restriction on commercial use of the scores and labels.

The reply expressly says the same terms apply to the FP32 export: "If you decide to ship FP32 instead, the same terms apply. That file is 19,870,256 bytes and its SHA-256 is `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`."

The publisher also points to its commercial use and redistribution FAQ: https://notsosafety.com/licensing#browser-extensions

## Exact artifact used by PornGuard AI

| Field | Value |
|---|---|
| Release | v0.10-preview |
| Training run | s1-v5.1-nano |
| Repository revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` |
| Artifact | `onnx/notsosafety-vision-nano.fp32.onnx` |
| Size | 19,870,256 bytes |
| SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` |
| Declared licence | Apache-2.0 |
| Re-download verification | Official FP32 file fetched from pinned revision on 2026-12-23; SHA-256 and size matched |

These identity values match the pinned model recorded in `model_approval.json`, `extension/model_provenance.json`, and the verified package ZIP member `models/notsosafety-nano.onnx`.

## Publisher's packaging instructions

For an unchanged model copy:

1. Include the complete `LICENSE` from the pinned release.
2. Retain the matching `NOTICE`.
3. The publisher says `CREDITS.jsonl.gz` need not be bundled when distributing only the model; the pinned release files may be linked so users can find the attribution archive.
4. Other bundled libraries, including ONNX Runtime, retain their own licence and notice requirements.
5. If model files are changed, prominently identify the changed files and retain applicable notices.

Verified in the exact ZIP `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`:

- `third_party_licenses/notsosafety/LICENSE` matches official release byte-for-byte (`ae9a9240...`).
- `third_party_licenses/notsosafety/NOTICE` matches official release byte-for-byte and is unmodified (`16863a9c...`).
- `third_party_licenses/notsosafety/CREDITS.jsonl.gz` is included and byte-identical to official release (`0bcfa6cd...`); the pinned release reference is also accessible.
- Model member matches the official FP32 file (`28618498...`, 19,870,256 bytes); no modification.

## Explicit limits of the confirmation

The publisher states that the model licence does not grant rights to the underlying training images and that the publisher cannot guarantee clearance of third-party rights for every use. The publisher says it imposes no additional training-data terms on redistribution of the weights, but this does not establish that every underlying image was separately licensed or that every third-party right is cleared.

Accordingly:

- **Model-weight commercial redistribution permission:** `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED` for the exact pinned FP32 artifact.
- **Training-data / underlying-image rights:** not independently audited; remains a separate review item under LB-02 (`training_data_cleared=false`).
- **Combined PornGuard AI package:** project-wide licence, contributor ownership, privacy, security and store review remain separate.
- **Public distribution authorization:** remains false until all project-level gates are addressed.

This record preserves the publisher's statement and its stated limits. It is not an independent legal opinion and does not authorize release of the complete PornGuard AI package.
