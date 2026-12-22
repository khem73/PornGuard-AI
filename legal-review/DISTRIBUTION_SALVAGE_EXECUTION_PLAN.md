# PornGuard AI — Distribution Salvage Execution Plan

Date: 22 December 2026
Base revision: f1542bffc2e7db206db2d3286d3939621c4fc27b
Working branch: work/distribution-salvage
Status: ACTION PLAN / EVIDENCE RECONCILIATION ONLY. No rights or distribution approvals are claimed.

## 1. Executive decision

The existing engineering work is reusable. Public distribution is not currently authorized. The project should not restart, and the current model-backed ZIP should not be published as-is.

There are four profiles worth evaluating separately:

| Profile | Components | What it avoids | Remaining material issues |
|---|---|---|---|
| A — Current model-backed | NotSoSafety + combined StevenBlack/OISD | Nothing | Model artifact/training-data rights, OISD review, StevenBlack terms, AGPL, Freebuff ownership, privacy/security, technical gates |
| B — Model-backed, OISD-excluded | NotSoSafety + StevenBlack-only | OISD GPL-3.0 dataset question | NotSoSafety rights/data, StevenBlack upstream terms, AGPL, Freebuff ownership, privacy/security, profile packaging and browser regression |
| C — Model-free, OISD-excluded | No model + StevenBlack-only | NotSoSafety artifact and its training-data provenance; OISD dataset | StevenBlack upstream terms, AGPL, Freebuff ownership, AI-code provenance, privacy/security, actual model-free package qualification |
| D — Future independently trained model | Own weights + separately cleared data + reviewed blocklist | Dependence on NotSoSafety weights and its publisher's training pipeline | Our dataset rights and provenance, model evaluation, Freebuff ownership, AGPL, blocklist rights, privacy/security, engineering qualification |

**Recommended distribution strategy:** assess Profile C as the possible earliest legally simpler product candidate, while preserving Profile B as the model-backed migration candidate and developing Profile D in parallel. This is a prioritization recommendation, not a legal clearance. The exact package profile must be confirmed from its contents before relying on this table.

## 2. Component-by-component execution

### 2.1 NotSoSafety model rights — OPEN / EXTERNAL EVIDENCE REQUIRED

Evidence already present:
- Exact ONNX artifact SHA-256 and size are recorded and verified.
- Publisher-declared Apache-2.0 LICENSE, NOTICE and CREDITS materials are included in the model-backed source/package evidence.
- Publisher-declared model revision and training provenance are recorded.

What is not established:
- The exact ONNX artifact's redistribution rights for this proposed browser-extension distribution.
- Whether the exact artifact may be used commercially or in an advertising-supported product.
- Whether the publisher has the rights needed for all upstream training data and whether the attribution archive is complete.
- Whether the ONNX export has additional conditions.

Action:
1. Keep the exact model-backed package private.
2. Submit the prepared clarification questions only after appropriate authorization.
3. Have a qualified reviewer audit the exact artifact, LICENSE, NOTICE, full CREDITS archive, upstream model notices and proposed use.
4. If adequate evidence is not obtained, select a profile that omits this model and continue the independently trained model track.

Owner: rights-holder response + qualified review. This cannot be closed by editing a repository report.

### 2.2 Training-data provenance — OPEN / EXTERNAL REVIEW REQUIRED

Evidence already present:
- CREDITS.jsonl.gz is present and its file hash is recorded.
- The publisher's stated training sources and licence categories are documented.

What is not established:
- A line-by-line audit of the credits.
- The rights chain for each material dataset.
- Completeness and accuracy of the publisher's attribution.
- Whether any restrictions affect the proposed product.

Action:
1. Preserve the exact credits archive and hash.
2. Prepare an audit index of all records, upstream dataset names, licence statements, attribution fields and missing/ambiguous entries.
3. Request publisher confirmation where provenance is unclear.
4. Obtain qualified review before marking training_data_cleared=true.
5. For the future own-model route, do not acquire or process sensitive training material until a lawful, documented, appropriately supervised data plan is approved.

