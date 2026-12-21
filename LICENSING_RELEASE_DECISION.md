# Licensing Release Decision — PornGuard AI

**Checked:** 21 December 2026  
**Status:** Model-level licence evidence is positive. **Public distribution is not authorized.**  
**Scope:** Engineering evidence record; not legal advice or a legal opinion.

## 1. Model-level finding

The current NotSoCompany NotSoSafety Nano model card identifies release
v0.10-preview / training run s1-v5.1-nano, declares Apache-2.0, and states
that the model is free for commercial use under that licence.

Selected artifact:

- Publisher: NotSoCompany
- Repository: NotSoCompany/notsosafety-vision-nano
- Release: v0.10-preview
- Training run: s1-v5.1-nano
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19,870,256 bytes
- Publisher-declared licence: Apache-2.0
- Publisher-declared commercial use: permitted

The selected revision's Apache-2.0 LICENSE, NOTICE and CREDITS archive are
preserved under extension/third_party_licenses/notsosafety/. Apache-2.0
redistribution requires, among other things, supplying a copy of the licence
and preserving applicable notices and attribution material. The final package
must be checked against those conditions.

This finding means the publisher's published model-level licence provides a
strong basis for use and redistribution of the selected weights, subject to
the licence terms. It is not an independent legal opinion, a warranty, or
clearance of every other component in PornGuard AI.

## 2. Training-data provenance

The publisher's model card describes the training sources and says the
attribution archive covers CC BY / CC BY-SA / CC0 source material. It also
describes copyrighted artwork and fair-use research frames as not being
redistributed with the model.

PornGuard AI has not independently audited the training-data source chain,
permissions or every upstream right. The record therefore remains:

- training_data_cleared: false
- training_data_review_status: not_independently_audited

Do not set this field to true without documented review evidence. A published
model licence and publisher-provided provenance are relevant evidence, but
they are not the same thing as an independent upstream rights audit.

## 3. PornGuard AI source and other components

PornGuard AI source code remains under GNU AGPL-3.0. The project must preserve
the licence and comply with the obligations that apply to the actual combined
work and distribution method, including corresponding-source and notice
requirements where applicable. The precise distribution analysis requires
qualified review.

The third-party inventory includes ONNX Runtime Web, its bundled runtime
notices, the Public Suffix List, and the upstream sources used to build the
domain rules. Those exact package contents and notices still require final
reconciliation.

## 4. NudeNet

NudeNet is excluded from the selected active provider and current distribution
profiles. Its unresolved model-specific licensing question is not a dependency
of the selected NotSoSafety path. Do not reintroduce NudeNet without a separate
rights review.

## 5. Ownership and distribution status

Contractor and contributor ownership/redistribution rights have not yet been
verified from complete written agreements and contribution provenance.

Therefore:

- Model licence evidence: **positive**.
- Model Apache-2.0 notice packaging: **implemented; verify in final ZIP**.
- Training-data upstream review: **pending**.
- Complete third-party audit: **pending**.
- AGPL combined-work/source obligations review: **pending**.
- Contractor/contributor ownership review: **pending**.
- Public distribution authorization: **false**.

The model-backed build is a review candidate only. The builder must carry
MODEL_DISTRIBUTION_STATUS.json stating that public distribution is not
authorized. No store upload, public release, or commercial launch is approved
by this document.

---

## Sprint 28 update

### NotSoSafety model rights
- Pinned revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Apache-2.0 LICENSE, NOTICE and CREDITS.jsonl.gz preserved under extension/third_party_licenses/notsosafety/.
- Publisher grant covers redistribution subject to Apache-2.0 conditions; independent legal confirmation pending.
- Training data not independently audited; training_data_cleared remains false.

### OISD and StevenBlack
- StevenBlack: MIT licence present; upstream revision not individually pinned; status PENDING INDEPENDENT REVIEW.
- oisd: GPL-3.0 documented; exact snapshot not pinned; status BLOCKED pending GPL compatibility review.

### Other dependencies
- ONNX Runtime Web 1.31.1: MIT, cleared.
- Emscripten and musl: exact upstream identities not established; status PENDING INDEPENDENT REVIEW.
- Public Suffix List: MPL-2.0, cleared.
- Icons and packaged assets: status PENDING INDEPENDENT REVIEW.

### AGPL and source obligations
- Root and packaged licence files present. Corresponding source availability requires qualified review.
- Source-availability and notice checklist per profile recorded in THIRD_PARTY_LICENSE_AUDIT.md.

### Final decision
- Model-free package: NO-GO (pending rights, privacy, ownership, legal review).
- Model-backed package: NO-GO (pending rights, privacy, ownership, legal review).
- Public distribution authorization remains false.
