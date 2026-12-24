# Final Technical Acceptance Report

Last updated: 24 December 2026  
Current status: **AI review-candidate package checks passed in the listed CI run; overall production/public-release qualification remains NO-GO.**

## Current candidate validation — 24 December 2026

Candidate: PornGuard AI 0.16.0 AI-enabled review candidate  
Branch: `work/privacy-evidence-hardening-20261224`  
Commit: `2137f9caff73842846f8400178f91393df42be86`  
GitHub Actions run: https://github.com/khem73/PornGuard-AI/actions/runs/51553244117

| Check | Current result | Evidence / limitation |
|---|---:|---|
| Python/build and exact-package inspection | PASS | Candidate manifest/member hashes and corresponding-source map verified. |
| Chrome exact-ZIP acceptance | 30/30 PASS | Synthetic/benign fixtures; not a classifier accuracy evaluation. |
| Edge exact-ZIP acceptance | 30/30 PASS | Same exact candidate ZIP; synthetic/benign fixtures. |
| Contributor provenance inventory | Present; unresolved | All 11 Freebuff-touched extension paths recorded in candidate and source archive; no ownership or permission finding. |
| Limited browser Network-event capture | 17 sessions; 0 HTTP(S) requests observed | Synthetic extension-page flow only; does not exercise `classifyUrl()` or real-media fetching. |
| Model identity | Pinned hash verified at build | NotSoSafety Vision Nano v0.10-preview FP32; training-data rights remain uncleared. |
| ONNX Runtime identity | Pinned version/hash checks in build | ONNX Runtime Web 1.31.1; package test checks exact external WASM binary identity. |
| Default domain feeds | Excluded from this candidate | No bundled OISD/StevenBlack/default project adult-domain feed; site rules are user-configured. |

Exact candidate ZIP:
- SHA-256: `e345ad6120fd78e56ff5ec8c3858f8db61a88a343eb9ce173f6936820288199a`
- Size: 24,636,720 bytes; 92 files.

Corresponding-source ZIP:
- SHA-256: `770179179985fe3a9e2b35947f179ec976f020f5294d032edc70377c54955a27`
- Size: 2,905,147 bytes; 98 files.

The candidate builder and exact-package tests keep `public_distribution_authorized=false`, `training_data_cleared=false`, and contributor provenance `UNRESOLVED`. These checks establish a reproducible review candidate, not legal clearance or overall production qualification.

### Outstanding technical qualification

- A real media-fetch network test is still required. The current network trace did not call `classifyUrl()`, request a third-party media URL or test redirects/authentication.
- Consent revocation stops protection but does not itself clear the prior media-memory/activity/workload records; the deletion flow is not yet a single, tested operation.
- Runtime memory/CPU and representative performance benchmarks remain unrecorded for this release candidate.
- Real-world precision, recall, false-positive and false-negative rates remain NOT MEASURED.
- Cross-site, browser-video and platform-specific coverage is not established by synthetic fixtures.
- Independent privacy/store review, training-data provenance and legal rights/ownership gates are separate from technical CI and remain open.
- The candidate has no bundled default adult-domain feed; do not describe it as comprehensive domain protection.

## Historical snapshot — 22 December 2026 (superseded where noted)

The following table is retained as a dated Sprint 43 snapshot. Statements in that table about Chrome/Edge candidate acceptance and ONNX Runtime pinning are superseded by the 24 December run above; items not covered by the new run remain open.


## 1. Mandatory checks

| Check | Result | Evidence |
|---|---|---|
| Timeout recovery harness | 14/14 passed | tools/browser_timeout_recovery_report.json |
| Lifecycle memory persistence (browser) | 22/22 passed | tools/browser_lifecycle_report.json |
| Lifecycle memory persistence (memory_test.mjs) | Failed in this environment (invalid-sender harness issue) | tools/memory_test.mjs output |
| Runtime model checksum negative tests | Not re-run this sprint | Not available |
| Chrome AI acceptance | Report exists; not re-run | tools/browser_ai_acceptance_report.json |
| Edge AI acceptance | Not separately verified | Not available |
| Vendored ONNX Runtime pinning | Not pinned (P2) | THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md |
| Memory and CPU measurements | Not recorded | Not available |
| Performance benchmark | Not recorded | Not available |
| Public Suffix List provenance | Present, not version-pinned | extension/vendor/public_suffix_list/LICENSE |
| Video processing behavior | Image-focused; video handling limited | content.js |
| Browser lifecycle recovery | 22/22 passed | tools/browser_lifecycle_report.json |

## 2. Notes on memory_test.mjs failures

The memory_test.mjs failures are caused by an invalid-sender condition in the test harness (chrome.runtime.id check). This is a pre-existing test environment limitation. The browser-based lifecycle report (22/22) covers the same functionality in a real browser. The discrepancy is recorded; it is not waived.

## 3. Technical release qualification

- Mandatory technical tests: PARTIAL.
- All required rights: NOT ESTABLISHED (see FINAL_LEGAL_CLEARANCE_MATRIX.json).
- Technical acceptance: NOT COMPLETE.

## 4. Conclusion

The extension is technically working in key areas (timeout recovery, lifecycle recovery). It is not technically release-qualified because Edge AI acceptance, model checksum negative tests, memory/CPU measurements, performance benchmark, ONNX Runtime pinning and Public Suffix List provenance remain open.
EOF
echo done