# Final release handoff — prepare now, evaluate NotSoCompany last

**Prepared:** 26 December 2026  
**Candidate branch:** `work/model-free-publication-prep-20261226`  
**Candidate PR:** #12  
**Current candidate head at preparation:** `60d53b7f9af54036d507cabad818402692d2c353`  
**Purpose:** finish all repository-controlled preparation before the separately tracked NotSoCompany training-data evidence task is evaluated.

## Release strategy

Keep the model-free v0.15.0 candidate as the current store-candidate baseline. Do not silently switch to the AI-enabled package when NotSoCompany responds. The AI-enabled package has a separate model/training-data rights and performance gate. A response about training data does not automatically clear publisher identity, contributor rights, privacy, human review or store certification.

The target is a single final release decision after the last evidence dependency is received. It is not a promise that store review or external attestations can be completed instantly.

## Prepared repository work

- Candidate PR #12 remains draft; no merge or store submission is authorized by this document.
- Model-free exact-ZIP baseline from CI run #106: SHA-256 `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`.
- Run #106 baseline: package 39/39; negative cases 16/16; background 33/33; signed-update 24/24; required files 83/83; model-free build 56/56; Edge 25/25; Chrome 25/25.
- Runs #107–#109 succeeded on later earlier commits.
- Dashboard accessibility source remediation and exact-ZIP validator assertions have been added after run #109.
- Latest known CI run #109 tested commit `149e8563800ef053e59de75bd168b93b25453394`, not this document's head. No CI run for the current head was visible at preparation time. A fresh full CI run is a mandatory first technical step after the branch is correctly triggered.
- Privacy wording and visible-text scanning warning are documented; visible-text scanning remains off by default for newly created rules.
- Contributor history and attribution are preserved.

## Do not change in this preparation phase

- Do not inspect, download, curate, train on, or redistribute adult image datasets.
- Do not alter the NotSoCompany evidence request or mark its rights questions passed.
- Do not erase historical Freebuff/Codebuff attribution or rewrite contributor history.
- Do not merge PR #12, publish a release, upload a store package, or claim production certification.
- Do not add an unverified privacy-policy URL, publisher name, privacy contact, or adult attestation.

## Final sequence after NotSoCompany evidence arrives

### Gate A — evaluate the exact evidence

- [ ] Obtain the actual written response from the rights holder / responsible source.
- [ ] Verify sender identity, date, scope, source inventory, dataset/revision identifiers and exact assets covered.
- [ ] Check whether the response expressly grants the rights needed for the intended training, model distribution and commercial/public distribution; do not infer missing grants.
- [ ] Compare the response against known inventory counts, source/credits records, synthetic provenance and discrepancy register.
- [ ] Record exclusions and unresolved sources. If evidence is incomplete, keep the affected AI package blocked or exclude the affected assets/model path; do not claim the model-free package thereby becomes AI-enabled.

### Gate B — complete the non-NotSoCompany publisher and release prerequisites

- [ ] Authorized adult publisher verifies their identity and a monitored privacy contact through the actual store account.
- [ ] Publish the final privacy policy at a stable public URL and verify it in a clean unauthenticated browser session.
- [ ] Authorized adult publisher completes the live Edge/Chrome account declarations against the exact final ZIP.
- [ ] Obtain an actual independent legal/privacy review if the release gate requires one; internal notes are not independent review.
- [ ] Resolve or document all contributor and third-party permissions for the exact files shipped; preserve attribution.
- [ ] Run live-host network observation on the exact release ZIP and retain the request log/report with sensitive data removed.
- [ ] Complete human keyboard, screen-reader, contrast, zoom and narrow-viewport review; record tester, build and outcomes.
- [ ] Confirm production readiness of the exact package, listing, permissions, privacy policy and support process. Do not label an experimental candidate as production to bypass store policy.

### Gate C — technical freeze and exact artifact validation

- [ ] Update the candidate branch with the final accepted evidence and final approved package scope.
- [ ] Trigger the full CI workflow against the exact candidate head; confirm both package and browser-acceptance jobs succeed.
- [ ] Download the exact ZIP built by that run; inspect manifest, file inventory, permissions, model inclusion/exclusion, privacy copy and checksums.
- [ ] Re-run Chrome and Edge exact-ZIP tests and any required live-host/accessibility checks against that same ZIP.
- [ ] Record commit SHA, workflow run URL, artifact ID, ZIP SHA-256, test totals and all deviations in the release record.
- [ ] Ensure store declarations and listing metadata match that exact ZIP, not an earlier artifact.

### Gate D — authorized publication

- [ ] Authorized adult publisher personally submits the exact package to the relevant store account.
- [ ] Wait for store certification/review and resolve any reviewer feedback.
- [ ] Publish only after the store grants approval and the publisher confirms the final release.
- [ ] Archive the approved ZIP, hash, policy version, declarations, permissions, review evidence and store approval record.

## Decision rule

The final decision is based on evidence for the exact package and exact publisher account. NotSoCompany's reply is one necessary evidence input for the AI-enabled path; it is not a universal release authorization. If the final candidate remains model-free, that task may be irrelevant to that package's technical function, but it must not be represented as resolving AI model rights.

**Current status:** PREPARATION IN PROGRESS — PUBLIC DISTRIBUTION NOT AUTHORIZED.
