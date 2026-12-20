# Sprint 14 Addendum — Context-Aware Content Moderation

Date: 20 December 2026

## Implemented

- `extension/moderation_policy.js`
  - Provider-independent moderation taxonomy: ordinary, suggestive, explicit, uncertain.
  - Decisions: allow, blur, block, uncertain.
  - Balanced and strong profiles.
  - Independent suggestive-content action: allow, blur or block.
  - Reason code and provenance on every decision.
  - Clothing, skin or ordinary affection do not become explicit by themselves.
  - Invalid, unknown, unsupported or low-confidence evidence stays uncertain.

- `extension/temporal_moderation.js`
  - Bounded frame aggregation.
  - Duplicate-frame suppression.
  - Majority and uncertainty handling.

## Tests

- `tools/sprint14_context_moderation_test.mjs`: 21 passed.

## Remaining work

- Full wiring into browser action and settings UI is not complete.
- Real provider evidence for context categories is not available.
- Actual sensitive-content accuracy evaluation remains a separate qualified-adult task.