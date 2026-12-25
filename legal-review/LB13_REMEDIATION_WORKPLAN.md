# LB-13 Remediation Workplan — Provenance and Independent Replacement

Date: 2026-12-25
Status: ACTIVE REMEDIATION PLAN — NOT RIGHTS CLEARANCE
Working branch: `remediation/lb13-provenance-and-replacement-20261225`
Baseline commit: `b1affaec013a63a4e753342eaa5a94da95f6bce3`

## Decision

LB-13 has two valid closure routes:

1. **Rights route:** obtain authenticated written permission, licence, assignment, or other legally sufficient evidence from the actual rights holder(s), covering use, modification, and intended distribution of the identified contributions; or
2. **Independent-replacement route:** replace all disputed substantive contributions using a documented clean-room process, then obtain qualified independent technical and legal/IP review.

This workplan pursues route 2 as the engineering fallback. Route 1 may proceed in parallel if reliable rights-holder evidence becomes available. Neither route is complete merely because a request is sent or a replacement compiles.

## Scope identified from the repository rights report

The existing report identifies these affected extension modules:

- `extension/background.js`
- `extension/content.js`
- `extension/moderation_policy.js`
- `extension/policy.js`
- `extension/settings.js`
- `extension/temporal_moderation.js`
- `extension/ai_orchestrator.js`
- `extension/model_capabilities.js`
- `extension/model_consensus.js`
- `extension/offscreen.js`

It also identifies `tools/*` as potentially affected. The exact affected tool files must be derived from the eight historical commit diffs, not guessed from the current tree. Documentation-only SHA-update commits must be distinguished from substantive source and test/build changes.

The current rights report states that later changes are mixed with the original contributions and that line-level separation is not reliably recoverable from Git metadata alone. Accordingly, the replacement scope must be established file-by-file and commit-by-commit before implementation.

## Clean-room integrity rules

- Preserve all historical commits, attribution, rights reports, and evidence. Do not rewrite history or remove contributor references.
- This workplan and any source-informed requirements inventory are **not** a clean-room specification and cannot be handed to an implementer as proof of independence.
- Anyone who has inspected the disputed implementation is ineligible to act as the isolated replacement developer for the affected scope. This includes this assistant in this conversation.
- A separate specification analyst may examine the old implementation only to describe externally observable behaviour, inputs, outputs, user-visible states, compatibility requirements, and failure cases.
- A qualified reviewer must screen the specification for copied expression, implementation detail, confidential material, and unnecessary similarity before it is released to the replacement developer.
- The replacement developer must attest, before access is granted, that they have not accessed the disputed source or derived implementation notes; must work in a separate repository/branch/environment; and must use only the approved specification and pre-cleared public references.
- All questions and answers between specification analyst, reviewer, and replacement developer must be logged and screened. No informal source-sharing.
- The replacement developer must record contemporaneous design notes, commits, dependency provenance, test results, and a signed authorship/rights declaration appropriate to the engagement.
- A similarity scan is supporting evidence only. It is not, by itself, proof of independent development or legal clearance.

## Work stages and acceptance gates

### Stage A — Freeze and inventory
- Preserve baseline commit and all disputed historical evidence.
- Enumerate every file changed by the eight identified commits, classify each change as substantive source, test/build, or documentation-only, and map subsequent edits.
- Record exact file hashes and current package dependencies.
- Acceptance: complete, reproducible scope manifest with no guessed or omitted paths.

### Stage B — Behaviour-only specification
- Describe observable contracts, messages, storage keys, permissions, lifecycle events, browser APIs, UI behaviour, error handling, and compatibility expectations.
- Exclude source excerpts, distinctive identifiers where not required for external compatibility, algorithms/implementation sequences, and copied comments or prose.
- Acceptance: reviewer-approved specification with traceability from each requirement to an observable test or public interface.

### Stage C — Independent replacement
- Select a developer who has not accessed the disputed source or Stage A source-derived materials.
- Provide only the approved specification, approved test harness/interface contracts, and pre-cleared public references.
- Implement in a separate clean repository, recording all inputs and commits.
- Acceptance: developer attestation, complete provenance log, new implementation, and reproducible build.

### Stage D — Compatibility and security verification
- Run unit, integration, browser lifecycle, Chrome/Edge parity, privacy, permission, storage migration, failure/recovery, and regression tests.
- Add tests for every approved behavioural requirement and every known defect.
- Verify the exact replacement package and source archive by cryptographic hash.
- Acceptance: all required tests pass on the exact package; failures and exclusions are documented; no untested claims.

### Stage E — Independent review and integration
- Have a reviewer who did not author the replacement inspect provenance, scope completeness, similarity findings, dependencies, notices, and test evidence.
- Obtain qualified legal/IP review of the process and resulting evidence under applicable law and intended distribution model.
- Integrate only after review approval; retain the old implementation in history and keep the replacement change set separately identifiable.
- Acceptance: written reviewer findings, resolved exceptions, approved integration commit, and exact package/source hashes.

## Required evidence bundle for LB-13 closure

1. Historical commit/file scope manifest.
2. Baseline and replacement source hashes.
3. Reviewer-approved behaviour-only specification and its revision history.
4. Specification screening/approval record.
5. Replacement developer non-access and independent-authorship attestations.
6. Clean-room environment/access log and communications log.
7. Replacement commits, design notes, dependency SBOM and licence/provenance records.
8. Requirement-to-test traceability matrix and exact-package test results.
9. Similarity review report with methods, tools, scope, findings, and limitations.
10. Qualified independent legal/IP review and explicit conclusion on the intended use/distribution scope.
11. Updated blocker register that states exactly what was reviewed and what remains excluded.

## Current status and limitations

- A separate remediation branch has been created from baseline `b1affaec013a63a4e753342eaa5a94da95f6bce3`.
- The repository's existing rights report is evidence of scope and unresolved status, not proof of ownership or permission.
- The assistant has already inspected source and rights materials in this conversation. It can help with inventory, test planning, and administrative documentation, but **cannot serve as the isolated replacement developer or certify its own work as clean-room**.
- No replacement implementation, independent developer attestation, qualified legal review, or LB-13 closure is claimed by this document.
- Public distribution remains blocked until all applicable distribution gates, including other open rights and authorization blockers, are independently satisfied.

## Immediate next actions

1. Complete the historical changed-file manifest from the eight commit diffs.
2. Locate and engage an independent replacement developer who has not seen the disputed code; if no such person is available, do not label an AI-assisted rewrite as clean-room.
3. Arrange specification screening and qualified IP review before releasing the specification.
4. Execute Stages C–E and update LB-13 only against the evidence bundle above.

## Owner-directed scope decision — 2026-12-25

The project owner has instructed that the separate independent technical-verification step be waived for this remediation effort. This is recorded as a **waiver**, not as a completed review or a technical PASS.

Consequences:
- No independent technical-verification report is claimed or required as a separate sign-off solely by virtue of this waiver.
- Existing automated tests, reproducible builds, provenance records, and observable acceptance evidence must still be retained and reported accurately; this waiver does not make unrun tests pass.
- The waiver does not establish who authored disputed contributions, transfer or license any rights, prove a clean-room replacement, or resolve any third-party claims.
- Any rights/ownership route still requires evidence from the relevant rights holder(s), or a legally supportable replacement/provenance record, and any applicable qualified legal/IP determination.
- LB-13 therefore remains **OPEN / NOT PASS** until its authorship and rights basis is established. Public distribution remains unauthorized.

This entry records the owner's requested process scope only. It is not a rights-holder consent, legal opinion, independent reviewer attestation, or release authorization.
