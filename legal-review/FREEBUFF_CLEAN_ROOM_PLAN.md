# Freebuff Clean-Room Replacement Plan

Date: 22 December 2026
Project: PornGuard AI
Status: Plan only. No replacement has been performed. No merge, publication or distribution.

## 1. Why Path B

Path A is incomplete. Freebuff's agent cannot supply the documentary evidence required. The affected functionality must be replaced through a genuine independent clean-room process, or the project must remain rights-unresolved.

## 2. Scope of replacement

Replace the functionality introduced or modified by the eight Freebuff commits, specifically these extension capabilities:

1. Context moderation integration (background.js, content.js, moderation_policy.js, policy.js, settings.js, temporal_moderation.js).
2. AI orchestrator integration into offscreen runtime (ai_orchestrator.js, background.js, model_capabilities.js, moderation_policy.js, offscreen.js, policy.js).
3. Reliability, video pipeline and performance qualification (background.js, offscreen.js).
4. AI capability lab, model bake-off and contextual inference engine (ai_orchestrator.js, model_capabilities.js, model_consensus.js, moderation_policy.js, temporal_moderation.js).
5. Security, privacy, supply-chain and production readiness documentation and tooling (tools/sprint17_security_test.mjs and related reports).

The replacement must reproduce the user-facing behaviour, not the implementation.

## 3. Independence requirement (mandatory, not waivable)

A developer or AI agent that has inspected or generated the disputed implementation cannot be a replacement author. This includes Buffy and any other Freebuff agent that has read the affected source, diffs, commit history, AI coding transcripts, or implementation-specific materials.

Required separation:

- Replacement authors must have no access to the affected source code, diffs, commit history, AI transcripts or implementation-specific materials.
- Replacement authors may receive only a separately prepared functional requirements specification.
- Freebuff may coordinate (scheduling, payment, review logistics) but may not author or review implementation details.

## 4. Replacement process

1. Prepare a functional requirements specification (FRS) derived from user-facing behaviour and existing tests, not from implementation. The FRS must be reviewed and approved by the project owner and a qualified reviewer before implementation starts.
2. Recruit independent developers with documented identities (names, contact, engagement terms).
3. Collect developer independence declarations: each developer confirms in writing that they have not inspected the disputed source, diffs, history, transcripts or implementation materials.
4. Implement from scratch, without copying or adapting the disputed implementation.
5. Write tests demonstrating that the required user-facing functionality works.
6. Produce a file-by-file replacement and removal report.
7. Produce a fresh dependency and third-party licence inventory.
8. Produce reproducible build and test evidence.
9. Submit all artefacts for qualified review.

## 5. Deliverables required for Path B completion

1. Functional requirements specification (FRS).
2. Developer identity records and engagement terms.
3. Signed independence declarations.
4. Replacement source code developed from scratch.
5. Tests with results.
6. File-by-file replacement and removal report.
7. Dependency and third-party licence inventory.
8. Reproducible build and test evidence.
9. Qualified review acceptance.

## 6. Freebuff's role and limits

- Freebuff (via Buffy) may prepare the FRS from user-facing behaviour and tests, provided Buffy does not reproduce implementation-specific material in the FRS. Buffy must flag any risk of leakage.
- Freebuff may coordinate recruitment and logistics.
- Freebuff may not author replacement code.
- Freebuff may not review implementation details for correctness beyond build/test reproducibility.
- Freebuff may not declare the replacement complete. Only a qualified reviewer may accept it.

## 7. Evidence preservation

- Do not erase or rewrite existing Git history.
- Preserve all eight commits and their attribution.
- Propose a distribution approach for qualified review only.

## 8. Current status

- No replacement has been performed.
- No independent developers have been recruited.
- No FRS has been prepared.
- No independence declarations exist.
- Path B is NOT COMPLETE.