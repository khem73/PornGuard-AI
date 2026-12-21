# Model-Backed Production Qualification Report

Date: 21 December 2026

Branch: `fix/sprint29-final-ai-release-candidate` (package integration/build branch; not independently verified as the branch that assembled the ZIPs)
Evidence branch: `fix/sprint29-final-ai-release-candidate`

Source SHA: `94cd1919de4befc07544f425fe20cd240280bc00`

## 1. Packages

- Model-free package: `dist/pornguard-ai-0.14.1-public-beta.zip`
  - SHA-256: `0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c`
  - Size: 5352569 bytes
  - Files: 72
- Model-backed package: `dist/pornguard-ai-0.14.2-model-backed.zip`
  - SHA-256: `23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7`
  - Size: 27424869 bytes
  - Files: 88

Model:

- NotSoSafety Nano v0.10-preview
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Size: 19870256 bytes

Legal flags remain unchanged and false:

- `training_data_cleared`: false
- `training_data_review_status`: `not_independently_audited`
- `public_distribution_authorized`: false

## 2. Browser acceptance

Exact-ZIP browser acceptance:

- Model-backed Edge: 27/27
- Model-backed Chrome: 27/27
- Model-free Edge: 17/17
- Model-free Chrome: 17/17

## 3. Real model inference

Model qualification harness:

- SHA-256 matches expected.
- ONNX session loads on WASM.
- One input named `pixels`.
- One output named `probs`.
- Smoke inference runs.
- Smoke output is finite.
- Smoke output values are in [0,1].
- Class ordering verified from immutable publisher metadata. See `MODEL_LABEL_MAPPING_EVIDENCE.md`.
- Session disposal runs.

Packaged extension real inference:

- The model-backed exact ZIP classifies a harmless synthetic image and returns a verdict.
- Malformed image input is rejected and not marked safe.

## 4. Vulnerability scanning

Results:

- Python dependencies in `requirements.txt`: no known vulnerabilities found (requirements.txt only; not every dependency in the product).
- OSV-Scanner: no vulnerabilities found in requirements scan.
- OSV SBOM coverage: public 3 extracted / 1 meaningfully queried; model-backed 4 extracted / 2 meaningfully queried.
- OSV did not query the Hugging Face model PURL; it rejected it as invalid.
- Semgrep: 0 findings in `extension/`.
- Bandit: 421 findings in the recorded scan; no high-severity findings. Medium findings are in non-shipped development tools and are documented.
- Gitleaks: no leaks found.
- Security scan commit: `102d628f098244b7e5932962916d83b786c94f3c` (security qualification timestamp 2026-12-21T16:27:00Z).
- CycloneDX: all three SBOMs pass schema validation.
- Build manifest: `release-evidence/sprint29/pornguard-ai-0.14.2-model-backed-build-manifest.json` (SHA-256 `a29fdc4bdce2063bc60dcdad35b77a999f51102b9fe8d69c8f1be8cab851dcb8`).
- Build performed from a clean checkout pinned to the implementation source commit (see tools/final_release_manifest.json); package build branch `fix/sprint29-final-ai-release-candidate`.
- Sprint 29 build-tooling scan (bandit): 11 findings (10 low, 1 medium), no high; scoped to `build.py` and Sprint 29 evidence tooling only.
- Contractor clean-checkout rebuild: performed. Independent reproduction: not performed. Exact-ZIP browser acceptance: performed (Chrome/Edge, clean profiles). Synthetic model inference tests: performed. Real-world AI accuracy, precision, and recall: not measured.

## 5. Additional qualification gates

- `model_contract_test.py`: to be rerun after final commit.
- `robustness_test.py`: available.
- Harmless corpus: available.
- Threshold policy: available.
- Context fusion: available.

## 6. GO / NO-GO decision

- GO for further review, testing, and owner/legal evaluation of the model-backed package as a review candidate.
- NO-GO for public distribution or store submission.

Reasons:

- `public_distribution_authorized` remains false.
- Training-data rights and provenance are not independently audited.
- Legal and ownership review remains pending.
- Public distribution is not authorized.

No public release, merge, or store submission was performed.

SBOM references: `tools/sbom_public.json`, `tools/sbom_model_backed.json`

SBOM references include `tools/sbom_development.json`.
