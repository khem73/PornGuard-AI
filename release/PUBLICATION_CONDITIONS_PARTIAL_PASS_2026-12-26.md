# Publication conditions — partial pass and evidence disposition

**Review date:** 26 December 2026  
**Candidate:** v0.15.0 model-free candidate in PR #12  
**Initial source-change commit:** `0f316a09c5f589be6cd9f3574e359aad04ef2e7d`  
**Scope:** the eight conditions listed in the 26 December review request.  
**Excluded:** NotSoCompany / NotSoSafety training-data rights and the AI-enabled candidate's training-data blocker. No status in that separate review is changed here.

## Result

This review makes a genuine partial technical pass on privacy disclosures and dashboard accessibility. It does not convert missing operator, rights-holder, reviewer or store actions into approvals.

| Condition | Disposition | Evidence-backed result | What remains |
|---|---|---|---|
| Stable hosted privacy-policy URL | PARTIAL — policy prepared, URL unverified | Candidate-specific policy content exists in `release/edge-addons/privacy-policy.md` and `store/privacy.html`. It accurately describes local URL/title/optional visible-text processing, local storage, ordinary browser requests, and unavailable AI classification. The policy explicitly remains a publication draft. | No stable, publicly accessible policy URL was verified. The GitHub source/blob URL is not being represented as a hosted policy site. GitHub Pages candidate URLs could not be verified as accessible. The policy must be completed and published by the authorized operator after contact details and review. |
| Verified publisher/operator identity and privacy contact | OPEN | No authenticated publisher identity or monitored privacy-request channel was available in the repository evidence reviewed. | The authorized adult publisher must provide and verify the actual details through the platform/account process. Do not put identity documents or private contact details in public GitHub files or this chat. |
| Adult operator's own store-account declarations | OPEN — drafts prepared | Edge permission and data-use declaration drafts exist and explicitly warn that they are not completed store declarations. | The eligible adult publisher must personally complete the live Partner Center / store account declarations and attest to the exact package. Repository edits cannot do this on their behalf. |
| Independent legal/privacy review | PARTIAL — research only | Official Chrome and Edge policy requirements were checked and mapped in `release/PUBLICATION_CONDITIONS_EVIDENCE_REVIEW_2026-12-26.md`. | No independent reviewer has reviewed or signed off. Internal research and AI-generated notes are not independent legal/privacy review. |
| Remaining third-party rights and contributor permissions | PARTIAL — inventory preserved | Historical contributor attribution and Git history remain intact. The model-free ZIP excludes model weights and inference assets. Third-party notices and repository inventory remain available for exact-scope review. | No complete assignment/permission evidence for every historical contributor or third-party item was established. Do not remove attribution or infer a rights grant from the absence of a component in this ZIP. |
| Live-host network observation | OPEN — test scope documented, observation not performed | The candidate disclosures distinguish local extension processing from normal browser requests to websites. Prior package tests do not establish real-host network behavior. | A real browser session on the exact release ZIP must record requests while exercising the supported settings and representative pages. No such live-host observation is claimed in this report. |
| Human accessibility review | PARTIAL — source remediation committed; human review open | Dashboard controls now have explicit accessible names for search, filters, domain entry, file import, bulk rules, keyword entry/mode and confirmation input. The dashboard navigation landmark is named. The confirmation overlay now exposes dialog semantics and heading/description references. Exact-ZIP validator regression checks were added for these attributes. | This is source-level remediation, not a screen-reader/keyboard/contrast/narrow-viewport human review. The new validator changes have not yet been confirmed by a CI run on this branch head. |
| Edge production-readiness and store certification | PARTIAL — engineering evidence only | Prior exact-ZIP Edge browser acceptance passed 25/25 in CI run #106 (ZIP SHA-256 `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`). Edge policy and Partner Center privacy requirements were mapped in the evidence review. | The latest accessibility changes have not yet been revalidated in CI; no Partner Center submission or certification exists. Edge policy disallows non-production/experimental builds, so “beta” must not be relabelled as production unless the publisher can truthfully establish production stability and completeness. |

## Dashboard accessibility remediation

The following source changes were made in `extension/dashboard.html`:

- Added accessible names to ten static form controls.
- Added an accessible name to the dashboard navigation landmark.
- Added `role="dialog"`, `aria-modal="true"`, `aria-labelledby` and `aria-describedby` to the confirmation overlay.
- Added exact-ZIP regression checks in `tools/public_beta_artifact_test.py` for those names and dialog semantics.

The validator's regular-expression construction was syntax-checked locally against a representative control. This does not replace the full package CI run. The latest confirmed CI run remains #109, which predates these changes and does not validate them.

## Verified CI baseline (not the latest source)

- Run #106: exact package ZIP SHA-256 `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`; package 39/39, negative cases 16/16, background 33/33, signed-update 24/24, required files 83/83, model-free build 56/56, Edge 25/25, Chrome 25/25.
- Runs #107–#109 completed successfully. Run #109 is the latest run currently visible, but its tested commit is `149e8563800ef053e59de75bd168b93b25453394`, not the current branch head `0f316a09c5f589be6cd9f3574e359aad04ef2e7d`.
- No run for the current branch head was visible when this report was written. Do not describe the new accessibility assertions as CI-passed.

## Decision

**Partial technical pass:** privacy wording and dashboard accessible-name/dialog source improvements are committed; platform-policy research and existing exact-ZIP browser evidence are recorded.

**Still not authorized for public distribution:** stable final policy hosting, verified publisher identity/contact, adult publisher declarations, independent review, remaining rights permissions, live-host network observation, human accessibility review and Edge certification remain outstanding or only partially evidenced.

No store submission, public release, legal approval, independent review or adult publisher attestation is claimed.


## Final handoff preparation update

A separate handoff runbook was added at `release/FINAL_RELEASE_HANDOFF_RUNBOOK_2026-12-26.md`. The runbook preserves the NotSoCompany task as a separate final evidence dependency and defines the exact post-response gates. Dashboard source inspection confirms all ten added accessible names, the named navigation landmark and confirmation dialog semantics are present.

The current branch head after adding the handoff runbook is `16f34da7dc50dea372a3e55f6f7a691251b778ac`. The latest visible successful CI remains #109 on older commit `149e8563800ef053e59de75bd168b93b25453394`; no run for the current head was visible. The new exact-ZIP accessibility assertions remain awaiting CI.
