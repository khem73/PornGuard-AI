# NotSoSafety publisher redistribution confirmation

**Recorded:** 22 December 2026  
**Project:** PornGuard AI  
**Component:** NotSoSafety Vision Nano v0.10-preview, FP32 ONNX export

## Primary evidence

A publisher response was received by email notification for the comment by Dan Soul (@cakedan) on the official Hugging Face discussion:

- Discussion: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1
- Exact comment: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Pinned release: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5

The reply states that the Vision Nano v0.10-preview ONNX export may be bundled in a publicly distributed browser extension, including a paid extension; that the ONNX exports are under the same Apache-2.0 licence as the original weights; and that the publisher charges no royalties, requires no separate approval, and imposes no additional restriction on commercial use of the scores and labels.

The reply expressly says the same terms apply to the FP32 export.

## Exact artifact used by PornGuard AI

| Field | Value |
|---|---|
| Release | v0.10-preview |
| Repository revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` |
| Artifact | `onnx/notsosafety-vision-nano.fp32.onnx` |
| Size | 19,870,256 bytes |
| SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` |
| Declared licence | Apache-2.0 |

These identity values match the pinned model recorded in `model_approval.json` and `extension/model_provenance.json`.

## Publisher's packaging instructions

For an unchanged model copy:

1. Include the complete `LICENSE` from the pinned release.
2. Retain the matching `NOTICE`.
3. The publisher says `CREDITS.jsonl.gz` need not be bundled when distributing only the model; the pinned release files may be linked so users can find the attribution archive.
4. Other bundled libraries, including ONNX Runtime, retain their own licence and notice requirements.
5. If model files are changed, prominently identify the changed files and retain applicable notices.

The project currently retains the pinned `CREDITS.jsonl.gz` archive in its provenance inventory. The publisher's statement means it is not a mandatory packaging item for model-only redistribution; it does not require us to remove an already retained attribution file.

## Explicit limits of the confirmation

The publisher also states that the model licence does not grant rights to the underlying training images and that it cannot guarantee clearance of third-party rights for every use. The publisher says it imposes no additional training-data terms on redistribution of the weights, but this does not establish that every underlying image was separately licensed or that every third-party right is cleared.

Accordingly:

- **Model-weight commercial redistribution permission:** publisher written confirmation received for the exact pinned FP32 artifact.
- **Training-data / underlying-image rights:** not independently audited; remains a separate review item under LB-02.
- **Combined PornGuard AI package:** project-wide licence, contributor ownership, privacy, security and store review remain separate.
- **Public distribution authorization:** remains false until all project-level gates are addressed.

This record preserves the publisher's statement and its stated limits. It is not an independent legal opinion and does not authorize release of the complete PornGuard AI package.