Owner: publisher evidence + independent audit. A model's declared licence does not itself clear its training data.

### 2.3 OISD GPL-3.0 — TECHNICAL ALTERNATIVE ALREADY PREPARED; LEGAL REVIEW STILL OPEN FOR COMBINED PROFILE

Evidence already present:
- Pinned OISD snapshot: 202612211655.
- Snapshot SHA-256: c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793.
- OISD licence text is present.
- A deterministic StevenBlack-only alternative exists at tools/alt_build_stevenblack_only/adult.json.
- Alternative output SHA-256: fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0.
- Alternative output contains 76,702 domains in 77 rules; the combined source reports 539,312 domains in 540 rules.
- The alternative excludes the OISD dataset; it is not yet independently browser-qualified and it does not clear StevenBlack's upstream terms.

Action:
1. Build a dedicated OISD-excluded extension package profile without overwriting existing builds.
2. Inspect its ZIP inventory and prove OISD snapshot, OISD-derived output and OISD licence references are absent from that profile.
3. Run declarativeNetRequest rule-format, blocklist parsing, duplicate/normalization and Chrome/Edge package tests.
4. Compare domain coverage against the combined profile and document the loss accurately.
5. Obtain qualified review of the remaining StevenBlack and project-owned curated entries.

Owner: engineering can prepare and test the profile; independent reviewer must assess remaining dataset rights.

### 2.4 StevenBlack attribution and upstream terms — PARTIALLY EVIDENCED / REVIEW REQUIRED

Evidence already present:
- Exact upstream commit: 8f043bbc6051809afd4507ccf145aa1e04a56695.
- Exact snapshot SHA-256: 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7.
- MIT licence text is included in the notice inventory.
- The source is an aggregate list incorporating multiple upstream sources.

What is not established:
- That every aggregated upstream contributor's material is covered by the assumed MIT terms.
- That all required notices and source attributions survive the generated list process.

Action:
1. Preserve the exact pinned source snapshot.
2. Inventory source headers, embedded attributions and any upstream source lists present at that pinned revision.
3. Map which upstream files/data are included in the porn-only snapshot.
4. Retain the MIT licence and all identified required attributions.
5. Ask a qualified reviewer whether the aggregation's source terms are adequate for this use.
6. If unresolved, assess a separately authored, provenance-documented blocklist as a longer-term alternative.

Owner: engineering evidence preparation + independent review. Do not call the MIT declaration proof that every upstream contribution is cleared.

### 2.5 AGPL-3.0 corresponding source and notices — IMPLEMENTATION WORK POSSIBLE; LEGAL INTERPRETATION REQUIRED

Evidence already present:
- Repository root and extension AGPL licence files are present.
- Third-party notices and component licence texts are inventoried.
- A corresponding-source plan exists.
- The plan itself says the source archive is not created, exact source/package correspondence is not proved, and modification notices are missing or unresolved.
- Browser-extension conveying and combined-work questions are explicitly reserved for review.

Action:
1. Select the exact candidate source commit and exact ZIP hash before preparing a corresponding-source package.
2. Generate a machine-readable file inventory from the ZIP and source tree.
3. Prove the source/package correspondence file by file; record generated, vendored, minified and model artefacts separately.
4. Add accurate modification notices only for files that were actually modified and whose applicable licence requires them; do not invent modification history.
5. Prepare the corresponding source archive with build scripts, dependency records, applicable licence texts, notices and SBOMs.
6. Test that the archive can reproduce the candidate package.
7. Obtain qualified review of the applicable AGPL sections, browser-extension distribution and Apache-licensed model combination before any release.

Owner: engineering prepares source evidence; qualified reviewer decides the legal interpretation. No source archive is to be published by this plan.

### 2.6 Freebuff's eight commits — OPEN / RIGHTS-HOLDER OR CLEAN-ROOM ROUTE REQUIRED

