# Freebuff Contributor Rights Resolution

Date: 23 December 2026
Status: Evidence preparation. Not legal advice.

## 1. Eight Freebuff commits (full SHAs)

1. 76764360d6692665f5b742b5e3a20ef249a61036 — Sprint 19: integrate AI orchestrator into offscreen runtime
2. c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85 — Update Sprint 18 final SHA
3. c13a3e740cf89a66f7d5743b3e524c29a3bf93d7 — Sprint 18: AI capability lab, model bake-off and contextual inference engine
4. c3f337b622309ff516c0bf6e67e90d2adcd398d7 — Sprint 17: security, privacy, supply-chain and production readiness
5. ad6225a976bc53a4212e66ed57885b3eb0505a87 — Sprint 16: reliability, video pipeline and performance qualification
6. fd1956bf553bc37dce17b557af4f2e467f7e0583 — Final SHA update
7. 73a0ef6cb66d180e7895eba29dc5aa19eede3d1d — Update final SHA in Sprint 15 report
8. 0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23 — Sprint 15: end-to-end context moderation integration

All authored and committed by Freebuff <dev@freebuff.com>.

## 2. Affected extension files (11 JS files)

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

## 3. Identity and authorization status

- Account/operator: Freebuff <dev@freebuff.com>. Whether this account was
  operated by Freebuff, Inc. or another authorized person is not established
  by commit metadata alone.
- No written assignment, CLA or contractor agreement is present in the
  repository.
- Applicable terms and permissions at the time are not documented in-repo.

## 4. Required rights solution

Freebuff must provide written confirmation from an authorized representative
that the affected contributions may remain in PornGuard AI and be commercially
distributed, or a signed assignment/licence covering browser-extension
distribution, commercial use, modification, maintenance, redistribution and
future versions.

If Freebuff does not own or control the rights, the actual rights holder and
required evidence must be identified.

## 5. Contingency: clean-room replacement plan

If ownership cannot be established:
- Files needing replacement: the 11 JS files listed above (AI orchestrator,
  moderation policy, consensus, temporal moderation, model capabilities,
  and their integration points in background/content/offscreen/settings).
- Functionality to preserve: AI orchestration, moderation decisions, model
  capability checks, temporal moderation, content-script integration.
- Existing tests that must continue passing: sprint15/16/17 acceptance
  matrices and model-backed build checks.
- New regression tests: unit tests for moderation_policy, temporal_moderation,
  model_capabilities, ai_orchestrator.
- Estimated scope: medium-to-large (weeks of engineering). Do not delete or
  rewrite affected code silently.

No agreement has been fabricated or backdated. Any required agreement must be
handled by the appropriate authorized adult or rights holder.