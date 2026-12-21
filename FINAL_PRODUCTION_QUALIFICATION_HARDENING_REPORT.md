# Final Production Qualification Hardening Report

Date: 21 December 2026

Integration branch: `fix/sprint29-final-ai-release-candidate` (package integration/build branch; not independently verified as the branch that assembled the ZIPs)
Evidence branch: `fix/sprint29-final-ai-release-candidate`

Starting SHA: `af3ff5c4ee08f4a9a384303e5520c0caa75be54a`

Source SHA: `94cd1919de4befc07544f425fe20cd240280bc00`

## Packages

- Model-free: `dist/pornguard-ai-0.14.1-public-beta.zip`
  - SHA-256: `0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c`
  - Size: 5352569 bytes
  - Files: 72
- Model-backed: `dist/pornguard-ai-0.14.2-model-backed.zip`
  - SHA-256: `23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7`
  - Size: 27424869 bytes
  - Files: 88

## Browser acceptance

Exact-ZIP acceptance:

- Model-backed Edge: 27/27
- Model-backed Chrome: 27/27
- Model-free Edge: 17/17
- Model-free Chrome: 17/17

Console errors: none in all four runs.

## Security

- pip-audit: no known vulnerabilities in current `requirements.txt` (requirements.txt only; not every dependency in the product).
- OSV-Scanner: no vulnerabilities found in requirements scan.
- OSV SBOM coverage: public 3 extracted / 1 meaningfully queried; model-backed 4 extracted / 2 meaningfully queried.
- OSV did not query the Hugging Face model PURL; it rejected it as invalid.
- Gitleaks: no leaks found after narrowly scoped allowlist for `extension/rules/adult.json`.
- Semgrep: 0 findings in `extension/`.
- Bandit: 421 findings in the recorded scan; no high-severity findings. Medium findings are in non-shipped development tools and are documented.
- Security scan commit: `5da015016bacf428db8f09a1951ead9f1c74a33c` (security qualification timestamp 2026-12-21T16:27:00Z).
- CycloneDX: all three SBOMs pass schema validation.
- Build manifest: `release-evidence/sprint29/pornguard-ai-0.14.2-model-backed-build-manifest.json` (SHA-256 `a29fdc4bdce2063bc60dcdad35b77a999f51102b9fe8d69c8f1be8cab851dcb8`).
- Build performed from a clean checkout pinned to the implementation source commit (see tools/final_release_manifest.json); package build branch `fix/sprint29-final-ai-release-candidate`.
- Sprint 29 build-tooling scan (bandit): 11 findings (10 low, 1 medium), no high; scoped to `build.py` and Sprint 29 evidence tooling only.
- Contractor clean-checkout rebuild: performed. Independent reproduction: not performed. Exact-ZIP browser acceptance: performed (Chrome/Edge, clean profiles). Synthetic model inference tests: performed. Real-world AI accuracy, precision, and recall: not measured.
- `nudenet` is absent from `requirements.txt` and both distributable packages.

## Model provenance

- Pinned revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Model size: 19870256 bytes
- Label mapping: verified against immutable publisher metadata. See `MODEL_LABEL_MAPPING_EVIDENCE.md`.

## Runtime measurement

Runtime counters now distinguish:

- Configured execution provider: `wasm`
- Confirmed execution provider: `wasm` after successful ONNX inference
- Model initialization
- Image preprocessing
- Actual ONNX inference
- Complete classification and policy decision

## AI quality

See `AI_QUALITY_EVIDENCE.md`. The browser suite proves pipeline execution only. No accuracy, precision, recall, or false-negative measurement is claimed.

## Privacy and permissions

See `PRIVACY_PERMISSIONS_REPORT.md`. `store/privacy.html` remains draft. Consumer-facing demo resources are removed from `web_accessible_resources`.

## Final decisions

- Technical qualification: GO
- Security qualification: GO FOR FURTHER REVIEW
- Privacy review: PENDING
- Model and third-party rights review: PENDING
- Contractor and contributor ownership: PENDING
- Public distribution authorization: PENDING

Legal flags remain unchanged and false. No public distribution was authorized.

SBOM references: `tools/sbom_public.json`, `tools/sbom_model_backed.json`

SBOM references include `tools/sbom_development.json`.
