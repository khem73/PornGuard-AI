# Model Artifact Verification — NotSoSafety Nano v0.10-preview

Date: 22 December 2026
Sprint: 38
Status: Evidence preparation only. Not legal advice. Not legal clearance. Not distribution authorization.

## 1. Purpose

This document records the verification of the exact NotSoSafety model artifact used by PornGuard AI against the publisher-declared identity, revision, path, hash, and size. It does not treat the publisher's declaration as proof of rights. Public distribution remains NO-GO.

## 2. Expected identity (publisher-declared)

| Field | Expected value | Source |
|---|---|---|
| Publisher | NotSoCompany | model_approval.json, manifests/notsosafety-nano-v5.1.json, extension/model_provenance.json |
| Repository | NotSoCompany/notsosafety-vision-nano | Same |
| Release | v0.10-preview | Same |
| Training run | s1-v5.1-nano | Same |
| Immutable revision | 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 | Same |
| Artifact path (upstream) | onnx/notsosafety-vision-nano.fp32.onnx | Same |
| Declared licence | Apache-2.0 | Same |
| Expected SHA-256 | 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 | Same |
| Expected size | 19,870,256 bytes | Same |

## 3. Actual artifact verification

### 3.1 Source-tree copy

- File: `extension/models/notsosafety-nano.onnx`
- SHA-256 (re-computed 22 December 2026): 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 — MATCHES expected.
- Size (re-computed 22 December 2026): 19,870,256 bytes — MATCHES expected.

### 3.2 Staged model-backed package copy

- File: `dist/staging/model-backed/extension/models/notsosafety-nano.onnx`
- SHA-256 (re-computed 22 December 2026): 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 — MATCHES expected.
- Size (re-computed 22 December 2026): 19,870,256 bytes — MATCHES expected.

### 3.3 Cross-copy consistency

The source-tree copy and the staged package copy are byte-identical (same SHA-256 and size). VERIFIED.

### 3.4 Licence materials (source tree)

| Material | Path | SHA-256 (re-computed) | Size (bytes) | Expected (model_provenance.json) | Result |
|---|---|---|---|---|---|
| LICENSE | extension/third_party_licenses/notsosafety/LICENSE | ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d | 11,284 | ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d / 11,284 | MATCH |
| NOTICE | extension/third_party_licenses/notsosafety/NOTICE | 16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307 | 602 | 16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307 / 602 | MATCH |
| CREDITS.jsonl.gz | extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz | 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec | 2,558,118 | 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec / 2,558,118 | MATCH |

All licence materials match the pinned provenance record. VERIFIED.

### 3.5 Licence materials (staged package)

The same three files exist at `dist/staging/model-backed/extension/third_party_licenses/notsosafety/`. Their hashes were verified in Sprint 37 (LEGAL_CLOSURE_EVIDENCE_BASELINE.md Section 3.2). No change was made this sprint. VERIFIED (presence and hashes).

## 4. What is verified versus publisher-declared

| Item | Status | Basis |
|---|---|---|
| SHA-256 of artifact | VERIFIED | Re-computed on both copies |
| Size of artifact | VERIFIED | Re-computed on both copies |
| Cross-copy identity | VERIFIED | SHA-256 match |
| Licence materials presence and hashes | VERIFIED | Re-computed |
| Publisher identity (NotSoCompany) | PUBLISHER-DECLARED | Not verified as a legal entity |
| Repository identity | PUBLISHER-DECLARED | Not independently verified |
| Release (v0.10-preview) | PUBLISHER-DECLARED | Not independently verified |
| Training run (s1-v5.1-nano) | PUBLISHER-DECLARED | Not independently verified |
| Immutable revision | PUBLISHER-DECLARED | Not independently verified as immutable; cannot be confirmed from the local artifact |
| Artifact path (upstream) | PUBLISHER-DECLARED | Not re-downloaded this sprint; hash match implies the local file is the pinned artifact only if the acquisition script (tools/acquire_notsosafety_model.py) recorded the revision correctly |
| Declared licence (Apache-2.0) | PUBLISHER-DECLARED | Licence text present and standard; rights not independently cleared |
| Base model (timm/convnext_femto.d1_in1k) licence (Apache-2.0) | PUBLISHER-DECLARED | From NOTICE and manifest; not independently verified |
| Distillation source (notsosafety-vision-large) licence (Apache-2.0) | PUBLISHER-DECLARED | From NOTICE; not independently verified |

## 5. Acquisition provenance

- Acquisition script: `tools/acquire_notsosafety_model.py`.
- Recorded revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
- Recorded repository: NotSoCompany/notsosafety-vision-nano.
- Recorded release: v0.10-preview.
- The script verifies SHA-256 and exact size before replacing a verified file. VERIFIED (script logic inspected).
- The script does not verify the immutability of the upstream revision or the legal identity of the publisher. NOT VERIFIED.

## 6. Immutability caveat

The pinned revision is recorded as immutable by the publisher. This project has not independently confirmed that the revision cannot be rewritten, replaced, or removed by the publisher after publication. Hugging Face revisions are mutable by default unless the publisher has explicitly made them immutable. This is an unresolved question for the publisher clarification request (PUBLISHER_CLARIFICATION_EMAIL.md, question 7).

## 7. Conclusion

The local artifact matches the expected SHA-256 and size exactly, on both the source-tree copy and the staged package copy. The licence materials match the pinned provenance record. These are technical verifications only. They do not establish that the publisher has the rights it declares, that the revision is immutable, or that redistribution is permitted. The model and its weights are unchanged. Legal flags unchanged.

Legal flags unchanged: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.
