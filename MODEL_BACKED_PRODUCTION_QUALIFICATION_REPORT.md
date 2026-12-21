# Model-Backed Production Qualification Report

Date: 21 December 2026

Branch: `qualification/model-backed-production-qualification`

Starting commit: `bde8a8cc5521aa16044ee09412ab9864a496ed31`

Final commit: `8995911609ea2ea12dfd8784d33af83ce689e13a`

## 1. Packages

- Model-free package: `dist/pornguard-ai-0.14.1-public-beta.zip`
  - SHA-256: `cf6056675fbe6489047810b98f3beb2ad03f2f1f305aff111a6bbf13e7f6e906`
  - Files: 72
- Model-backed package: `dist/pornguard-ai-0.14.1-model-backed.zip`
  - SHA-256: `d93fbee489cf5beed9f8b1c7004c5a701932a27acbc5065780cf717f6212ab65`
  - Files: 88

Model:

- NotSoSafety Nano v0.10-preview
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Size: 19,870,256 bytes

Legal flags remain unchanged and false:

- `training_data_cleared`: false
- `training_data_review_status`: `not_independently_audited`
- `public_distribution_authorized`: false

## 2. Browser acceptance

Source browser smoke:

- Edge: 17/17 passed
- Chrome: 17/17 passed

Browser status:

- 18 passed, 0 failed

Exact-ZIP browser acceptance, deepened inference checks (13 checks per run):

- Model-backed Edge: 13/13
- Model-backed Chrome: 13/13
- Model-free Edge: 13/13
- Model-free Chrome: 13/13

Deepened inference results:

- Model-backed package warm-up returns `{ready: true}`.
- Model-backed `engineStatus` reports `ready: true`, `modelFree: false`.
- Three distinct harmless synthetic images each return a verdict with no error.
- Malformed input is not treated as safe.
- Model-free package reports `modelFree: true` for warm-up, status, and classification.

## 3. Real model inference

Model qualification harness result:

- SHA-256 matches expected.
- ONNX session loads on WASM.
- One input named `pixels`.
- One output named `probs`.
- Smoke inference runs.
- Smoke output is finite.
- Smoke output values are in [0,1].
- Smoke output sum: 0.1497337520122528 (not ~1).
- Class ordering from metadata: NOT VERIFIED.
- Session disposal runs.

Packaged extension real inference:

- The model-backed exact ZIP classifies a harmless synthetic image and returns a verdict.
- Malformed image input is rejected and not marked safe.

## 4. Vulnerability scanning

Tools used:

- `pip-audit` 2.10.1
- `semgrep` 1.190.0
- `bandit` 1.9.4

Results:

- Python dependencies in `requirements.txt`: no known vulnerabilities found.
- Shipped extension JavaScript (`semgrep --config auto extension/`): 3 low-severity findings, all in `extension/demo.js` line 44, HTML escaping through `replaceAll`. No high or critical findings.
- `build.py`: 10 findings, 9 low and 1 medium. The medium finding is build-time `urllib.request.urlopen` at line 185 for downloading declared dependencies.
- Development tools under `tools/`: 324 findings, 313 low and 11 medium. These are not shipped in the extension package.
- Security qualification runner: all mandatory gates pass, status `SECURITY_QUALIFIED_FOR_FURTHER_REVIEW`.

SBOMs generated:

- `tools/sbom_public.json`
- `tools/sbom_model_backed.json`

## 5. Additional qualification gates

- `model_contract_test.py`: passed
- `robustness_test.py`: passed (8/8)
- Harmless corpus: 360/360 valid
- Threshold policy: 34/34 passed
- Context fusion: 12/12 passed
- `licensing_package_test.py`: 22 passed, 0 failed
- `model_free_build_test.py`: 61 passed, 0 failed
- `model_release_evidence_test.py`: passed (forced evidence failure is expected and guarded)

## 6. GO / NO-GO decision

- GO for further review, testing, and owner/legal evaluation of the model-backed package as a review candidate.
- NO-GO for public distribution or store submission.

Reasons:

- `public_distribution_authorized` remains false.
- Training-data rights and provenance are not independently audited.
- Class ordering is not verified from ONNX metadata.
- Legal and ownership review remains pending.

No public release, merge, or store submission was performed.
