# Model-free publication conditions — evidence review and handoff

**Review date:** 26 December 2026  
**Repository:** `khem73/PornGuard-AI`  
**Scope:** v0.15.0 model-free candidate in PR #12 only  
**Branch:** `work/model-free-publication-prep-20261226`  
**Excluded by instruction:** NotSoCompany / NotSoSafety training-data rights and the AI-enabled candidate's training-data blocker.

## 1. Decision summary

This review closes several documentation and engineering-evidence subconditions for the model-free candidate. It does **not** authorize store submission or public distribution.

The model-free ZIP is a site/keyword blocker, not an AI image/video blocker. The build transforms the staged manifest, removes the `offscreen` permission, replaces the AI provider with `none`, strips model/inference assets, and writes model-free notices. The source manifest is not the release manifest; the generated ZIP is the authoritative package.

### Exact prior artifact evidence

CI run #99 built the exact model-free ZIP:
- ZIP SHA-256: `370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0`
- 47 files.
- Build/package validation and exact-ZIP browser acceptance passed.
- The downloaded workflow artifact was independently opened in this review. Its embedded ZIP hash matched the run report. The package manifest states version 0.15.0, model-free product name, no offscreen permission, and explicitly says AI image detection and video analysis are unavailable.
- The archive contains no ONNX, WASM, MJS, model, offscreen, or inference-engine files.

Run #100 completed successfully after the candidate-specific disposition and readiness-matrix update. Runs #101–#104 exposed a test-contract mismatch after the manifest description was made more specific: the build output did not contain the validator's required “not included” phrase. The description was corrected to retain the supported URL/title/page-text keyword scopes and the explicit AI limitation. These were validator-copy mismatches, not runtime failures.

**Latest exact-candidate verification: run #106 succeeded** on source commit `16ef14b01a3e68e6acf52e9f181192b0beeab061`.
- Exact ZIP SHA-256: `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`.
- 47 files; package validator 39/39; negative cases 16/16; background tests 33/33; signed-update tests 24/24; required-file checks 83/83; model-free build tests 56/56.
- Exact-ZIP Chrome acceptance 25/25 and Edge acceptance 25/25.
- Downloaded artifact inspection independently confirmed the ZIP checksum, 47-file package, no model/ONNX/WASM/MJS/offscreen/inference files, no offscreen permission, and the new visible-text checkbox is unchecked by default with the warning present.
- Browser reports show model-free status persists after restart; AI warm-up/classification return unavailable rather than a verdict; website and keyword rule tests pass.

Run #106: https://github.com/khem73/PornGuard-AI/actions/runs/51910253988. The earlier #99 artifact is historical and superseded by this exact newer ZIP.

## 2. Privacy disclosure correction completed

### Issue found

The previous privacy text said the extension did not read “private messages”. That absolute statement was too broad. The model-free content script can scan visible non-editable text when the user configures the visible-text keyword scope. A website may render content from a signed-in area as ordinary page text; the scanner cannot reliably know whether such text is a private message.

### Remediation committed

The following files now explain that visible-text keyword scanning may include text rendered in signed-in website areas, including message-like content, when it appears as ordinary visible page text. They advise users not to enable that scope on pages where they do not want such text scanned:
- `store/privacy.html`
- `PRIVACY.md`
- `release/edge-addons/privacy-policy.md`
- `release/edge-addons/data-usage-declaration.md`
- `release/edge-addons/permissions-justification.md`
- `SECURITY_PRIVACY_AUDIT_V040.2.md`
- `PUBLIC_BETA_PRIVACY_NOTICE.md`
- `store/listing.md`
- `release/edge-addons/listing.md`

The Edge permission justification and security audit no longer make the unsupported absolute claim that private messages can never be read. The disclosures still say that form controls and editable content are excluded and that each visible-text scan is bounded to 5,000 text nodes.

The public build description in `build.py` was updated to accurately name URL, title and page-text keyword rules and explicitly state that AI image detection and video analysis are unavailable.

**Status:** documentation remediation committed. This is not a substitute for live UX review or independent privacy review.

## 3. Official platform-policy research

### Chrome Web Store

Google's 1 July 2026 policy update says user data collection must be strictly necessary for the disclosed single purpose, and data collection must be prominently disclosed regardless of whether it is closely related to that purpose. It also requires proactive disclosure if data handling changes after installation. Enforcement began 1 August 2026.

Official sources:
- https://developer.chrome.com/blog/cws-policy-updates-2026
- https://developer.chrome.com/docs/webstore/program-policies/policies
- https://developer.chrome.com/docs/webstore/cws-dashboard-privacy

Practical findings for this candidate:
- The single purpose should describe website blocking and user-configured URL/title/visible-text keyword filtering, not AI media classification.
- The broad all-sites host access must be justified by the actual cross-site blocking and optional page-keyword features; no future-proofing rationale is appropriate.
- The data-use certification must reflect local processing of URL/title/page text and local browser storage. “No data processed” would be false.
- The final privacy policy URL must be stable and accessible from the store listing.
- Developer contact information must be accurate and monitored.
- The actual data-use certifications and privacy-policy URL are Partner Dashboard declarations, not values that can be completed by a repository commit.

### Microsoft Edge Add-ons

Microsoft's current developer policies require accurate descriptions, a narrow single purpose, essential permissions, a comprehensive current privacy policy, clear disclosure of personal-information handling, and content/metadata that meets listing standards. The policy also identifies non-production/experimental builds as unacceptable for publication. Submission is through Partner Center, where the developer must enter the purpose, permission justifications, data-use certification and privacy-policy URL.

Official sources:
- https://learn.microsoft.com/en-us/legal/microsoft-edge/extensions/developer-policies
- https://learn.microsoft.com/en-us/microsoft-edge/extensions/publish/publish-extension

