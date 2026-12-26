# PornGuard AI — Edge Add-ons launch status (0.15.0 model-free beta)

**Decision: engineering candidate only. Do not submit or publish yet.**

## Exact candidate validated

- Candidate: PR #12, branch work/model-free-publication-prep-20261226
- Version: 0.15.0 Model-Free Public Beta
- ZIP: dist/pornguard-ai-0.15.0-public-beta.zip
- ZIP SHA-256: 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972
- ZIP contains 47 files and no AI model or inference runtime.
- Exact-ZIP PR CI: run #89, including Edge 25/25 and Chrome 25/25.
- CI run and browser reports: https://github.com/khem73/PornGuard-AI/actions/runs/51898294822

The artifact is available from the Actions run while GitHub retains it. The artifact is not a store-approved release.

## What this beta does

- Blocks adult domains in the packaged lists.
- Applies packaged URL-keyword rules.
- Supports custom website block and allow lists.
- Supports optional user-configured URL, page-title and visible-text keyword rules.
- Provides the other local site-blocking controls described in the listing draft.

## What this beta does not do

- No AI image detection.
- No AI video analysis.
- No image or video is marked safe by AI.
- No remote block-list updates.
- No telemetry or analytics SDK is configured.

Do not use the old 0.14.1 listing, old screenshots or old launch instructions to describe this candidate.

## Required before a public store submission

1. **Exact-ZIP automated browser acceptance: PASS.** CI run #89 loaded this exact ZIP in stable Microsoft Edge and Google Chrome; 25/25 checks passed in each browser. The ZIP SHA-256 is recorded above. Manual user-experience checks for optional title/visible-text keyword rules remain.
2. **Privacy policy:** host the corrected store/privacy.html at a stable public URL after the release operator's verified identity, postal address and dedicated privacy-request contact are supplied.
3. **Store declarations:** the eligible release operator must personally review and complete the actual Partner Center data-use, permission, publisher and trader/non-trader declarations.
4. **Support details:** supply verified publisher name and support/privacy contact routes.
5. **Rights review:** preserve contributor history and attribution. Resolve any code, third-party asset or source-provenance conditions that apply to the exact public package. Training-data rights are a separate condition for any future AI-enabled package; this model-free ZIP does not bundle the model or training data.
6. **Final approval:** an eligible adult release operator must review the final package, listing and privacy policy and personally authorize any store submission.

## Submission rule

Do not change visibility to Public, upload this candidate as a public listing, or claim AI image/video protection until the conditions above are satisfied. A green engineering CI run is not legal clearance or store approval.
