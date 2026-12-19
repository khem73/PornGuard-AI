# PornGuard AI V037.1 — Final Evidence Matrix

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Report date: 2026-12-19

## 1. Build and artifact evidence

| Check | Result | Type | Command / source |
|---|---|---|---|
| Reproducible build | PASS (byte-identical) | Fresh | `python build.py zip --profile public` (twice) |
| Frozen package SHA-256 | 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee | Fresh | `sha256sum dist/pornguard-ai-0.14.1-public-beta.zip` |
| build.py check --profile public | PASS | Fresh | `python build.py check --profile public` |
| Artifact validator | 39 PASS, 0 FAIL | Fresh | `python tools/public_beta_artifact_test.py` |
| Negative archive cases | 16 PASS, 0 FAIL (15 rejected + 1 accepted) | Fresh | `python tools/public_beta_artifact_test_cases.py` |
| ZIP member count | 47 | Fresh | build manifest |
| Forbidden public assets | None present | Fresh | artifact test |

## 2. Node and required-file tests

| Test | Result | Type | Command |
|---|---|---|---|
| signed_update | 24/24 PASS | Fresh (inherited labels retained) | `node tools/signed_update_test.mjs` |
| model_free_bg | 33/33 PASS | Fresh | `node tools/model_free_bg_test.mjs` |
| content | 136/136 PASS | Fresh | `node tools/content_test.mjs` |
| rules | 83/83 PASS | Fresh | `node tools/rules_test.mjs` |
| Required-file tests | 63/63 PASS | Fresh | `python tools/build_required_files_test.py` |
| Model-free build tests | 63/63 PASS | Fresh | `python tools/model_free_build_test.py` |

## 3. Browser tests

| Suite | Result | Type | Notes |
|---|---|---|---|
| Edge smoke | PASS | Inherited from V036 | Identical extension code |
| Edge status | 18/18 PASS | Inherited from V036 | Same |
| Edge hardening | 25/25 PASS | Inherited from V036 | Same |
| Edge keyword acceptance | 22/22 PASS | Inherited from V036 | Same |
| Edge content acceptance | 16/16 PASS | Inherited from V036 | Same |
| Edge model-free | 20/20 PASS | Inherited from V036 | Same |
| Edge lifecycle | 22/22 PASS | Inherited from V036 | Same |
| Edge Shorts/Reels acceptance | 56/56 PASS, platform verification PARTIAL | Inherited from V036 | YouTube, Instagram, Facebook; verification PARTIAL |
| Website acceptance | BLOCKED | Blocked | Corporate proxy policy; run on 2026-12-19: 122 PASS, 19 FAIL (all `blocked: None`) |

No inherited result is reported as a fresh V037 browser test. Website acceptance is not reported as PASS.

## 4. CI evidence

| Run | Event | HEAD | Result | URL |
|---|---|---|---|---|
| 50504375646 | push | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504375646 |
| 50504380102 | pull_request | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504380102 |

CI artifact: https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17316008591/zip (pornguard-ai-public-beta, 30-day retention).

No workflow run exists for commit 30afa494d0906f7d8d1da276fba44312599d16ea. Cause: `release/v037.1-final-submission-clearance` was not listed in `.github/workflows/public-beta-ci.yml` triggers. The branch has been added to both `push` and `pull_request` triggers. A run will occur on the next push or PR.

Earlier runs 50504160630 and 50504146238 are historical only.

## 5. Third-party rights evidence

| Component | Licence | Status | Evidence |
|---|---|---|---|
| PornGuard AI source | AGPL-3.0 | VERIFIED | LICENSE |
| Public Suffix List | MPL-2.0 | VERIFIED | pinned commit d55ac0cf; SHA-256 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2 |
| StevenBlack/hosts porn-only | MIT plus upstream | BLOCKED on provenance | V0371_STEVENBLACK_PROVENANCE_REPORT.md; domain set stable (76,838); file hash not matched; licence text SHA-256 8fea4b3d... |
| oisd nsfw | GPL-3.0 | BLOCKED on provenance | V0371_OISD_PROVENANCE_REPORT.md; licence text exact match (3972dc97...); current feed does not match shipped data |
| Curated block list | AGPL-3.0 | VERIFIED | Original work |
| Icons | AGPL-3.0 | VERIFIED | Original work |
| NudeNet / ONNX Runtime | Excluded | VERIFIED ABSENT | Artifact test confirms absence |

## 6. Store and policy evidence

| Item | Result | Evidence |
|---|---|---|
| Store listing | Revised (pending owner approval) | V0371_REVISED_STORE_LISTING.md |
| Privacy policy | Prepared, placeholders remain | release/edge-addons/privacy-policy.md; store/privacy.html (discrepancy noted) |
| Single purpose | Prepared | release/edge-addons/single-purpose.md |
| Permissions | Justified | release/edge-addons/permissions-justification.md |
| Remote code declaration | No remote code | release/edge-addons/remote-code-declaration.md |
| Data usage declaration | No data collected | release/edge-addons/data-usage-declaration.md |
| Certification notes | Prepared | release/edge-addons/EDGE_CERTIFICATION_TESTING_NOTES.md |
| Microsoft policy compatibility | UNCERTAIN / NO-GO | V037_EDGE_ADDONS_POLICY_AUDIT.md; V0371_MICROSOFT_CLARIFICATION_FINAL_DRAFT.md |
| Screenshots | Neutral, 2 provided | release/edge-addons/screenshots/ |

