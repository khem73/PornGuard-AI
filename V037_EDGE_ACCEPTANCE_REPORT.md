# PornGuard AI V037 — Edge Acceptance Report

Browser: Microsoft Edge (clean GitHub Actions Ubuntu runner)
Extension version: 0.14.1 public model-free beta
Release branch: release/v037-edge-production-candidate

## 24 December 2026 clean-run addendum

GitHub Actions run: https://github.com/khem73/PornGuard-AI/actions/runs/51569502766

| Check | Result |
|---|---|
| Website Manager acceptance | PASS |
| Blocklist generator provenance unit tests | PASS |
| Generated metadata consistency test | PASS |
| Public beta privacy tests | PASS |
| Public profile build | PASS |
| ZIP-level artifact test | PASS |
| Artifact validator negative cases | PASS |
| Model-free background tests | PASS |
| Signed-update tests | PASS |
| Required-file tests | PASS |
| Model-free build tests | PASS |
| ZIP SHA-256 verification | PASS |
| Artifact upload | PASS |

The clean runner removes the corporate proxy condition that blocked the earlier local Windows run. The Website Manager acceptance suite completed successfully using local test fixtures. The earlier local-run failure remains a historical environment issue, not the current acceptance result.

## Generated public package evidence

- Public ZIP SHA-256: `f1deedbd79f5d83cd3228838fd9401052f08e61a1083c52acffea90aca58147c`
- ZIP size: 2,977,393 bytes
- ZIP members: 47
- Generated blocklist metadata: 542,814 domains in 543 rules
- Metadata generation date: 2026-12-24
- Source fingerprint records: 2; each record contains the downloaded-byte SHA-256, byte count and parsed-domain count. One upstream source is pinned to an immutable revision; the other remains a mutable endpoint and is identified only by its build-time hash.

These checks establish technical build and acceptance evidence. They do not establish third-party redistribution rights or Microsoft store approval.

## Earlier V036 regression evidence

The V037 candidate retains the previously recorded V036 Edge regression results on identical extension source code:

| Suite | Result |
|---|---|
| Status | 18/18 PASS |
| Hardening | 25/25 PASS |
| Keyword acceptance | 22/22 PASS |
| Content acceptance | 16/16 PASS |
| Model-free | 20/20 PASS |
| Lifecycle | 22/22 PASS |
| Artifact validation | 39/39 PASS |
| Negative archive cases | 16/16 PASS |

No Chrome acceptance result is inferred from Edge testing.
