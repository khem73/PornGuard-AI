# PornGuard AI V024 — Provider Adapter Validation

Date: 17 December 2026
Status: RESEARCH. No model integrated.

## A. NudeNet

Production adapter (model_nudenet.js + engine.js). Outputs now feed scoreVerdict in engine.js (moved from policy.js). Behaviour preserved (golden parity tests pass).

## B. Owen XS

Research adapter (owen_scoring.py/.js). Classes NSFL/NSFW/SFW. Tests: clear separation, near ties, exact ties, missing/invalid scores, invalid dimensions, unknown classes. Not authorized for production.

## C. NotSoSafety Nano

FP32/FP16/INT8 research artifacts. Output representation (4 sigmoid labels) can be normalized without changing shared policy. INT8 remains research-only.

## D. General compatibility

Adding a hypothetical provider requires a new adapter + ai_config entry + offscreen import branch. content.js, background.js, policy.js need no model-specific edits. VERIFIED by architecture review.
