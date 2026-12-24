# PornGuard AI V037 — Final GO / NO-GO Report

Updated: 24 December 2026 — third-party feed exclusion change under validation.

## Gate results

| Gate | Decision |
|---|---|
| Reproducible public package | Previously PASS |
| Artifact security | Previously PASS |
| Edge regression | Previously PASS on the existing model-free package |
| Website acceptance | Previously PASS on the existing model-free package |
| Privacy disclosure accuracy | Previously PASS |
| Third-party aggregate domain-feed rights | IMPLEMENTED — CI VALIDATION PENDING |
| Public Suffix List attribution | Recorded; MPL-2.0 notice retained |
| Microsoft policy compatibility | UNCERTAIN — external clarification outstanding |
| Publisher identity/contact | OWNER INPUT REQUIRED |
| Production submission | NO-GO |

## Third-party feed remediation

The current change removes the uncleared aggregate domain feeds rather than
claiming redistribution permission:

- Deleted the generated aggregate rules file and its feed-specific licence
  files from the current branch.
- Removed the feed generator and feed-specific tests.
- Removed static feed rules from the extension manifest.
- Changed public build staging to retain only the project-maintained curated
  list, set feed metadata to zero sources, and fail if external feed assets or
  an enabled static feed ruleset reappear.
- Added staging and ZIP-level adversarial tests.
- Removed feed downloading and generation from public CI.

This reduces domain-list coverage. It does not add image/video AI inference.
Historical Git objects still contain older copies; this change does not rewrite
repository history.

## Remaining release blockers

1. Microsoft policy clarification from Partner Center.
2. Publisher identity and contact details matching the actual publisher account.
3. Owner review and actual Partner Center submission/approval.
4. Model-backed AI rights and redistribution clearance.

## Decision

**NO-GO until the updated CI run passes and the remaining external/owner gates
are completed.** The aggregate-feed rights issue is not marked PASS before the
new package and adversarial tests have passed.
