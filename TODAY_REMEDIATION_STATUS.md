# Today’s Remediation Status — 24 December 2026

Prepared during a ChatGPT-assisted engineering/evidence review. Owner review is required before treating this record as an owner statement or legal conclusion.

## Scope and current decision

- Working branch: `work/today-blocker-remediation-20261224`
- Candidate build source commit: `6bb11bb6c18917451fc8500678106668bac8c7ca`
- Passing CI run: https://github.com/khem73/PornGuard-AI/actions/runs/51517279367
- Existing model-backed candidate remains unchanged: `dist/pornguard-ai-0.14.2-model-backed.zip`, SHA-256 `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`.

**Overall decision: NO-GO for public distribution.** The work below establishes a separate, isolated, model-free review candidate and additional evidence. It does not clear all legal or ownership blockers.

## Verified no-AI candidate

The new build path creates a site/URL-keyword-only candidate from the project-maintained `extension/blocklist.txt` input. It does not ship the NotSoSafety model or ONNX Runtime and does not read or merge the OISD or StevenBlack imported feeds. Its extension icons are replaced in the staged package with procedurally generated geometric images. The historical provenance register records one specific owner-reported addition with a check against the two imported snapshots; it does not provide per-entry origin records for the other entries in this 151-entry file. The curated input therefore remains a rights-evidence gap despite excluding the imported feeds.

GitHub Actions built and inspected this exact ZIP:

| Field | Verified value |
|---|---|
| Candidate | `pornguard-ai-0.14.2-public-beta-curated-only.zip` |
| ZIP SHA-256 | `104daff130e38b982e6ab9bffe698e5c432e1584fd82c33e379b5b2704d6ebd1` |
| Size | 175,140 bytes |
| Members | 54 |
| Compiled domain entries | 151 |
| DNR rule count | 1 |
| Corresponding source archive | `pornguard-ai-0.14.2-public-beta-curated-only-corresponding-source.zip` |
| Source archive SHA-256 | `fa0c3f6564d9de08a4376f4a745e40fc829ae73b45a2c43f59b664bdc08d253f` |
| Source archive size | 9,526,024 bytes |

The exact-package test independently checked:
- ZIP hash, size, member count and duplicate member paths;
- required licence, notice, modification and distribution-status files;
- absence of model weights, ONNX Runtime files, model-only notices, OISD/StevenBlack licence files and model-status files;
- the manifest and disabled-by-default adult ruleset;
- the blocklist metadata/provenance against the included input and compiled rule set;
- procedural icon file hashes and dimensions;
- each packaged member against the member-level package/source manifest;
- presence of the required project source in the corresponding-source archive;
- `public_distribution_authorized=false`.

The corresponding-source archive and candidate ZIP were built in the CI runner and hashed. They were **not uploaded as downloadable release artifacts**, published, merged to the release branch, or submitted to either store. The only uploaded artifact is the short-retention provenance JSON noted below.

### Important limitations

This is not the full AI product. It has no AI image or video classification, and its compiled 151-entry site list is not proof of comprehensive blocking. This run did not perform a new real-browser Chrome or Edge acceptance test. It does not establish AI accuracy, legal clearance, or the historical rights chain for each entry in the project-maintained curated list.

## File-level AI and contributor provenance

The audit artifact was generated for the active remediation branch ancestry through build commit `6bb11bb6c18917451fc8500678106668bac8c7ca`:

- 439 commits in scope;
- 1,303 files in the audited history;
- 88 commits with AI-tool markers;
- 8 commits with author/committer metadata `dev@freebuff.com`;
- 735 files touched by AI-marked commits;
- 49 files touched by the Freebuff developer-account commits;
- 89 files first present in a reconstructed baseline whose original pre-reconstruction provenance is unknown;
- 28 assistant-generated commits: 16 explicit commit annotations plus 12 branch-scoped file-touch attributions.
- 8 files touched by ChatGPT-assisted remediation commits.

This is a conservative file-touch audit. The 12 additional assistant attributions use a path list scoped to this isolated remediation branch; later contributions to those paths need manual re-attribution. An AI marker does not prove that every line in a file was AI-generated. Git metadata does not recover exact line-level origin, identify the human behind an email address, establish copyright ownership, or prove that a human reviewed the work.

The CI artifact is available temporarily (three-day retention):  
https://github.com/khem73/PornGuard-AI/actions/runs/51517279367/artifacts/17739577417

## Freebuff contribution evidence — LB-11, LB-12 and LB-13