Evidence already present:
- Eight exact commit IDs and affected files are identified in FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md.
- No written rights permission is recorded.
- The clarification request is still a draft, not sent.
- Account identity, authorization, repository-cloud connection and applicable contribution terms are unresolved.

Affected source areas include:
- background.js, content.js, offscreen.js
- moderation_policy.js, policy.js, settings.js, temporal_moderation.js
- ai_orchestrator.js, model_capabilities.js, model_consensus.js
- associated tests and reports

Route A — rights confirmation:
- Obtain a written statement from an authorized representative identifying the eight commits, the governing terms, permission to use/modify/redistribute commercially, and any conditions.
- A qualified reviewer must assess whether the response is legally sufficient.

Route B — clean-room replacement:
- A separate implementer who has not inspected the contributed implementation receives only a functional specification and black-box acceptance criteria.
- The clean-room implementer must not read or copy the original implementation or its detailed diff.
- Preserve the old Git history. Implement new code on a separate branch, document independent design provenance, and run the same behavioral and security tests.
- A reviewer must assess whether the process was sufficiently independent.

The current project review has identified affected files from reports, but that does not itself make the current contributors' rights clear. Do not rewrite historical commits or remove attribution.

Owner: rights-holder route needs authorization to contact; clean-room route needs a genuinely independent implementer.

### 2.7 AI-generated code and assets — OPEN / AUDITABLE IN PART

Evidence already present:
- 75 AI-marked commits are listed.
- Commit-level markers identify Freebuff/Codebuff contributions.
- ChatGPT assistance is owner-reported but not corroborated by Git metadata.
- There is no reliable per-file/per-block origin log.
- Eight image assets are hash-inventoried, but original creation prompts and generation records are absent.
- The Codex output terms warning about possible third-party licences is recorded; no specific infringement has been established.

Action:
1. Preserve the existing commit-level provenance register.
2. Create a forward-looking per-file provenance record for every new contribution.
3. Perform a code-origin review of high-risk files: compare distinctive snippets, headers, dependency fragments and copied examples against their declared upstream sources.
4. Record findings as confirmed, suspected, cleared by review, or unknown; absence of a match is not proof of originality.
5. Review each of the eight shipped visual assets for third-party marks, copied artwork and likeness concerns. If provenance cannot be established, replace with newly commissioned or independently created assets with documented rights.
6. Preserve prompts and creation records for future assets.
7. Obtain qualified review of relevant AI-tool terms and account-eligibility questions.

Owner: engineering can improve provenance and review assets; legal/account questions require qualified review. Do not make blanket claims of copyright ownership for AI output.

### 2.8 Privacy policy — DRAFT EXISTS; OWNER DETAILS AND REVIEW OPEN

Evidence already present:
- DATA_FLOW_AND_RETENTION_REPORT.md describes website access, image URL reads, image-byte retrieval from the original host with credentials omitted, local WASM inference, local verdict storage and no project-operated moderation upload.
- The draft correctly acknowledges that the original image host receives a request and that host_permissions is broad.
- The policy still has unresolved operator/contact and retention details.
- The data-flow report mentions chrome.storage.sync for some settings, while the policy draft describes local storage more broadly. This must be verified against the exact current source and corrected before publication.

Action:
1. Trace the exact storage APIs and keys in the current candidate source.
2. Reconcile policy claims with code, manifest permissions and observed network behavior.
3. Set a clear retention/expiry policy for media-memory URL/verdict records, activity counters and cached model data. Do not invent owner commitments.
4. Complete operator identity and contact fields through an appropriately eligible operator; never invent a person, address or contact.
5. Prepare accurate Chrome Web Store and Edge Add-ons disclosures.
6. Obtain privacy/security review before publication.

Owner: engineering prepares verified data-flow; actual operator details and retention commitment require owner decision; qualified reviewer checks the final declarations.

### 2.9 ONNX Runtime — TECHNICAL PIN AND BUILD-TIME INTEGRITY CONTROL VERIFIED

