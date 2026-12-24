# PornGuard AI V037 — Final GO / NO-GO Report

Updated: 24 December 2026 — release commit `b51a982b864525aedb6d73ff326b85d8e5f301a2`.

## Verified gate results

| Gate | Decision |
|---|---|
| Public model-free package build | PASS |
| ZIP integrity and manifest validation | PASS — 43 PASS, 0 FAIL |
| Artifact negative/security cases | PASS — 16 PASS, 0 FAIL |
| Edge website acceptance | PASS — 141 PASS, 0 FAIL |
| Public blocklist rights exclusion | PASS — no uncleared aggregate feeds in package |
| Model-free background regression | PASS |
| Signed-update regression | PASS |
| Required-file negative tests | PASS — 61 PASS, 0 FAIL |
| Model-free development build tests | PASS — 61 PASS, 0 FAIL |
| SHA-256 verification | PASS |
| Public Suffix List attribution | PASS — pinned snapshot and MPL-2.0 notice retained |
| Microsoft policy compatibility | UNCERTAIN — external clarification outstanding |
| Publisher identity/contact | OWNER INPUT REQUIRED |
| Contributor ownership evidence | SEPARATE RIGHTS REVIEW REQUIRED |
| Model-backed AI rights | NO-GO — rights not established |
| Partner Center submission/approval | NOT DONE |

## Third-party aggregate feed remediation — PASS

The uncleared aggregate domain feeds were removed rather than relicensed:

- Deleted the generated aggregate rules file and feed-specific licence files
  from the current release tree.
- Removed the feed generator and feed-specific tests.
- Removed static feed rules from the manifest.
- Removed stale runtime code that attempted to activate the static ruleset.
- Updated public and development build paths to retain only the
  project-maintained curated list and write zero-source metadata.
- Added adversarial staging, ZIP-level, and regression checks.
- Removed feed downloads and generation from public CI.

The merged release commit is `b51a982b864525aedb6d73ff326b85d8e5f301a2`.
The post-merge GitHub Actions run `51573866463` completed successfully.
The public ZIP contains 44 files and is 195.8 KB.

ZIP SHA-256:
`9e5c74bee4601c3ef50f07e47d5b15db47ea5cf92e01c5d9577f36ad5e3dfa8e`.

This remediation reduces domain-list coverage. It does not add image/video AI
inference. Historical Git objects still contain older copies; repository
history was not rewritten.

## Remaining release blockers

1. Microsoft policy clarification from Partner Center.
2. Publisher identity and contact details matching the actual publisher account.
3. Contributor ownership documentation and rights review — OPEN / NO-GO; see `V037_CONTRIBUTOR_OWNERSHIP_EVIDENCE_REGISTER.md` (100-commit metadata audit; no signed rights chain established).
4. Owner review and actual Partner Center submission/approval.
5. Model-backed AI rights and redistribution clearance for any AI-powered release.

## Decision

**The external aggregate-feed rights blocker is CLOSED for the current
model-free public package. Overall store submission remains NO-GO** until the
remaining external, owner, contributor-rights, and model-rights gates are
resolved.