- The project owner confirms GitHub access was intentionally granted to Freebuff for contractor work. This is owner-supplied authorization evidence; public commit metadata alone does not identify the person or account that pushed each change.
- Eight commits are attributed in Git metadata to `dev@freebuff.com`. All eight commit snapshots were checked and contain both root `LICENSE` and `extension/LICENSE` files with AGPL-3.0 notices.
- GitHub Terms of Service Section D.6 (effective 27 April 2026) states that content added to a repository containing a licence notice is licensed under the same terms, subject to a superseding separate agreement. This is a meaningful potential AGPL-3.0 licensing route, not an assignment of copyright and not proof of contributor identity or authority.
- A separate agreement or CLA could supersede that default. None was found in the inspected repository or targeted available-mailbox searches. Those searches are not proof that no such record exists elsewhere.
- Collaborator access does not prove that the repository was separately connected to Freebuff Cloud. That question remains open.
- A detailed evidence memorandum is in `legal-review/LB12_GITHUB_REPOSITORY_LICENSE_ANALYSIS.md`.

## Blocker-by-blocker disposition

| ID | Current disposition | What the evidence supports / what remains |
|---|---|---|
| LB-02 | OPEN | Training-data rights for NotSoSafety remain unaudited. The new candidate excludes the model; the original model-backed product is not cleared. |
| LB-03 | CANDIDATE-SPECIFIC MITIGATION | OISD-derived data is absent from the new candidate. Legal status of the historic model-backed package remains open. |
| LB-04 | CANDIDATE-SPECIFIC MITIGATION | StevenBlack-derived data is absent from the new candidate. Historic source authority remains open; curated-list entry history is not independently audited. |
| LB-05 | CONDITIONAL | Exact candidate/source archive and member-level hashes pass CI. Source offer/publication and qualified AGPL review remain pending. |
| LB-06 | CONDITIONAL | Candidate `MODIFICATIONS.md` is included and checked by the exact-package test. Legal sufficiency still needs review. |
| LB-07 | CANDIDATE-SPECIFIC MITIGATION | No Apache model is included in the new candidate. The original model-backed combined-work question remains open. |
| LB-08 | OPEN | Freebuff/Codebuff product lineage is not primary proof of legal-entity continuity. Delaware registry confirmation remains outstanding. |
| LB-09 | CONFIDENTIAL REVIEW REQUIRED | Historical platform eligibility must be assessed privately by an appropriate trusted adult and qualified reviewer. No personal eligibility details belong in this public repository. |
| LB-10 | OPEN | Output-ownership clauses and applicable local law require qualified review. |
| LB-11 | OPEN | Historical Freebuff Cloud repository connection is not established by GitHub collaborator access or commit author fields. |
| LB-12 | CONDITIONAL | GitHub Section D.6 plus AGPL notices in all eight snapshots is a plausible repository-licence route. Contributor authority, any superseding agreement and third-party-code contents require review. |
| LB-13 | OPEN | No agreement, CLA or invoice was found in the inspected repository or targeted mailbox searches. Owner-held records and other storage locations have not been exhausted. |
| LB-14 | CONDITIONAL | File-level history audit generated. Exact line-level origin is not recoverable from commit metadata alone. |
| LB-15 | OPEN | A source-level similarity/third-party reproduction audit is not completed. |
| LB-16 | CANDIDATE-SPECIFIC MITIGATION | New candidate icons are procedural and their hashes are verified. Historic/store artwork remains uncleared. |
| LB-17 | OPEN | AI disclosure obligations require review against actual product use and the final distribution materials. |
| LB-19 | OPEN | Privacy policy still needs owner-approved operator/contact and retention commitments plus independent review. Nothing was published. |
| LB-20 | OPEN — NO-GO | Public distribution authorization remains false. |

LB-01 (model-weight commercial redistribution permission) and LB-18 (ONNX Runtime version/checksum pinning) retain their previously recorded closed status. Residual transitive runtime component questions remain in the detailed historical register; the new no-AI candidate does not ship ORT.

## Actions deliberately not taken

- No emails or messages were sent to Freebuff, NotSoCompany, blocklist maintainers, or reviewers.
- No account, repository access, or GitHub permission settings were changed.
- No external agreement, CLA, assignment, legal opinion or rights-holder confirmation was fabricated.
- No legal flags were changed.
- No merge, release, store submission, privacy-policy publication or distribution took place.

## Final status

The new candidate has a passing exact-package engineering inspection, a matching corresponding-source archive hash, and a file-level provenance audit. It is a **no-AI site-blocking review candidate only**. The original model-backed product remains NO-GO, and the project as a whole remains NO-GO for public distribution until the remaining rights, ownership, privacy and independent-review gates are actually satisfied.
