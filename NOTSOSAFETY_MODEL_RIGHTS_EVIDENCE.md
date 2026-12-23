# NotSoSafety model rights evidence — closure update

Closure phase status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**  
Updated: 23 December 2026

## Pinned artifact

- Publisher: NotSoCompany
- Repository: NotSoCompany/notsosafety-vision-nano
- Release: v0.10-preview
- Training run: s1-v5.1-nano
- Immutable revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Artifact: `onnx/notsosafety-vision-nano.fp32.onnx`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Size: 19,870,256 bytes
- Publisher-declared licence: Apache-2.0

The official FP32 file was re-fetched from the pinned revision on 23 December 2026; SHA-256 and size matched.

## Publisher written confirmation

Official Hugging Face discussion comment by Dan Soul (`@cakedan`, NotSoCompany org member), comment id `6b2a6eb37fbb459844516feb`:

https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

Confirms public redistribution of Vision Nano v0.10-preview ONNX in a public browser extension, including paid extensions; Apache-2.0; no royalties or separate approval; no extra commercial restrictions on scores and labels; same terms for FP32; include full LICENSE and matching NOTICE; CREDITS not required for model-only redistribution. Publisher states the model licence does not grant rights to underlying images and cannot guarantee third-party clearance for every use.

## Required materials (verified in exact ZIP)

| Material | ZIP path | SHA-256 | Size (bytes) | Match |
|---|---|---|---|---|
| LICENSE | `third_party_licenses/notsosafety/LICENSE` | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` | 11,284 | Official byte match |
| NOTICE | `third_party_licenses/notsosafety/NOTICE` | `16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307` | 602 | Official byte match, unmodified |
| CREDITS.jsonl.gz | `third_party_licenses/notsosafety/CREDITS.jsonl.gz` | `0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec` | 2,558,118 | Official byte match, bundled |

Exact ZIP: `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` SHA-256 `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, 89 files. Model member `models/notsosafety-nano.onnx` matches official artifact; no modification.

## Attribution content (NOTICE)

- NotSoSafety Vision (Nano), Copyright 2026 NotSoCompany.
- Distilled from `NotSoCompany/notsosafety-vision-large` (Apache-2.0).
- Fine-tuned on ConvNeXt-Femto backbone (`timm/convnext_femto.d1_in1k`, Apache-2.0).
- Training dataset attributions in `CREDITS.jsonl.gz`.

## Status and limits

- Model commercial redistribution permission: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**.
- Training-data/underlying-image rights: **UNRESOLVED**; publisher qualification preserved; `training_data_cleared=false`.
- Project-level distribution: NO-GO; `public_distribution_authorized=false`.
- See `LEGAL_BLOCKER_CLOSURE_REPORT.md` and `legal-review/MODEL_RIGHTS_EVIDENCE.md`.
