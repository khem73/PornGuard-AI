# V031 Licensing-Aware Distribution Gate — Implementation Report

Date: 19 December 2026

## Scope

Implementation was made on the isolated branch
`feature/v031-licensing-aware-distribution`, based on the V031 acceptance
hardening commit `1ceaaf95e4d579b5fc061b4ad95b154551ed7672`.

No commits were made to `feature/v031-acceptance-hardening`, `master`,
historical release branches, frozen ZIPs or release tags.

## Implemented

- Added `licensing_policy.json` with the exact NudeNet 320n model identity,
  SHA-256, provenance and default UNRESOLVED / no-public-redistribution status.
- Added an example-only `MODEL_REDISTRIBUTION_APPROVAL.example.json`.
  It is not an approval and contains no real licence evidence.
- Added `LICENSING_DISTRIBUTION_POLICY.md` describing private-testing,
  model-free review-candidate and public full-AI profiles.
- Updated `build.py` with three distinct package paths:
  - `model-free-candidate`: candidate package with model and inference runtime excluded.
  - `private-ai-zip`: explicitly labelled owner-controlled testing archive.
  - `zip`: public full-AI archive, blocked until artifact-specific approval,
    matching SPDX identifiers, resolved training-data-rights status, required
    evidence files and SHA-256 checks all pass.
- Made the legacy `all` command fail closed.
- Changed `build.bat` to produce a model-free review candidate by default.
- Added `build-private-ai-testing.bat`, which requires explicit confirmation
  before downloading the model for owner-controlled testing.
- Updated the README to remove the unsupported claim that the project AGPL
  licence automatically clears the NudeNet model.
- Preserved the Public Suffix List licence in both model-free development and
  model-free candidate packages, despite excluding the vendor directory.
- Added `tools/licensing_build_gate_test.py` and wired it into
  `tools/run_validation.py`.
- Added GitHub Actions workflow
  `.github/workflows/licensing-distribution-gate.yml`.

## Safety defaults

The committed policy remains:

- NudeNet model licence: UNRESOLVED.
- Training-data rights: UNRESOLVED.
- Public redistribution allowed: false.

No rights-holder clarification or qualified legal approval was created or
fabricated by this implementation. The build gate only checks the structure,
presence and hashes of evidence supplied later by the project maintainers.
It cannot authenticate a grantor, determine whether a permission is legally
sufficient, or replace qualified legal review.

The model-free ZIP is a review candidate only. Excluding NudeNet does not
automatically clear the other code, list-data or third-party licence terms.

## Automated verification

GitHub Actions run: `50472052213`
Workflow: Licensing-aware distribution gate
Commit: `1160307002d569929055f89bf106e5a5bd59d0c4`

Result: **SUCCESS**

- Python syntax compilation: passed.
- Licensing policy JSON validation: passed.
- Licensing build-gate tests: **13 passed, 0 failed**.
- Candidate builder produced a 45-file extension package in the CI temporary
  directory.
- Candidate ZIP contained no ONNX weights, WASM, MJS or vendor runtime files.
- Candidate ZIP retained the project licence, third-party notices, StevenBlack,
  oisd and Public Suffix List licence texts.

This workflow does not run the complete historical unit, Edge or Chrome suites.
Those suites remain separate release gates and were not re-run by this workflow.

## Remaining work

1. Review the pull request and run the full existing unit / Edge / Chrome suites.
2. Review the model-free candidate's complete dependency and data licences
   before any public distribution.
3. Obtain authoritative written permission for the exact NudeNet model artifact
   and qualified review of model and training-data rights before enabling a
   full-AI public build.
4. Keep public full-AI packaging blocked until those conditions are genuinely
   satisfied.

## Decision

- Licensing gate implementation: **implemented and CI-tested**.
- Model-free review-candidate packaging: **CI-tested**, not automatically
  approved for public distribution.
- Model-backed public redistribution: **NO-GO / BLOCKED**.
- Original V031 acceptance branch: unchanged.