Verified source evidence:
- build.py pins ORT_VERSION = 1.31.1.
- ORT_EXPECTED contains expected SHA-256 and byte-size values for all three bundled runtime files.
- The shared download() function verifies both expected size and SHA-256 before accepting a new download and before reusing a cached file.
- tools/onnx_runtime_integrity.json records the three runtime asset hashes and sizes.
- Path A final gap-closure report states that source and model-backed ZIP assets match.
- The master blocker register now marks LB-18 RESOLVED_TECHNICAL.

Remaining separate supply-chain work:
1. Link the integrity record to the new candidate manifest and exact SBOM evidence.
2. Rehash all runtime files from a clean checkout and final candidate ZIP.
3. Independently reconcile transitive Emscripten and musl components and their notices.
4. Re-run this verification for every future release candidate.

The code performs build-time integrity checks; no claim is made that the browser extension re-hashes these runtime files at runtime. The MIT licence and transitive-component questions remain part of the broader qualified review.

Owner: engineering. LB-18 is closed as a version/hash/size pinning task, not as a blanket legal clearance of all dependencies.

## 3. Release-profile recommendation

1. Do not publish Profile A (combined model-backed) now.
2. Build and qualify Profile C (model-free + OISD-excluded) as a possible first distribution profile. It avoids NotSoSafety weights/training provenance and the OISD data snapshot, but is not cleared until StevenBlack, Freebuff/AI code, AGPL, privacy, assets and platform questions are resolved.
3. Qualify Profile B (NotSoSafety + OISD-excluded) only if publisher/model/data rights are adequately established.
4. Treat Profile D (own model) as the long-term independent AI route. It needs its own documented data rights, independent evaluation and browser performance/accuracy qualification.

**Important implementation finding:** build.py currently accepts only the `public`, `private-testing` and `model-backed` profiles. Its `public` profile still stages the combined adult rules and includes the OISD licence notice. The StevenBlack-only output under tools/alt_build_stevenblack_only/ has not yet been wired into a dedicated ZIP build profile. Therefore Profile C above is a proposed route, not an existing package. A dedicated profile, notice filtering, exact ZIP inventory, and Chrome/Edge browser regression must be implemented and tested before calling it a candidate.

The model-free profile must not be marketed as AI image classification. Its actual feature scope and limitations must be disclosed.

## 4. Immediate work order

Engineering tasks that can proceed without waiting for an external rights-holder:
- Versioned release manifest reconciliation for the new package hashes.
- OISD-excluded package build and browser regression.
- Fresh current-model performance benchmark.
- Fresh video-frame acceptance in Chrome and Edge.
- ONNX Runtime source/build/SBOM linkage and clean-checkout verification.
- Source-to-ZIP inventory for the candidate corresponding-source package.
- Storage API trace and privacy disclosure correction.
- Provenance register and asset review work.

External/owner/reviewer dependencies:
- NotSoSafety publisher confirmation and full credits audit.
- Independent model/training-data rights review.
- StevenBlack aggregate-source review or a separately authored replacement list.
- Freebuff authorized response or independent clean-room implementation.
- Contractor and account records supplied privately by the appropriate owner/adult.
- Qualified AGPL, privacy, security and platform review.
- Actual operator/contact and retention commitments.

## 5. Release gate

No release profile may be marked GO merely because its package builds or a report exists. For the exact selected ZIP, require:
- Verifiable source commit, package hash, inventory and reproducible build.
- Technical tests and performance/video evidence appropriate to the declared feature scope.
- Rights and licence evidence for every shipped component.
- Corresponding source and notices where applicable.
- Contributor and asset provenance resolution.
- Approved privacy and store disclosures.
- Qualified independent review and publisher/platform eligibility as applicable.
- Explicit approval for the exact package hash.

Legal flags remain unchanged in this report:
- training_data_cleared=false
- training_data_review_status=not_independently_audited
- public_distribution_authorized=false

This plan is not legal advice, a rights-holder permission, or release authorization.
