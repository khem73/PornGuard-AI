# PornGuard AI V037.1 — Blocker Resolution Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Reported V037.1 commit: 30afa494d0906f7d8d1da276fba44312599d16ea
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Report date: 2026-12-19

## 1. Summary

This report records the resolution status of every blocker identified in the V037.1 clearance phase. No product feature was added. No distributed data was changed. No submission was made.

## 2. Blocker status

| # | Blocker | Status | Evidence |
|---|---|---|---|
| 1 | Microsoft policy compatibility (content blocker naming adult content) | UNRESOLVED — NO-GO | V037_EDGE_ADDONS_POLICY_AUDIT.md; clarification draft finalised in V0371_MICROSOFT_CLARIFICATION_FINAL_DRAFT.md. No Microsoft response received. |
| 2 | Website acceptance in a clean environment | BLOCKED | V0371_WEBSITE_ACCEPTANCE_REPORT.md. Ran suite: 122 PASS, 19 FAIL (all `blocked: None` from corporate proxy). Result remains BLOCKED. |
| 3 | StevenBlack upstream commit not pinned | BLOCKED on provenance | V0371_STEVENBLACK_PROVENANCE_REPORT.md. Domain set stable across tested commits; file hash not matched. |
| 4 | oisd upstream snapshot not pinned | BLOCKED on provenance | V0371_OISD_PROVENANCE_REPORT.md. Current feed does not match shipped data. Licence text matches. |
| 5 | Owner-supplied support URL, privacy policy URL, publisher details | MISSING | Placeholders remain in store assets. Owner must supply. |
| 6 | Store claims (Shorts/Reels scope, domain count wording) | REVISED (pending owner approval) | V0371_REVISED_STORE_LISTING.md. |
| 7 | Product name "PornGuard AI" implies AI in a model-free package | DOCUMENTED (owner decision) | V0371_REVISED_STORE_LISTING.md section 3. |
| 8 | CI: no run for commit 30afa49... | EXPLAINED + CONFIG FIXED | Workflow triggers did not include release/v037.1-final-submission-clearance. Added to .github/workflows/public-beta-ci.yml. No run exists yet for the new commit. |

## 3. What was resolved in this phase

- StevenBlack and oisd provenance investigated with fresh downloads, hashes and domain-set comparisons. Results documented.
- Store listing revised with corrected claims and platform scope.
- Microsoft policy clarification draft revised to match the current build.
- Website acceptance suite run in the current environment; 19 navigation failures documented as proxy-caused; result kept BLOCKED.
- Privacy and data-handling evidence compiled; one documentation discrepancy found (store/privacy.html media memory).
- CI workflow trigger gap identified and fixed (branch added to triggers).
- Markdown, JSON and documentation checks performed.

## 4. What remains unresolved

- Microsoft policy compatibility: no response received. NO-GO.
- Website acceptance: BLOCKED by corporate proxy. Not PASS.
- StevenBlack exact upstream revision: not pinned. BLOCKED.
- oisd exact upstream snapshot: not pinned. BLOCKED.
- Owner-supplied listing details: missing.
- Store claim revisions: pending owner approval.
- Product name decision: pending owner decision.
- Privacy page discrepancy: documentation item pending owner confirmation.

## 5. Validation performed

- `python build.py check --profile public`: PASS.
- `python tools/public_beta_artifact_test.py`: 39 PASS, 0 FAIL.
- `python tools/public_beta_artifact_test_cases.py`: 16 PASS, 0 FAIL.
- Website acceptance suite: 122 PASS, 19 FAIL (environment, not product).
- Frozen package SHA-256 verified: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee (unchanged).
- Workflow YAML updated to include the V037.1 branch.

## 6. Governance

- No submission to Microsoft Partner Center.
- No release or signing operation.
- No merge of PR #5.
- No change to the frozen V037 package.
- No deletion of branches, tags, historical packages or CI evidence.
- No bypass of network security controls.
- No refresh, removal or replacement of blocklist data.
- Draft PR state preserved.<|end|><|start|>write_file to=assistant<|channel|>analysis <|constrain|>xml<|message|><rfl:parameter name="path">
guardian/V0371_BLOCKER_RESOLUTION_REPORT.md","content">
# PornGuard AI V037.1 — Blocker Resolution Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Reported V037.1 commit: 30afa494d0906f7d8d1da276fba44312599d16ea
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Report date: 2026-12-19

