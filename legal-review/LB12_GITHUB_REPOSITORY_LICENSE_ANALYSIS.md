# LB-12 — Freebuff-authored commits: repository licence assessment

Date: 24 December 2026  
Scope: evidence assessment for the eight commits attributed in Git metadata to the Freebuff developer email address.  
Status: **CONDITIONAL — strong repository-licence evidence found; qualified review still required.**  
This is an engineering and contract-evidence memorandum, not legal advice or an ownership opinion.

## 1. Owner-authorized repository access

The project owner has confirmed in the project conversation that GitHub access was deliberately granted to Freebuff for contractor work. This is owner-supplied evidence of permission to access the repository. It does not by itself establish:
- which GitHub account accepted the invitation or performed each push;
- whether the repository was separately connected to Freebuff Cloud;
- whether a separate contributor agreement, contractor agreement, or other licence was accepted;
- whether any submitted output contains third-party material the contributor lacked the right to license.

No personal account credentials, identity material, or private eligibility information are recorded here.

## 2. Eight commit identities and snapshot licence notices

The following commits are recorded with author and committer email `dev@freebuff.com` in Git metadata:

1. `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23`
2. `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d`
3. `76764360d6692665f5b742b5e3a20ef249a61036`
4. `ad6225a976bc53a4212e66ed57885b3eb0505a87`
5. `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7`
6. `c3f337b622309ff516c0bf6e67e90d2adcd398d7`
7. `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85`
8. `fd1956bf553bc37dce17b557af4f2e467f7e0583`

For each commit, the commit tree was independently inspected through GitHub's repository API. Both the root `LICENSE` and `extension/LICENSE` paths exist in every one of the eight snapshots. The root project licence text is GNU Affero General Public License version 3.0 (AGPL-3.0).

GitHub's current Terms of Service display an effective date of 27 April 2026. Section D.6, “Contributions Under Repository License,” provides that when a contributor adds content to a repository containing a licence notice, the contributor licenses that content under the same terms and represents that they have the right to do so. The section also says that a separate agreement to license the content on different terms, such as a contributor licence agreement, supersedes that default.

Official source: https://docs.github.com/en/site-policy/github-terms/github-terms-of-service  
Relevant section: D.6.  
The eight commits are dated 20 December 2026 in the repository's existing commit audit, after the stated GitHub Terms effective date.

## 3. What the GitHub provision supports — and what it does not

The repository licence notice plus GitHub Section D.6 provide a substantial basis to conclude that, absent a superseding separate agreement, contributions added to this repository were licensed under AGPL-3.0. This may provide the project with permission to use and redistribute the Freebuff-authored contributions under AGPL-3.0.

This is not a copyright assignment and does not establish that the project owner owns the copyright in every contributed line. The contributor retains any rights not transferred by the applicable licence. The provision also depends on the contributor having the right to grant the licence.

Git metadata is not a cryptographic signature. The eight commits are unsigned; GitHub's commit API does not identify a verified person behind the `dev@freebuff.com` author/committer metadata. The owner's statement that GitHub access was granted is relevant to access authorization, but does not prove the operator of each commit identity.

## 4. Separate-agreement and third-party-code checks

The repository contains no CLA, signed assignment, or contractor rights agreement for these eight commits in the inspected tree. Searches of the available project mailbox for Freebuff/Codebuff contractor agreements, invoices, and related GitHub correspondence did not surface a matching record. These negative searches are not proof that no separate agreement exists outside the searched mailbox or repository.

No source-level third-party similarity audit has yet been completed for the contributed code. GitHub Section D.6 does not give a contributor rights they do not possess and does not clear third-party code embedded in a contribution.

Freebuff Cloud repository connection remains a separate question. GitHub collaborator access and Freebuff Cloud connection are not interchangeable facts. The current Freebuff Terms page states that connecting a GitHub repository to Freebuff Cloud authorizes Codebase Evaluation; the page currently says it becomes effective 26 December 2026, so that version must not be applied retroactively to December 2026 contribution events before its effective date. Historical Freebuff terms must be reviewed separately.

## 5. Per-commit scope and substantive source impact

The prior `legal-review/FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md` lists the changed files and characterizes the commits:
- four commits include substantive extension source changes;
- several include tests/build files;
- three are documentation/SHA updates only.

The eight commits therefore should not be treated as eight equally substantive code contributions. The report preserves the exact commit SHAs and identifies subsequent changes to the affected modules.

## 6. Required reviewer decision

A qualified reviewer should answer these questions against the actual repository history and the exact GitHub Terms version in force on the contribution dates:

1. Does GitHub Section D.6 apply to each of these eight contributions given the public repository and the AGPL-3.0 notices present in each commit tree?
2. Is there any evidence of a separate agreement, CLA, or contractor agreement that supersedes Section D.6?
3. Does the Git metadata, repository access record, and any available platform evidence adequately identify the contributor and establish authority to grant the AGPL licence?
4. Do any contributions contain third-party code or data that the contributor could not license under AGPL-3.0?

## 7. Closure recommendation

Change LB-12 from a blanket “no ownership evidence” statement to:

**CONDITIONAL — repository licence evidence found.** GitHub Section D.6 plus AGPL-3.0 notices in all eight commit snapshots is a plausible and documented inbound=outbound licensing route. Do not mark LB-12 fully closed until the separate-agreement question, contributor authority, and source-similarity findings have been reviewed.

This assessment does not close LB-08, LB-09, LB-10, LB-11, LB-13, LB-14, or LB-15. It does not change `public_distribution_authorized=false`.
