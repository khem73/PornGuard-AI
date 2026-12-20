# Classification Architecture V2 (Proposal)

Date: 20 December 2026

Status: PROPOSAL ONLY. No shared production contract changed. Compatibility tests required before any change.

## 1. Principles

- Model outputs and product policy stay separate.
- Original class labels and probabilities are preserved verbatim.
- Failed inference never means safe.
- Malformed or contradictory evidence is rejected.
- NSFL stays separate from NSFW.
- No invented explicit or suggestive probabilities.
- Uncertainty and unsupported categories are first-class states.

## 2. Evidence schema (proposed additions, not yet applied)

Existing `pornguard-evidence/1` is sufficient to preserve class probabilities. Proposed optional fields, additive only:

- `classProbabilities`: array of `{ label, score }` (already `classes`).
- `modelOutputKind`: `detection` | `classification` | `multilabel` (already `type`).
- `uncertainty`: `{ nearTie, margin, topLabel }` (optional, adapter-provided).
- `productVerdict`: remains derived by policy, never stored as model output.

No breaking change to existing fields.

## 3. Provider contract

A provider returns:
- `verdict`: model-level hint only (`unknown` for research models).
- `evidence`: normalized evidence.
- `error`: only on failure.

Product policy (`verdictFromEvidence`) derives the final verdict from evidence. Research models return `unknown` status, so policy returns `unknown-evidence` error and never safe.

## 4. Detection vs classification

- Detection: regions with labels and boxes; `type: detection`; policy uses explicit/suggestive scores from region labels.
- Classification: whole-image class probabilities; `type: classification`; policy needs an approved mapping or returns unknown.
- Multilabel: per-label scores; `type: multilabel`; policy needs an approved mapping or returns unknown.

## 5. Uncertainty handling

- Near-tie margin (e.g. 0.10) flags `nearTie`.
- Exact tie follows pinned class order.
- Uncertain predictions return status `unknown`, never safe.
- Unsupported classes return status `unsupported`.

## 6. Compatibility test requirement

Before changing `evidence.js` or `policy.js`, add tests proving:
- Existing evidence still validates.
- Old cached records are rejected or migrated safely.
- Unknown/unsupported never become safe.