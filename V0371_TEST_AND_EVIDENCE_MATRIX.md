# PornGuard AI V037.1 — Test and Evidence Matrix

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## 1. Evidence types

- Fresh on V037: run on the V037 candidate or its ZIP.
- Inherited from V036: run on identical extension source before V037. V037 changed
  no extension source code.
- Blocked: not run because of an environment restriction.

No inherited result is reported as a fresh V037 browser test.

## 2. Build and artifact evidence

| Check | Result | Type | Evidence |
|---|---|---|---|
| Reproducible build 1 | 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee | Fresh | build.py |
| Reproducible build 2 | 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee | Fresh | build.py |
| Byte-identical comparison | PASS | Fresh | cmp |
| build.py check --profile public | PASS | Fresh | 2026-12-19 local run |
| Artifact validator | 39 PASS, 0 FAIL | Fresh | tools/public_beta_artifact_test.py |
| Negative archive cases | 16 PASS, 0 FAIL (15 rejected + 1 accepted) | Fresh | tools/public_beta_artifact_test_cases.py |
| ZIP member count | 47 | Fresh | build manifest |
| Forbidden public assets | None present | Fresh | artifact test |

## 3. Node and required-file tests

| Test | Result | Type |
|---|---|---|
| signed_update | 24/24 PASS | Fresh |
| model_free_bg | 33/33 PASS | Fresh |
| content | 136/136 PASS | Fresh |
| rules | 83/83 PASS | Fresh |
| Required-file tests | 63/63 PASS | Fresh |
| Model-free build tests | 63/63 PASS | Fresh |

## 4. Browser tests

| Suite | Result | Type | Notes |
|---|---|---|---|
| Edge smoke | PASS | Inherited from V036 | Identical extension code; V037 changed no source |
| Edge status | 18/18 PASS | Inherited from V036 | Same |
| Edge hardening | 25/25 PASS | Inherited from V036 | Same |
| Edge keyword acceptance | 22/22 PASS | Inherited from V036 | Same |
| Edge content acceptance | 16/16 PASS | Inherited from V036 | Same |
| Edge model-free | 20/20 PASS | Inherited from V036 | Same |
| Edge lifecycle | 22/22 PASS | Inherited from V036 | Same |
| Edge Shorts/Reels acceptance | PASS with PARTIAL platform verification | Inherited from V036 | YouTube, Instagram, Facebook; verification is PARTIAL |
| Website acceptance | BLOCKED | Blocked | Corporate proxy policy (HKLM ProxyMode=fixed_servers, 127.0.0.1:8888); elevation denied |

The V037 candidate contains no extension source change. The inherited Edge
suites remain valid for the candidate, but they are not fresh V037 browser runs.

## 5. CI evidence

| Run | Event | HEAD | Result | URL |
|---|---|---|---|---|
| 50504375646 | push | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504375646 |
| 50504380102 | pull_request | 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e | SUCCESS | https://github.com/khem73/PornGuard-AI/actions/runs/50504380102 |

CI artifact:
https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17316008591/zip
(pornguard-ai-public-beta, 30-day retention)

Earlier V037 runs 50504160630 and 50504146238 are superseded and are recorded
only as historical CI evidence. They are not the final V037 runs.

## 6. Third-party rights evidence

| Component | Licence | Evidence | Status |
|---|---|---|---|
| PornGuard AI source | AGPL-3.0 | LICENSE | VERIFIED |
| Public Suffix List | MPL-2.0 | pinned commit d55ac0cf; SHA-256 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2 | VERIFIED |
| StevenBlack/hosts porn-only | MIT plus upstream | Licence text SHA-256 matches shipped file; upstream commit not pinned; adult.json SHA-256 e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c | BLOCKED on provenance |
| oisd nsfw | GPL-3.0 | Licence text SHA-256 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986 matches upstream; upstream snapshot not pinned | BLOCKED on provenance |
| Curated block list | AGPL-3.0 | Original work | VERIFIED |
| Icons | AGPL-3.0 | Original work | VERIFIED |
| NudeNet / ONNX Runtime | Excluded | Artifact test confirms absence | VERIFIED ABSENT |

## 7. Store and policy evidence

| Item | Result | Evidence |
|---|---|---|
| Store listing | Prepared, needs claim revisions | release/edge-addons/listing.md; V0371_STORE_CLAIM_AUDIT.md |
| Privacy policy | Prepared, placeholders remain | release/edge-addons/privacy-policy.md |
| Single purpose | Prepared | release/edge-addons/single-purpose.md |
| Permissions | Justified | release/edge-addons/permissions-justification.md |
| Remote code declaration | No remote code | release/edge-addons/remote-code-declaration.md |
| Data usage declaration | No data collected | release/edge-addons/data-usage-declaration.md |
| Certification notes | Prepared | release/edge-addons/EDGE_CERTIFICATION_TESTING_NOTES.md |
| Microsoft policy compatibility | UNCERTAIN | V037_EDGE_ADDONS_POLICY_AUDIT.md; clarification draft prepared |
| Screenshots | Neutral, 2 provided | release/edge-addons/screenshots/ |

## 8. Blocked and missing evidence

- Website acceptance is blocked by corporate proxy policy. It is not reported as
  PASS.
- Microsoft policy compatibility is not resolved.
- Owner-supplied support URL, privacy policy URL and publisher details are
  missing.
- StevenBlack and oisd exact upstream revisions are not pinned.
- No fresh Edge browser run was performed in V037.1. The candidate contains no
  source change, so inherited V036 evidence is used and labelled as inherited.

## 9. Conclusion

Engineering and packaging evidence is strong. External clearance items remain:
Microsoft policy clarification, website acceptance in a clean environment,
owner-supplied listing details and third-party provenance pinning.