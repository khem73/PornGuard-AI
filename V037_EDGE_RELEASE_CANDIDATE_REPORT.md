# PornGuard AI V037 — Edge Release Candidate Report

Branch: release/v037-edge-production-candidate
Base: release/v0361-ci-hotfix (73924847f0f81373a3c4941302e8a1949f559571)
Final HEAD: (see git)
V036.1 starting HEAD: 73924847f0f81373a3c4941302e8a1949f559571

## Revision identification

- V035 source baseline: aab0aa45c0a71a24d9fc0c6d412bc21039cc2dbe
- V036 build pipeline revision: 24aef3650817d128a2627875580fb0487f3700b6
- V036.1 hotfix revision: 73924847f0f81373a3c4941302e8a1949f559571
- V037 production-candidate source commit: 8cd0c283428391ee55d57117cf3e3901a9e7df70
- Actual production-candidate ZIP SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## Candidate artifact

- Archive: dist/pornguard-ai-0.14.1-public-beta.zip
- SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Sidecar: dist/pornguard-ai-0.14.1-public-beta.zip.sha256
- Build manifest: dist/pornguard-ai-0.14.1-public-beta-build-manifest.json
- Member count: 47
- Version: 0.14.1
- Profile: public (model-free)

## Reproducible build

- Build 1 SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Build 2 SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Result: byte-identical (cmp).
- No NudeNet or ONNX Runtime files present.

## Commits created

- V036.1 report correction (CI run URLs and test-case terminology)
- Workflow triggers for V037 branch
- V037 reports, rights ledger, store submission pack

## CI

Push run: https://github.com/khem73/PornGuard-AI/actions/runs/50504160630 (SUCCESS)
Pull request run: https://github.com/khem73/PornGuard-AI/actions/runs/50504146238 (SUCCESS)
Artifact: https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17315977196/zip (pornguard-ai-public-beta, 30-day retention)

## V035 historical hash (preserved)

f3379fc84eec20495cd44b4d3f1a6a487fbe0012d25b3a3a1b7b1849386c14a8
