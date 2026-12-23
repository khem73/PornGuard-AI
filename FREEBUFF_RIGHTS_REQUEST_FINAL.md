# Freebuff Rights Clarification Request — FINAL SEND-READY (NOT SENT)

Date: 23 December 2026
Status: Send-ready draft. NOT SENT. Requires project-owner approval before sending.
Do not send without explicit approval. No external correspondence has been made.

## Addressee

Authorized representative, Freebuff, Inc. (or the entity operating the Freebuff
developer account and the dev@freebuff.com commit identity).

## Subject

Rights clarification for Freebuff-authored contributions in PornGuard AI
(browser extension, Manifest V3).

## Verification of commits and affected files

All eight commit SHAs were verified as valid commits in the PornGuard AI
repository (git cat-file -t returned "commit" for each).

1. 76764360d6692665f5b742b5e3a20ef249a61036
2. c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85
3. c13a3e740cf89a66f7d5743b3e524c29a3bf93d7
4. c3f337b622309ff516c0bf6e67e90d2adcd398d7
5. ad6225a976bc53a4212e66ed57885b3eb0505a87
6. fd1956bf553bc37dce17b557af4f2e467f7e0583
7. 73a0ef6cb66d180e7895eba29dc5aa19eede3d1d
8. 0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23

The 11 affected extension JavaScript files:

- extension/ai_orchestrator.js
- extension/background.js
- extension/model_capabilities.js
- extension/moderation_policy.js
- extension/offscreen.js
- extension/policy.js
- extension/model_consensus.js
- extension/temporal_moderation.js
- extension/content.js
- extension/settings.js
- (plus report/JSON files in some commits)

## Background

PornGuard AI is a browser extension (Manifest V3) under development. The project
repository contains 8 commits authored and committed by the account
"Freebuff <dev@freebuff.com>". Those commits touch 11 extension JavaScript files.

## Questions

1. Identity and authority: who operated the dev@freebuff.com commit account, and
   under what arrangement (employee, contractor, service)?
2. Applicable historical service/repository terms at the time of contribution.
3. Whether Freebuff owns or controls rights to these contributions.
4. Whether the contributions may remain in a commercially distributed browser
   extension (Chrome/Edge).
5. Whether Freebuff can provide a written assignment or a broad, perpetual,
   worldwide, royalty-free licence covering distribution, commercial use,
   modification, maintenance, redistribution and future versions.
6. If Freebuff does not own or control the rights, identify the actual rights
   holder and required evidence.

## Requested outcome

A written rights confirmation or signed instrument from an authorized
representative. An AI-generated response is not a signed company authorization.
No contributor agreement is manufactured by this project.

## Fallback if rights cannot be established

A clean-room replacement scope for the 11 affected files, preserving
functionality (AI orchestration, moderation decisions, model capability checks,
temporal moderation, content-script integration), existing tests and adding
regression tests. Replacement will not be performed without proof of necessity.

## Restrictions

This document is not sent. No external correspondence without project-owner
approval. Do not bypass account requirements or misrepresent eligibility.
public_distribution_authorized remains false until written evidence is received.