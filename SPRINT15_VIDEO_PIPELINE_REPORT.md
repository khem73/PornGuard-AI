# Sprint 15 — Video Pipeline Report

Temporal moderation improvements:
- Bounded frame sampling (default 8 frames).
- Duplicate frame suppression.
- Majority-based aggregation; a single uncertain frame does not flag a video.
- Frame queue with bounded limit.
- Legacy verdict mapping for compatibility.

Tests: `sprint14_context_moderation_test.mjs` (21 passed), `sprint15_moderation_integration_test.mjs` (21 passed).