## 7. Privacy evidence

| Item | Status | Evidence |
|---|---|---|
| No telemetry | SUPPORTED | V0371_PRIVACY_EVIDENCE_REPORT.md |
| No data upload | SUPPORTED | remoteSourceUrl() returns "" |
| No remote code | SUPPORTED | CSP script-src 'self' |
| No remote blocklist update | SUPPORTED | refreshBlocklist() disabled |
| No AI in public build | SUPPORTED | Model, ORT, offscreen removed |
| No model download | SUPPORTED | Artifact test 39 PASS |
| Local storage only | SUPPORTED | chrome.storage.local |
| store/privacy.html media memory | DISCREPANCY | Does not match public build |

## 8. Provenance hashes

- Frozen package: `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`
- adult.json: `e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c` (501,245 domains)
- StevenBlack current file: `837229aecef3baa4f3f9ab3e30643bdda31440f887afe12187c4ebc342c60331` (76,838 domains)
- oisd current feed: `0843f4dd4863cdf8dcdf600cf6b1d25ef5f2efc2317d2ec4deba8f938a63bee5` (version 202612191508, 454,276 entries)
- oisd licence text: `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986` (matches shipped)
- blocklist.txt: `f30d62d85cebf6b8bd31a7bc1c70c1e1da473efa84abc70dfeef0f0cf439d914`
- Public Suffix List: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2` (commit d55ac0cf)

## 9. Verdicts per production gate

| Gate | Verdict | Reason |
|---|---|---|
| Engineering readiness | CONDITIONAL | Build, artifact, Node and required-file checks pass; Edge browser evidence is inherited; website acceptance is blocked. |
| Third-party rights readiness | CONDITIONAL | Licences present and compatible; StevenBlack and oisd upstream revisions not pinned. |
| Microsoft policy readiness | NO-GO | Compatibility for a content blocker naming adult content is UNCERTAIN; no Microsoft response. |
| Listing and privacy readiness | CONDITIONAL | Listing revised; privacy discrepancy found; owner-supplied URLs and details missing. |
| Distribution readiness | NO-GO | External clearance items unresolved; no owner approval for submission. |<|end|><|start|>write_file to=assistant<|channel|>analysis <|constrain|>xml<|message|><rfl:parameter name="path">
guardian/V0371_FINAL_EVIDENCE_MATRIX.md","content">
# PornGuard AI V037.1 — Final Evidence Matrix

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Report date: 2026-12-19

## 1. Build and artifact evidence

| Check | Result | Type | Command / source |
|---|---|---|---|
| Reproducible build | PASS (byte-identical) | Fresh | python build.py zip --profile public (twice) |
| Frozen package SHA-256 | 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee | Fresh | sha256sum dist/pornguard-ai-0.14.1-public-beta.zip |
| build.py check --profile public | PASS | Fresh | python build.py check --profile public |
| Artifact validator | 39 PASS, 0 FAIL | Fresh | python tools/public_beta_artifact_test.py |
| Negative archive cases | 16 PASS, 0 FAIL (15 rejected + 1 accepted) | Fresh | python tools/public_beta_artifact_test_cases.py |
| ZIP member count | 47 | Fresh | build manifest |
| Forbidden public assets | None present | Fresh | artifact test |

## 2. Node and required-file tests

| Test | Result | Type | Command |
|---|---|---|---|
| signed_update | 24/24 PASS | Fresh (inherited labels retained) | node tools/signed_update_test.mjs |
| model_free_bg | 33/33 PASS | Fresh | node tools/model_free_bg_test.mjs |
| content | 136/136 PASS | Fresh | node tools/content_test.mjs |
| rules | 83/83 PASS | Fresh | node tools/rules_test.mjs |
| Required-file tests | 63/63 PASS | Fresh | python tools/build_required_files_test.py |
| Model-free build tests | 63/63 PASS | Fresh | python tools/model_free_build_test.py |

## 3. Browser tests

| Suite | Result | Type | Notes |
|---|---|---|---|
| Edge smoke | PASS | Inherited from V036 | Identical extension code |
| Edge status | 18/18 PASS | Inherited from V036 | Same |
| Edge hardening | 25/25 PASS | Inherited from V036 | Same |
| Edge keyword acceptance | 22/22 PASS | Inherited from V036 | Same |
| Edge content acceptance | 16/16 PASS | Inherited from V036 | Same |
| Edge model-free | 20/20 PASS | Inherited from V036 | Same |
| Edge lifecycle | 22/22 PASS | Inherited from V036 | Same |
| Edge Shorts/Reels acceptance | 56/56 PASS, platform verification PARTIAL | Inherited from V036 | YouTube, Instagram, Facebook; verification PARTIAL |
| Website acceptance | BLOCKED | Blocked | Corporate proxy policy; run on 2026-12-19: 122 PASS, 19 FAIL (all blocked: None) |

No inherited result is reported as a fresh V037 browser test. Website acceptance is not reported as PASS.

## 4. CI evidence

| Run | Event | HEAD | Result | URL |
|---|---|---|---|---|
| 50504375646 | push | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504375646 |
| 50504380102 | pull_request | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504380102 |

CI artifact: https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17316008591/zip (pornguard-ai-public-beta, 30-day retention).

No workflow run exists for commit 30afa494d0906f7d8d1da276fba44312599d16ea. Cause: release/v037.1-final-submission-clearance was not listed in .github/workflows/public-beta-ci.yml triggers. The branch has been added to both push and pull_request triggers. A run will occur on the next push or PR.

Earlier runs 50504160630 and 50504146238 are historical only.

## 5. Third-party rights evidence

| Component | Licence | Status | Evidence |
|---|---|---|---|
| PornGuard AI source | AGPL-3.0 | VERIFIED | LICENSE |
| Public Suffix List | MPL-2.0 | VERIFIED | pinned commit d55ac0cf; SHA-256 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2 |
| StevenBlack/hosts porn-only | MIT plus upstream | BLOCKED on provenance | V0371_STEVENBLACK_PROVENANCE_REPORT.md; domain set stable (76,838); file hash not matched; licence text SHA-256 8fea4b3d... |
| oisd nsfw | GPL-3.0 | BLOCKED on provenance | V0371_OISD_PROVENANCE_REPORT.md; licence text exact match (3972dc97...); current feed does not match shipped data |
| Curated block list | AGPL-3.0 | VERIFIED | Original work |
| Icons | AGPL-3.0 | VERIFIED | Original work |
| NudeNet / ONNX Runtime | Excluded | VERIFIED ABSENT | Artifact test confirms absence |

## 6. Store and policy evidence

| Item | Result | Evidence |
|---|---|---|
| Store listing | Revised (pending owner approval) | V0371_REVISED_STORE_LISTING.md |
| Privacy policy | Prepared, placeholders remain | release/edge-addons/privacy-policy.md; store/privacy.html (discrepancy noted) |
| Single purpose | Prepared | release/edge-addons/single-purpose.md |
| Permissions | Justified | release/edge-addons/permissions-justification.md |
| Remote code declaration | No remote code | release/edge-addons/remote-code-declaration.md |
| Data usage declaration | No data collected | release/edge-addons/data-usage-declaration.md |
| Certification notes | Prepared | release/edge-addons/EDGE_CERTIFICATION_TESTING_NOTES.md |
| Microsoft policy compatibility | UNCERTAIN / NO-GO | V037_EDGE_ADDONS_POLICY_AUDIT.md; V0371_MICROSOFT_CLARIFICATION_FINAL_DRAFT.md |
| Screenshots | Neutral, 2 provided | release/edge-addons/screenshots/ |

## 7. Privacy evidence

| Item | Status | Evidence |
|---|---|---|
| No telemetry | SUPPORTED | V0371_PRIVACY_EVIDENCE_REPORT.md |
| No data upload | SUPPORTED | remoteSourceUrl() returns "" |
| No remote code | SUPPORTED | CSP script-src 'self' |
| No remote blocklist update | SUPPORTED | refreshBlocklist() disabled |
| No AI in public build | SUPPORTED | Model, ORT, offscreen removed |
| No model download | SUPPORTED | Artifact test 39 PASS |
| Local storage only | SUPPORTED | chrome.storage.local |
| store/privacy.html media memory | DISCREPANCY | Does not match public build |

## 8. Provenance hashes

- Frozen package: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- adult.json: e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c (501,245 domains)
- StevenBlack current file: 837229aecef3baa4f3f9ab3e30643bdda31440f887afe12187c4ebc342c60331 (76,838 domains)
- oisd current feed: 0843f4dd4863cdf8dcdf600cf6b1d25ef5f2efc2317d2ec4deba8f938a63bee5 (version 202612191508, 454,276 entries)
- oisd licence text: 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986 (matches shipped)
- blocklist.txt: f30d62d85cebf6b8bd31a7bc1c70c1e1da473efa84abc70dfeef0f0cf439d914
- Public Suffix List: 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2 (commit d55ac0cf)

## 9. Verdicts per production gate

| Gate | Verdict | Reason |
|---|---|---|
| Engineering readiness | CONDITIONAL | Build, artifact, Node and required-file checks pass; Edge browser evidence is inherited; website acceptance is blocked. |
| Third-party rights readiness | CONDITIONAL | Licences present and compatible; StevenBlack and oisd upstream revisions not pinned. |
| Microsoft policy readiness | NO-GO | Compatibility for a content blocker naming adult content is UNCERTAIN; no Microsoft response. |
| Listing and privacy readiness | CONDITIONAL | Listing revised; privacy discrepancy found; owner-supplied URLs and details missing. |
| Distribution readiness | NO-GO | External clearance items unresolved; no owner approval for submission. |