Practical findings:
- The listing and manifest copy must match the exact model-free ZIP.
- The all-sites permission needs a concise, feature-specific justification.
- The policy URL and privacy contact are still missing.
- The current “Public Beta” designation creates a certification question under Microsoft's non-production-build rule. It must not be disguised or removed merely to pass review; the responsible publisher must submit only when the product is genuinely stable and complete enough for the store's production standard, and accurately disclose any beta status if permitted.

### India — Digital Personal Data Protection framework

The Digital Personal Data Protection Act, 2023 and Rules, 2025 have phased commencement. The official Gazette notifications specify provisions that commence on publication, a further phase one year later, and the main processing/notice/consent/rights provisions eighteen months after publication. The MeitY Gazette copy is dated 13 November 2025. This review does not give a legal opinion about the exact application of the Act to this publisher or extension.

Official sources:
- https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf
- https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa
- https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf

Practical conclusion: maintain truthful notices, data minimisation, user controls and a privacy-request route now. Do not claim that a future commencement date excuses current platform-policy obligations or other applicable law.

## 4. Candidate-specific condition disposition

| Condition | Current disposition | Evidence / remaining work |
|---|---|---|
| Exact model-free package scope | ENGINEERING PASS on prior exact ZIP | Run #99 artifact inspection and SHA match; rerun CI after latest code/copy edits. |
| Manifest and store listing feature accuracy | REMEDIATED; CI RECHECK REQUIRED | Build description now states URL/title/page-text keywords and explicitly disclaims AI image/video detection. |
| Privacy description of page-text scanning | REMEDIATED IN DOCUMENTS | All listed privacy/disclosure files updated to explain signed-in visible text can be scanned when the optional scope is enabled. Independent review and UX prominence still required. |
| Data minimisation / third-party transfer | CODE/DOCUMENT EVIDENCE PARTIAL | Docs state local-only processing and no PornGuard telemetry/analytics; perform fresh real-host network observation on the latest exact ZIP before claiming final verification. |
| Permission justification | DOCUMENTED; STORE CERTIFICATION OPEN | All-sites permission is tied to cross-site rules and optional page keyword scopes. Actual Partner Center/Chrome Dashboard declaration must be completed by eligible publisher. |
| Privacy-policy URL | OPEN | Publish the reviewed policy at a stable HTTPS URL under the publisher's control. GitHub source file alone is not a hosted privacy-policy URL unless deliberately published and maintained as such. |
| Operator identity and privacy contact | OPEN | The adult release operator must privately provide accurate legal/publisher name, postal address and dedicated privacy-request contact. Do not commit private identity documents or sensitive details to the public repository. |
| Store account / trader declarations | OPEN | The eligible adult operator must personally complete the live Chrome Web Store and Microsoft Partner Center account and publisher declarations. |
| Human accessibility/usability review | OPEN | A human must test keyboard navigation, labels, contrast, focus, screen-reader announcements and narrow viewport layouts on the final candidate. Automated browser acceptance does not prove these. |
| Edge “non-production build” policy | REVIEW REQUIRED | Current listing calls the candidate a public beta. Do not relabel as production unless the responsible publisher can truthfully attest it is production-stable and complete. |
| Store content/metadata review | REVIEW REQUIRED | Confirm name, icon, screenshots, category, maturity/age rating and descriptions comply with each store's current content and metadata rules. Store reviewers make the final decision. |
| Third-party code/asset/contributor rights | OPEN | Existing source and attribution evidence is not an assignment or legal opinion. Keep historical Freebuff attribution and commit history. Obtain the relevant rights evidence and qualified review. |
| Independent legal/privacy review | OPEN | Public policy research is not independent review. No internal report can self-certify independence. |
| Support readiness | PARTIAL | Public GitHub issue tracker exists; operator must establish a monitored response process and privacy-request channel before publication. |

## 5. Private adult-operator handoff checklist

This section is deliberately a checklist, not a request to post personal information in GitHub or this chat.

The appropriately authorized adult publisher must, in the actual store/provider accounts:
1. Personally accept responsibility for operating and publishing the extension.
2. Verify the publisher/developer account under the platform's own process.
3. Enter accurate publisher identity and required postal/contact details in the private account fields.
4. Establish a dedicated privacy-request contact and a monitored support channel.
5. Host and review the final privacy policy at a stable HTTPS URL.
6. Read the exact package, store listing, permissions and data-use declarations.
7. Complete the platform's data-use, single-purpose, permission, trader/non-trader and other required attestations truthfully.
8. Confirm the release is stable enough for the store's production standard and that the listing does not overstate functionality.
9. Retain copies of the submitted package checksum, declarations and store correspondence.

Do not put identity documents, account credentials, home addresses, phone numbers or private eligibility evidence in this public repository. Do not submit declarations through another person's account or on their behalf.

## 6. Final scoped decision

**Completed in this review:** policy research; correction of overbroad page-text privacy claims; making visible-text scope opt-in by default; alignment of model-free manifest description and listing copy; exact latest ZIP/artifact inspection and CI #106 verification; candidate-specific condition map and adult-operator handoff checklist.

**Still open:** fresh live-host network observation; human accessibility review; stable hosted privacy policy; verified adult operator and contact details; operator's own store/account declarations; third-party rights review; independent legal/privacy review; Edge production-readiness certification.

**Decision:** model-free candidate remains **NOT AUTHORIZED FOR PUBLIC DISTRIBUTION** until the open publisher, privacy, rights and store conditions are genuinely satisfied. This report does not amend the AI-enabled master blocker register and does not address the excluded NotSoCompany training-data matter.