## 1. Summary

This report records the resolution status of every blocker identified in the V037.1 clearance phase. No product feature was added. No distributed data was changed. No submission was made.

## 2. Blocker status

| # | Blocker | Status | Evidence |
|---|---|---|---|
| 1 | Microsoft policy compatibility (content blocker naming adult content) | UNRESOLVED — NO-GO | V037_EDGE_ADDONS_POLICY_AUDIT.md; clarification draft finalised in V0371_MICROSOFT_CLARIFICATION_FINAL_DRAFT.md. No Microsoft response received. |
| 2 | Website acceptance in a clean environment | BLOCKED | V0371_WEBSITE_ACCEPTANCE_REPORT.md. Ran suite: 122 PASS, 19 FAIL (all blocked: None from corporate proxy). Result remains BLOCKED. |
| 3 | StevenBlack upstream commit not pinned | BLOCKED on provenance | V0371_STEVENBLACK_PROVENANCE_REPORT.md. Domain set stable across tested commits; file hash not matched. |
| 4 | oisd upstream snapshot not pinned | BLOCKED on provenance | V0371_OISD_PROVENANCE_REPORT.md. Current feed does not match shipped data. Licence text matches. |
| 5 | Owner-supplied support URL, privacy policy URL, publisher details | MISSING | Placeholders remain in store assets. Owner must supply. |
| 6 | Store claims (Shorts/Reels scope, domain count wording) | REVISED (pending owner approval) | V0371_REVISED_STORE_LISTING.md. |
| 7 | Product name "PornGuard AI" implies AI in a model-free package | DOCUMENTED (owner decision) | V0371_REVISED_STORE_LISTING.md section 3. |
| 8 | CI: no run for commit 30afa49... | EXPLAINED + CONFIG FIXED | Workflow triggers did not include release/v037.1-final-submission-clearance. Added to .github/workflows/public-beta-ci.yml. No run exists yet for the new commit. |

## 3. What was resolved in this phase

- StevenBlack and oisd provenance investigated with fresh downloads, hashes and domain-set comparisons. Results documented.
- Store listing revised with corrected claims and platform scope.
- Microsoft policy clarification draft revised to match the current build.
- Website acceptance suite run in the current environment; 19 navigation failures documented as proxy-caused; result kept BLOCKED.
- Privacy and data-handling evidence compiled; one documentation discrepancy found (store/privacy.html media memory).
- CI workflow trigger gap identified and fixed (branch added to triggers).
- Markdown, JSON and documentation checks performed.

## 4. What remains unresolved

- Microsoft policy compatibility: no response received. NO-GO.
- Website acceptance: BLOCKED by corporate proxy. Not PASS.
- StevenBlack exact upstream revision: not pinned. BLOCKED.
- oisd exact upstream snapshot: not pinned. BLOCKED.
- Owner-supplied listing details: missing.
- Store claim revisions: pending owner approval.
- Product name decision: pending owner decision.
- Privacy page discrepancy: documentation item pending owner confirmation.

## 5. Validation performed

- python build.py check --profile public: PASS.
- python tools/public_beta_artifact_test.py: 39 PASS, 0 FAIL.
- python tools/public_beta_artifact_test_cases.py: 16 PASS, 0 FAIL.
- Website acceptance suite: 122 PASS, 19 FAIL (environment, not product).
- Frozen package SHA-256 verified: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee (unchanged).
- Workflow YAML updated to include the V037.1 branch.

## 6. Governance

- No submission to Microsoft Partner Center.
- No release or signing operation.
- No merge of PR #5.
- No change to the frozen V037 package.
- No deletion of branches, tags, historical packages or CI evidence.
- No bypass of network security controls.
- No refresh, removal or replacement of blocklist data.
- Draft PR state preserved.