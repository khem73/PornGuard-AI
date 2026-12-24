# AI Candidate Hardening Audit — 24 December 2026

## Scope

This record covers the PornGuard AI 0.16.0 AI-enabled review candidate only. It is not a rights opinion and does not authorize distribution.

## Baseline artifact inspected

- GitHub Actions run: 51529282059
- Artifact ID: 17744122883
- Candidate ZIP SHA-256: 041491ee15f6524560020cc7a884e10a92d6f46bf13902070038202b33682da7
- Corresponding-source ZIP SHA-256: e4738f1986fe78e7d41384ef48669364de0aa439710331ef4e5dbece5e4abc6e
- Baseline package members: 91
- Baseline corresponding-source members: 97

## Verified feed exclusion

Direct inspection of both nested ZIPs confirmed:

- `blocklist.txt` is empty.
- `rules/adult.json` contains an empty array.
- `blocklist-meta.json` reports zero entries, zero rules, and no sources.
- `blocklist-provenance.json` reports no third-party domain feeds and no default domain list.
- No StevenBlack or OISD feed snapshots or corresponding licence files are present in either archive.

This verifies exclusion from this exact 0.16.0 candidate. It does not clear historical repository objects, earlier releases, or historical derived data.

## Legacy-module issue found and remediated in candidate builder

The baseline package contained dormant files that were not part of the active NotSoSafety provider path:

- `engine.js` — legacy NudeNet-specific detector implementation; no imports/references from the active runtime.
- `model_owen_xs.js` — referenced only by the dormant experimental provider factory.
- `provider_factory_experimental.js` — not used by the active provider factory.
- `provider_factory_public.js` — not referenced by the AI candidate runtime.

The active `provider_factory.js` statically allowlists only `notsosafety-nano-experimental` and loads `model_notsosafety.js`.

The candidate builder now removes those four dormant files from the staged AI candidate before packaging. The exact-package test now rejects their presence. The builder also removes a stale NudeNet-specific performance comment from the staged `offscreen.js`. Repository history is not rewritten and the files remain in historical source history.

## Local package-fixture verification

A reconstructed package fixture applying the same four-file exclusion and corresponding-source update passed `tools/ai_review_candidate_test.py`.

- Fixture package members: 87
- Fixture corresponding-source members: 93
- Fixture package SHA-256: `218e44b37ec24c0d9cff06dbd9f458892317b675a509212029505c1aea8158ea`
- Fixture source SHA-256: `e62259837e76c0963b4b4980681e6e7b36634dd24d12def1e3ba5a5a4962512d`

These are local fixture hashes, not GitHub Actions build outputs. The official workflow must rebuild the candidate and pass its exact ZIP and Chrome/Edge acceptance jobs before this remediation is treated as CI-verified.

## Remaining release controls

- `public_distribution_authorized` remains false.
- `training_data_cleared` remains false.
- Historical third-party rights remain unresolved.
- No legal, contributor-ownership, privacy, or adult-operator authorization is inferred from this technical cleanup.
