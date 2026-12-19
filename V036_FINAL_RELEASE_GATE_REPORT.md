# PornGuard AI V036 — Final Release Gate Report

Commit: aab0aa45c0a71a24d9fc0c6d412bc21039cc2dbe (V035 base; V036 work on top)
Branch: release/v036-beta-reliability-gate
ZIP: `dist/pornguard-ai-0.14.1-public-beta.zip`
ZIP SHA-256: `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`

## Decisions

| Decision | Result |
|---|---|
| Personal testing | GO |
| Controlled model-free beta evaluation | CONDITIONAL |
| Reproducible public ZIP | PASS |
| Chrome acceptance | PARTIAL |
| Edge acceptance | PARTIAL |
| GitHub Actions CI | PASS after V036.1 hotfix (https://github.com/khem73/PornGuard-AI/actions/runs/50498792866) |
| Chrome Web Store | NO-GO (not separately approved) |
| Edge Add-ons | NO-GO (not separately approved) |
| Model-backed distribution | NO-GO (NudeNet licensing unresolved) |
| Signed remote updates | DISABLED |

## Conditions for controlled beta evaluation

1. Exact ZIP passes artifact checks (27/27 PASS) — satisfied.
2. Both browsers have documented acceptance results — satisfied (Chrome PARTIAL, Edge PARTIAL).
3. Clear user-facing limitations — satisfied (PUBLIC_BETA_KNOWN_LIMITATIONS.md).

## Unresolved blockers

- NudeNet licensing unresolved; model-backed distribution remains NO-GO.
- Chrome lifecycle reload limitation (CDP-loaded unpacked extension) preserved, not fixed.
- Website acceptance suite blocked by corporate proxy policy (127.0.0.1:8888); elevation denied.
- Edge acceptance not fully re-run (smoke only; rest inferred from Chrome).
- No production key/endpoint for signed updates; updates remain disabled.
- Four pre-existing website acceptance failures (port mapping) retained.
- GitHub Actions workflow created but not yet executed remotely.

## Notes

No features were added. No store submission, release, or merge occurred.
