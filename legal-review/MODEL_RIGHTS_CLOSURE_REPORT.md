# Model Rights Closure Report

Date: 23 December 2026 (legal and licensing closure update)  
Status: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**; project public distribution NO-GO.

## 1. Publisher clarification response

- Status: **RECEIVED**.
- Source: official Hugging Face discussion comment by Dan Soul (`@cakedan`, NotSoCompany org member), id `6b2a6eb37fbb459844516feb`, https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb.
- Verified from live official page on 23 December 2026.

Publisher confirms public browser-extension redistribution (including paid extensions) under Apache-2.0, no royalties or separate approval, no extra commercial restrictions on scores/labels, same terms for FP32, include full LICENSE and matching NOTICE, CREDITS may be linked rather than bundled for model-only redistribution. Publisher states the licence does not grant rights to underlying images and cannot guarantee third-party clearance.

## 2. Exact model artifact

- Model: notsosafety-nano v0.10-preview, training run s1-v5.1-nano.
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- Artifact SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- Size: 19,870,256 bytes.
- Hash verified: YES (official FP32 re-download, official LFS oid, ZIP member, repository record).

## 3. Apache-2.0 and packaging compliance

- Publisher-declared licence: Apache-2.0.
- Official pinned LICENSE present in ZIP and byte-identical: `ae9a9240...`.
- Official NOTICE present in ZIP, unmodified, byte-identical: `16863a9c...`.
- CREDITS archive included and official release reference accessible: `0bcfa6cd...`.
- Model unmodified; no weight replacement.

## 4. Status correction

- LB-01: **`PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`**. Commercial redistribution permission is closed as a permission question for this exact artifact and is not unresolved.
- LB-02: **UNRESOLVED** — training-data provable rights chain not independently audited; `training_data_cleared=false`.

## 5. Remaining project-level blockers

- Packaged notices lack StevenBlack six-input attribution table (LB-04 condition).
- AGPL corresponding source and modification notice not yet executed in package (LB-05, LB-06).
- Combined-work/notice conditions and OISD data (LB-03, LB-07).
- Contributor/Freebuff commit rights (LB-12, LB-13), AI terms/provenance (LB-08–11, LB-14–17), assets (LB-16), privacy/platform gates (LB-19), public authorization (LB-20).

## 6. Status

- LB-01: `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`
- LB-02: `UNRESOLVED`
- Public distribution: NO-GO; legal flags unchanged.
