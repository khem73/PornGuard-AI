# Licensing Release Decision — PornGuard AI

Date: 20 December 2026

Branch: `feature/licensing-closeout-notsosafety-only`

Status: **Release candidate for review only. Not approved for public distribution.**

This document is a decision record. It is not legal advice.

## 1. Decision

1. NotSoSafety Nano v0.10-preview is published under Apache-2.0.
2. The publisher explicitly states free commercial use.
3. The selected ONNX artifact is identified by immutable revision and SHA-256.
4. Apache licence and notice obligations must be fulfilled.
5. Dataset provenance and individual upstream rights have not been independently
   legally audited.
6. NudeNet is excluded from all distributable builds.
7. The PornGuard AI project remains under AGPL-3.0.
8. The exact source corresponding to the distributed package must remain available.
9. Contractor ownership, contribution rights and remaining third-party notices
   require review.

## 2. Selected model

- Publisher: NotSoCompany
- Repository: NotSoCompany/notsosafety-vision-nano
- Release: v0.10-preview
- Training run: s1-v5.1-nano
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19870256 bytes
- Declared licence: Apache-2.0

## 3. Release boundary

Produce a model-containing release candidate for review only. Do not publish,
submit, merge or claim legal approval. Dataset provenance is not independently
legally audited. Contractor ownership and remaining third-party notices require
review.