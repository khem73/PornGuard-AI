# V037 Contributor Ownership Evidence Register

Updated: 24 December 2026
Audited ref: `release/v037-edge-production-candidate`
Audited HEAD: `a07f6ebcb78cf93b29e0110aae017adc8c57a968`

## Decision

**NO-GO — contributor ownership is not established by the repository evidence currently available.**

This register records observable repository metadata. It is not a copyright opinion, a rights assignment, a contributor agreement, or proof that any person or tool provider owns or does not own project code.

## Repository audit

The 100 most recent commits reachable from the audited release branch were inspected.

- GitHub commit author field: `khem73` on all 100 inspected commits.
- Co-author trailer: `Freebuff <noreply@freebuff.com>` on 13 inspected commits.
- Co-author trailer: `Codebuff <noreply@codebuff.com>` on 29 inspected commits.
- Co-author trailers are commit metadata. They identify a claimed tool co-author label, not a verified natural person, employer, copyright owner, or legal entity.
- The current release tree does not contain a contributor ownership register or signed contributor assignment/permission document under the expected ownership/legal filenames.
- No signed assignment or written permission was established by this repository inspection. This statement is limited to the inspected current branch contents; it does not claim that no such document exists outside the repository.

## Evidence classification

| Subject | Observed evidence | What it proves | Status |
|---|---|---|---|
| Project owner account | Commit author metadata consistently shows `khem73` in the 100-commit sample | The account is recorded as author in Git metadata | Identity/authorship evidence only |
| Freebuff | 13 co-author trailers in the sample | The tool label appears in commit messages | Rights and provider terms unverified |
| Codebuff | 29 co-author trailers in the sample | The tool label appears in commit messages | Rights and provider terms unverified |
| Other human contributors | No separate human author surfaced in this 100-commit sample | Only the inspected metadata sample | Not a complete contributor census |
| Written assignments | No signed assignment/permission document located in current release tree | No repository-held proof was found in the inspected tree | Missing evidence |
| External service terms | No verified, version-pinned terms or rights analysis attached for the relevant tool usage | No conclusion about service terms can be drawn | Missing evidence |

## Required closure evidence

1. Project owner must confirm the complete list of human contributors, contractors, agencies, and AI coding services used to create or materially modify code, documentation, graphics, datasets, and other shipped assets. The Git sample is not sufficient as a complete census.
2. For every human contributor or contractor, obtain a signed copyright assignment or sufficiently explicit written licence/permission covering the project's intended modification, distribution, sublicensing, and store publication. Record the exact covered work and date.
3. For Freebuff and Codebuff, preserve the applicable terms in force on the dates the services were used, identify the contracting/service entity, and obtain a qualified rights analysis of whether the terms grant adequate rights in generated output. Do not infer ownership from the co-author trailer or from the user's payment/account status.
4. For any work that cannot be tied to documented rights, obtain permission from the actual rights holder or replace/rewrite that work independently with documented provenance. Do not represent replacement as proof of historical ownership.
5. Have a qualified reviewer assess the complete evidence packet and approve the rights chain before changing this gate to PASS.

## Owner declaration — pending

The repository owner should add a dated, signed declaration confirming:
- the complete contributor and service-provider list;
- which work each contributor/service generated or supplied;
- whether any contractor or third party retained rights;
- the location of each signed assignment, permission, or applicable service-terms record;
- any unresolved exceptions.

A declaration by the project owner can document the owner's knowledge and representations, but cannot assign rights owned by another person or override third-party service terms.

## Scope and limitations

- This audit inspected the 100 most recent commits reachable from the release branch at the stated HEAD; it is not a full history-wide authorship analysis.
- Git author/co-author fields are editable metadata and are not signed legal instruments.
- This register does not resolve the separate model-weight licensing gate.
- Do not publish private contracts, personal addresses, identity documents, or signatures in this public repository. Keep sensitive evidence in a controlled review packet and publish only appropriate redacted references/hashes.

## Current gate

**Contributor ownership: OPEN / NO-GO.** The blocker cannot be closed by code changes or additional automated tests. It requires the missing contributor census, rights instruments/service-term analysis, and qualified review.
