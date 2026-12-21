# AGPL-3.0 Compliance Review

## Project licence

- Licence: GNU AGPL-3.0 (repository `LICENSE`).
- Status: EVIDENCE FOUND (file present).

## Completed evidence

- Root licence file present. (EVIDENCE FOUND)
- Packaged licence files present in `extension/`. (EVIDENCE FOUND)
- Copyright notices present. (EVIDENCE FOUND)
- Third-party notices shipped: `extension/THIRD_PARTY_NOTICES.md`. (EVIDENCE FOUND)
- SBOMs generated for public, model-backed, and development profiles. (EVIDENCE FOUND)
- Third-party inventory reconciled. (EVIDENCE FOUND)

## Missing evidence

- Modification notices: pending (must be added if source modified). (ACTION REQUIRED)
- Corresponding source availability: pending qualified review. (ACTION REQUIRED)
- Separate licence treatment for model-backed profile: model under Apache-2.0; NOTICE and CREDITS shipped, but independent review pending. (ACTION REQUIRED)
- Transitive runtime component verification against actual staged build. (ACTION REQUIRED)

## Third-party components and licences

| Component | Licence | Evidence |
|---|---|---|
| NotSoSafety vision nano | Apache-2.0 (publisher-declared) | `extension/third_party_licenses/notsosafety/*` |
| ONNX Runtime Web 1.31.1 | MIT | `extension/third_party_licenses/onnxruntime-LICENSE.txt` |
| Emscripten (bundled) | MIT/NCSA-style | `extension/third_party_licenses/emscripten-LICENSE.txt` |
| musl libc (bundled) | MIT | `extension/third_party_licenses/musl-COPYRIGHT.txt` |
| Public Suffix List | MPL-2.0 | `vendor/public_suffix_list/LICENSE` |
| StevenBlack/hosts | MIT (+ upstream) | `extension/third_party_licenses/StevenBlack-hosts-license.txt` |
| OISD | GPL-3.0 | `extension/third_party_licenses/oisd-LICENSE.txt` |
| ONNX format (reference only) | Apache-2.0 | `extension/third_party_licenses/onnx-LICENSE.txt` |

## Distribution and network-use obligations

- AGPL-3.0 network-use and corresponding-source obligations must be reviewed
  against the actual distribution method (browser extension). (REQUIRES INDEPENDENT LEGAL REVIEW)
- Combined work obligations when shipping model weights under Apache-2.0
  alongside AGPL-3.0 source. (REQUIRES INDEPENDENT LEGAL REVIEW)

## Checklist for qualified reviewer

- Completed evidence: root licence, packaged licences, copyright notices, third-party notices, SBOMs, inventory.
- Missing evidence: modification notices, corresponding source plan, transitive component verification.
- Questions: see `legal-review/LEGAL_QUESTIONS_FOR_REVIEWER.md`.

Status: PENDING INDEPENDENT REVIEW. No public distribution authorized.
