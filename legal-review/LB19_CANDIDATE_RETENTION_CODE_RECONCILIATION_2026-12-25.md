# LB-19 Candidate Retention Code Reconciliation

Date: 25 December 2026
Repository: khem73/PornGuard-AI
Candidate source line: `work/ai-production-candidate-20261224`
Candidate ZIP SHA-256 recorded in the 24 December final gate: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e`
Status: SOURCE-LEVEL RECONCILIATION ONLY. NOT AN INDEPENDENT PRIVACY ACCEPTANCE OR RELEASE APPROVAL.

## Finding

The older `legal-review/DATA_FLOW_AND_RETENTION_REPORT.md` says that media-verdict memory has no automatic expiry and remains until cleared or evicted by the entry limit. That statement is stale for the 0.16.0 AI-enabled candidate examined here.

The candidate code defines `MEMORY_MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000` in `extension/background.js`. Its `memoryExpectation()` passes that value as `maxAgeMs`. `extension/policy.js`'s `rememberedVerdict()` rejects records whose timestamp is invalid, more than 30 days old, or more than 60 seconds in the future. During `loadMemory()`, rejected records are omitted and a save is scheduled; when a cached verdict is requested, invalid/expired entries are deleted and a save is scheduled. Writes are consent-gated and capped at 5,000 entries.

The candidate-specific `store/privacy.html` statement that media-verdict memory has a 30-day maximum age is therefore supported by this source inspection. The older generic data-flow report must not be reused unchanged as a description of this candidate's retention behavior.

## Evidence inspected

- `extension/background.js`: `MEMORY_LIMIT`, `MEMORY_MAX_AGE_MS`, `memoryExpectation()`, `loadMemory()`, `scheduleSave()`, `saveNow()`, and cached-verdict handling.
- `extension/policy.js`: `rememberedVerdict()` timestamp and `maxAgeMs` validation.
- `store/privacy.html`: candidate-specific local-storage and retention disclosure.
- `legal-review/DATA_FLOW_AND_RETENTION_REPORT.md`: older report containing the superseded no-expiry statement.

## Remaining LB-19 work — still open

This source reconciliation does not establish:
1. Runtime behavior on a clean exact candidate ZIP, including expiry boundary tests and consent-revocation races.
2. Complete network capture and independent verification of all egress paths.
3. Independent privacy review of the exact package and all browser permissions.
4. Supplied operator identity, address, privacy/support contact, and approved retention commitments.
5. Publication of a final privacy policy at a stable public URL.
6. Candidate-matched Chrome Web Store and Edge Add-ons privacy declarations and qualified review.

## Disposition

- Source-level retention statement for the inspected candidate: RECONCILED.
- Historical data-flow report: requires a dated superseding addendum before it is reused for this candidate.
- LB-19: OPEN.
- `public_distribution_authorized`: remains `false`.

No test execution, external privacy review, legal approval, or distribution authorization is claimed by this document.
