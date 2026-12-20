# Owen XS Risk Register

Date: 20 December 2026
Status: **RESEARCH ONLY**

| ID | Risk | Level | Mitigation / next step |
|---|---|---|---|
| R1 | Training-data rights unresolved (proprietary web-scraped data) | High | Legal review; no distribution until cleared |
| R2 | Weight licence (MIT) not verified against actual file | High | Inspect artifact; verify hash and licence text |
| R3 | Class order unverified; wrong order inverts verdicts | High | Inspect model metadata; add a golden test |
| R4 | Preprocessing mismatch (normalization, channel order) | High | Verify against training code; A/B against reference |
| R5 | Double softmax if model already outputs probabilities | Medium | MITIGATED in code (no softmax applied); real inference verification pending |
| R6 | NSFL collapsed into explicit risk without evaluation | Medium | Governed evaluation; consider `unknown` status until approved |
| R7 | No suggestive class; suggestive_score hardcoded 0 | Medium | Document limitation; evaluate impact on policy |
| R8 | Uncertainty / near-tie handling undefined | Medium | Define threshold and fallback behavior |
| R9 | Letterboxing may not match training crop | Medium | MITIGATED in code (bilinear stretch per README); real verification pending |
| R10 | Edge WASM performance unmeasured | Medium | Benchmark on Edge with real model |
| R11 | Model not registered in production factory (by design) | Low | Keep isolated until gates pass |
| R12 | `toTensorFromRGBA` lacks buffer length check | Low | MITIGATED in Sprint 7 (validation added) |
| R13 | Sprint 6 Edge aggregate criterion 22 (3-run set under 5 min) FAIL | Medium | Reconciled as test-harness infrastructure; rerun pending |
| R14 | G1 marked PASS while criterion 22 open | Medium | Corrected to PARTIAL in Sprint 7 |

## Gate status

- G2 (metadata independently verified): NOT VERIFIED (artifact unavailable)
- G3 (provider integration validated): MET (mocked, real provider exercised in Sprint 7)
- G5 (independent accuracy): NOT MET
- G6 (rights established): NOT MET