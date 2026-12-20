# Model Attribution Requirements — PornGuard AI

Audit date: 20 December 2026

This document states the notices and attribution files that a compliant package
must contain. It is not legal advice.

## 1. Route A — NotSoSafety vision nano (Apache-2.0)

Use only pinned revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` and artifact
`onnx/notsosafety-vision-nano.fp16.onnx`.

### 1.1 Required files

1. **Apache-2.0 licence text**
   - File name: `LICENSE` or `LICENSE.txt`.
   - Content: unmodified Apache License, Version 2.0.
   - Source: publisher `LICENSE` at the pinned revision.

2. **Publisher NOTICE**
   - File name: `NOTICE` or `NOTICES`.
   - Content: a readable copy of the publisher `NOTICE` text, including:
     - `NotSoSafety Vision (Nano)`
     - `Copyright 2026 NotSoCompany (https://notsosafety.com)`
     - Distillation from `NotSoCompany/notsosafety-vision-large` (Apache-2.0).
     - Fine-tuning on `timm/convnext_femto.d1_in1k` (Apache-2.0).
     - Training dataset attributions in `CREDITS.jsonl.gz`.

3. **CREDITS.jsonl.gz**
   - The publisher `NOTICE` points to this file as the attribution record for
     CC BY / CC BY-SA source material.
   - Recommended action: ship the file, or a documented extract, with its hash.
   - If the file is not shipped, document the publisher revision, file hash and
     where the attribution record can be obtained.
   - Written confirmation is needed if the project wants to rely on a reference
     instead of shipping the file.

4. **Model identity record**
   - Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
   - Artifact path: `onnx/notsosafety-vision-nano.fp16.onnx`
   - Artifact SHA-256: `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`
   - Artifact size: 10,200,625 bytes
   - Metadata path: `onnx/notsosafety-vision-nano.json`
   - Metadata SHA-256: `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f`

5. **Base-model notices**
   - `timm/convnext_femto.d1_in1k` (Apache-2.0).
   - `NotSoCompany/notsosafety-vision-large` (Apache-2.0).

### 1.2 Behaviour required by Apache-2.0

- Retain all copyright, patent, trademark and attribution notices.
- Reproduce the `NOTICE` file contents in the package.
- State changes if PornGuard AI modifies the Work or its files.
- PornGuard AI preprocessing code is project code, but if it is derived from the
  publisher's loader or examples, record that fact and the change.
- Do not use NotSoCompany or NotSoSafety trademarks except for reasonable and
  customary origin description.
- Do not add restrictions that conflict with Apache-2.0.
- Do not claim endorsement by NotSoCompany.

### 1.3 Suggested NOTICE text for a future package

```text
NotSoSafety Vision (Nano)
Copyright 2026 NotSoCompany (https://notsosafety.com)

This product includes weights and an ONNX export from
NotSoCompany/notsosafety-vision-nano, revision
2b91a4a71e722fd2029d9a6d06f63022a8750fe5, artifact
onnx/notsosafety-vision-nano.fp16.onnx, SHA-256
f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba.

This product includes software and weights distilled from
NotSoCompany/notsosafety-vision-large (Apache License 2.0) and fine-tuned on
the ConvNeXt-Femto backbone (timm/convnext_femto.d1_in1k) from
huggingface/pytorch-image-models (timm), licensed under the Apache License,
Version 2.0.

Training dataset attributions: attribution records for CC BY and CC BY-SA
licensed source material used in training are shipped alongside this release in
CREDITS.jsonl.gz.
```

### 1.4 Route A must not do

- Do not strip the publisher copyright line.
- Do not remove `CREDITS.jsonl.gz` without written clarification.
- Do not rename or rebrand the model as if it were a PornGuard AI model.
- Do not add a field-of-use restriction that conflicts with Apache-2.0.
- Do not state that training-data rights were independently verified.

## 2. Route B — NudeNet 320n (AGPL-3.0, if ever cleared)

If Route B is ever cleared, the package must contain at least:

1. AGPL-3.0 licence text.
2. A clear PornGuard AI copyright line and year.
3. `THIRD_PARTY_NOTICES.md` with the final NudeNet and Ultralytics notice.
4. The exact NudeNet model licence text or written permission.
5. The corresponding source that legal review identifies as required for the
   weights, or a written statement of what is unavailable and why.
6. Notices for ONNX Runtime Web, Emscripten, musl, Public Suffix List,
   StevenBlack and oisd.
7. A build manifest with exact source, model, runtime and output hashes.
8. A visible source-offer and licence link in the extension UI.
9. A written contribution and ownership record.
10. A legal review record for AGPL and advertising-supported use.

No item above is satisfied today.

## 3. Route C — Desert Ant Labs Moderator

If Route C is used, attribution and notice requirements include:

1. Credit Desert Ant Labs where users can reasonably find it.
2. The credit must name Desert Ant Labs and link to `desertant.com` where the
   medium supports links.
3. Suggested credit text: `Powered by Desert Ant Labs` or
   `On-device AI by Desert Ant Labs`.
4. Keep the licence, copyright and `NOTICE` files and notices in the SDK and
   model files as delivered.
5. Follow any upstream open-source licence notices for Packaged Open-Weight
   Models.
6. Keep the API key and licence handling as required by the terms.
7. Do not redistribute the SDK, models or compiled kernels on their own.
8. Do not use Desert Ant outputs to train a competing model.

## 4. Cross-route requirements

Every route must preserve:

- The project AGPL-3.0 licence for PornGuard AI source code, unless a route's
  licence requires a different handling and the project owner approves it.
- Third-party notices for ONNX Runtime Web, Emscripten, musl, Public Suffix
  List, StevenBlack and oisd.
- Accurate model identity, revision, hash and size records.
- A statement that accuracy is blocked or not run until valid independent
  evidence exists.