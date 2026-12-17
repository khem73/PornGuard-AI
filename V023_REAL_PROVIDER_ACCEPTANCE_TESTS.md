# PornGuard AI V023 — Real Provider Acceptance Test Contract

Date: 17 December 2026
Status: TEST CONTRACT. Model-independent. No model integrated.

Every future real AI provider must pass all of the following before production use.

## A. Initialization
- Load succeeds on a clean profile.
- Load failure is recoverable (retry succeeds).
- Repeated init does not leak (single session).
- isReady/isLoading report correctly.

## B. Valid input handling
- Accepts bytes + mime; decodes valid images.
- Rejects empty, oversized, undecodable images with error (never safe).

## C. Model-specific preprocessing
- Documented input dimensions, color format, normalization.
- Deterministic output for identical input.

## D. Output shape validation
- Rejects wrong dimensions, wrong rank, wrong channel count.

## E. Class mapping
- Adapter maps native labels to normalized evidence; shared policy never parses native labels.

## F. Score validation
- Rejects NaN, Infinity, out-of-range, missing scores.

## G. Shared policy routing
- Valid safe/explicit/suggestive follow correct path.
- validateFreshResult and rememberedVerdict applied.

## H. Unknown result
- Insufficient evidence -> UNKNOWN, never SAFE.

## I. Error result
- Provider failure -> ERROR, never SAFE.

## J. Timeout
- Timeout -> error, not safe.

## K. Queue saturation
- 9th request returns busy.

## L. Cancellation
- Cancelled request does not overwrite newer state.

## M. Stale async protection
- Older result cannot overwrite newer protection state (generation guard).

## N. Disposal
- dispose() releases resources; repeated dispose safe.

## O. Reinitialization
- After dispose/error, load succeeds.

## P. Memory stability
- 100+ repeated calls without leak; report process-tree memory.

## Q. Model-free behaviour
- Model-free build returns unavailable before any fetch; no offscreen AI page.

## R. Browser runtime compatibility
- Edge WASM, 1 thread, no WebGPU; standard ONNX ops.

A provider passing load alone is NOT sufficient. All items above must pass, plus legal clearance.
