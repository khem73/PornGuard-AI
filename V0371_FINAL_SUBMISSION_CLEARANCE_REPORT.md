# PornGuard AI V037.1 — Final Submission Clearance Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Existing PR: #5 (draft, not merged)
Frozen package: dist/pornguard-ai-0.14.1-public-beta.zip
Frozen package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## 1. Summary

V037.1 is a clearance and documentation phase. No product feature was added.
The frozen V037 package, commit history, PR and CI evidence were preserved.
No submission was made to Microsoft Partner Center.

The package itself is internally green: reproducible build, artifact validation,
negative archive cases, Node tests and required-file tests pass. The external
clearance items are not resolved: Microsoft policy compatibility, website
acceptance in a clean environment, owner-supplied listing details and
third-party provenance pinning.

## 2. Deliverables

1. V0371_FINAL_SUBMISSION_CLEARANCE_REPORT.md
2. V0371_THIRD_PARTY_RIGHTS_EVIDENCE.md
3. V0371_STORE_CLAIM_AUDIT.md
4. V0371_MICROSOFT_POLICY_CLARIFICATION_DRAFT.md
5. V0371_TEST_AND_EVIDENCE_MATRIX.md
6. V0371_OWNER_ACTION_CHECKLIST.md

Supporting corrections:
- V037_FINAL_GO_NO_GO_REPORT.md: CI row corrected to push run 50504375646
  and PR run 50504380102.
- V037_EDGE_RELEASE_CANDIDATE_REPORT.md: CI section corrected to the same runs.
- tools/v037_test_summary.json: CI run URLs and artifact URL corrected.

## 3. Baseline and history

- V037 branch: release/v037-edge-production-candidate.
- V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e.
- V037.1 branch: release/v037.1-final-submission-clearance, created from the
  exact V037 HEAD.
- PR #5 remains draft and was not merged.
- No history was rewritten.

## 4. CI evidence

Final V037 CI runs:
- Push run: https://github.com/khem73/PornGuard-AI/actions/runs/50504375646
  (event push, SUCCESS, HEAD 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e).
- Pull request run: https://github.com/khem73/PornGuard-AI/actions/runs/50504380102
  (event pull_request, SUCCESS, same HEAD).
- CI artifact: https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17316008591/zip.

Earlier V037 runs 50504160630 and 50504146238 are historical only.

## 5. Inherited versus fresh evidence

V037 and V037.1 changed no extension source code. The Edge browser suites
were run in V036 on identical code and are labelled as inherited in
V0371_TEST_AND_EVIDENCE_MATRIX.md. They are not reported as fresh V037
browser tests. The website acceptance suite remains BLOCKED and is not
reported as PASS.

## 6. Verdicts

- Engineering readiness: CONDITIONAL.
  Reason: build, artifact, Node and required-file checks pass; Edge browser
  evidence is inherited, not fresh; website acceptance is blocked.

- Third-party rights readiness: CONDITIONAL.
  Reason: licences are present and compatible; StevenBlack and oisd upstream
  revisions are not pinned, so provenance is not proven.

- Microsoft policy readiness: NO-GO.
  Reason: compatibility for a content blocker that names adult content is
  UNCERTAIN and no Microsoft response has been received.

- Listing and privacy readiness: CONDITIONAL.
  Reason: listing and privacy materials are prepared, but claims need the
  revisions in V0371_STORE_CLAIM_AUDIT.md and owner-supplied URLs and details
  are missing.

- Distribution readiness: NO-GO.
  Reason: external clearance items remain unresolved and no owner approval for
  submission has been given.

## 7. Unresolved blockers

1. Microsoft policy compatibility is UNCERTAIN.
   Owner or contractor: owner submits the clarification request; contractor
   maintains the draft.

2. Website acceptance is BLOCKED by corporate proxy policy.
   Owner or contractor: owner provides an approved runner or clean environment;
   contractor runs or documents it.

3. StevenBlack upstream commit is not pinned.
   Owner or contractor: contractor implements; owner approves any list refresh.

4. oisd upstream snapshot is not pinned.
   Owner or contractor: contractor implements; owner approves any list refresh.

5. Owner-supplied support URL, privacy policy URL and publisher details are
   missing.
   Owner or contractor: owner supplies.

6. Store claims need revision for Shorts and Reels scope and domain count.
   Owner or contractor: contractor prepares; owner approves.

7. Product name "PornGuard AI" may imply AI in a model-free package.
   Owner or contractor: owner decides; contractor documents.

## 8. What was not done

- No submission to Microsoft Partner Center.
- No release or signing-key operation.
- No merge of PR #5.
- No deletion of branches, tags, historical packages or CI evidence.
- No change to the frozen V037 package.
- No bypass of network security controls.

## 9. Next step

Owner reviews the six V037.1 reports, supplies the missing listing details,
submits or approves the Microsoft policy clarification request, and decides
whether to authorize any further provenance work. Submission remains blocked
until those items are resolved.