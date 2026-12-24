# Freebuff-Attributed Contribution Scope and Independent Replacement Plan

Date: 24 December 2026
Branch: `work/ai-production-candidate-20261224`
Purpose: narrow the LB-13 code-scope question using primary GitHub commit records and define a valid path if ownership/permission cannot be established.

## 1. Primary attribution result

The eight commits previously identified were fetched from GitHub's primary commit API. All eight report both author and committer as `Freebuff <dev@freebuff.com>`, dated 20 December 2026.

- Five substantive commits contain extension/runtime code, tests, tooling or engineering reports.
- Three commits (`73a0ef6`, `fd1956b`, `c46f0ef`) only update SHA values in sprint reports.
- The five substantive commit messages carry Freebuff-generated and/or co-author markers.
- This is account/commit attribution evidence. It does not establish a natural person's identity, account control, line-level authorship, copyright title, authority, assignment or licence.

## 2. Exact substantive commit scope

| Commit | Purpose | Runtime/source paths changed | Other changed paths |
|---|---|---|---|
| `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` | Sprint 15 context moderation integration | `extension/background.js`, `content.css`, `content.js`, `moderation_policy.js`, `policy.js`, `settings.js`, `temporal_moderation.js` | Sprint 15 reports, acceptance matrix, moderation integration test, model-free test |
| `ad6225a976bc53a4212e66ed57885b3eb0505a87` | Sprint 16 reliability and temporal pipeline | `extension/background.js`, `extension/offscreen.js` | Sprint 16 reports, reliability test |
| `c3f337b622309ff516c0bf6e67e90d2adcd398d7` | Sprint 17 security/privacy/supply-chain evidence | No extension runtime source changed | Sprint 17 reports and security test |
| `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` | Sprint 18 AI capability/orchestration work | `extension/ai_orchestrator.js`, `model_capabilities.js`, `model_consensus.js`, `moderation_policy.js`, `temporal_moderation.js` | Model-card template, handover, benchmark harness/schema, training-config schema, tests and benchmark record |
| `76764360d6692665f5b742b5e3a20ef249a61036` | Sprint 19 offscreen orchestrator integration | `extension/ai_orchestrator.js`, `background.js`, `model_capabilities.js`, `moderation_policy.js`, `offscreen.js`, `policy.js` | Benchmark harness and benchmark record |

The principal unique runtime/source files touched across the five substantive commits are:

1. `extension/background.js`
2. `extension/content.css`
3. `extension/content.js`
4. `extension/moderation_policy.js`
5. `extension/policy.js`
6. `extension/settings.js`
7. `extension/temporal_moderation.js`
8. `extension/offscreen.js`
9. `extension/ai_orchestrator.js`
10. `extension/model_capabilities.js`
11. `extension/model_consensus.js`
12. `tools/model_bakeoff.py`

The commit-level file lists and line-change counts are available directly from the GitHub commit API. This inventory narrows the code scope; it is not a line-by-line authorship finding. Later commits may have modified the same files, so the current file contents cannot be attributed wholesale to the Freebuff account.

## 3. Practical consequences for LB-13

The evidence supports a narrower question than "who wrote the entire project?": which parts of these 12 source/tool files were introduced or changed in the five substantive Freebuff-attributed commits, and what permission covers those contributions?

The existing historical output-ownership clause and conditional repository-contribution terms remain research leads only until the exact historical version, account acceptance and selected repository snapshot are authenticated. GitHub's repository licence may provide a separate contributor-licence route only if its conditions and contributor authority are established. No ownership transfer or permission is inferred from the commit metadata.

## 4. If rights cannot be established: bounded independent replacement route

A genuinely independent replacement must be performed by a developer who has not inspected the disputed implementation and is not given the disputed source or patches. This report is a scope inventory, not a clean-room implementation specification for copying the old code.

A separate developer may be given only independently prepared functional requirements, for example:
- configurable moderation decisions and settings validation/persistence;
- a distinct uncertain state for missing, invalid or contradictory evidence;
- bounded temporal aggregation and queue limits;
- an offscreen classification lifecycle with stale-provider protection;
- explicit model capability metadata and documented limitations;
- a benchmark harness that reports unavailable measurements honestly.

The independent developer must create new implementation and new tests from those requirements, not translate or adapt the Freebuff-authored source or its tests. Preserve the independent developer's dated work records, design notes, source history, test results and authorship/assignment agreement. Afterward, a separate reviewer can assess functional parity and run the project tests. A similarity check may be performed after implementation by a reviewer who did not author the clean-room replacement.

**Important limitation:** the assistant conducting this repository audit has inspected commit patches and therefore cannot act as the independent clean-room implementer. This document does not claim that a clean-room replacement has occurred.

Before replacing entire files, map later non-Freebuff edits and preserve independently owned work. A file touched by a Freebuff commit is not automatically wholly Freebuff-owned.

## 5. Immediate missing primary evidence

1. Owner-held original service terms and any separate repository-contribution terms accepted for the relevant account.
2. An authenticated account export or provider record showing the connected repository, acceptance timestamp, exact terms version and selected repository snapshot, if any.
3. Authenticated clarification from the relevant rights-holder identifying the legal person behind the `dev@freebuff.com` account, authority over the five substantive commits, and the licence/assignment covering their changed code.
4. Any owner-held contractor agreement, CLA, invoice, delivery record or assignment that covers the same work.

No private account was accessed, no service age/eligibility requirement was bypassed, no external message was sent, and no agreement was created or inferred by this audit.

## 6. Disposition

LB-13 remains **PARTIAL PASS — attribution and scope inventory completed; ownership/permission NOT CLEARED**. The exact code scope is now materially narrower and a valid replacement route is defined, but neither authenticated rights evidence nor a completed independent replacement exists. Do not set any ownership or distribution clearance flag based on this document.
