# Sprint 4 Queue Scheduler Report

## Changes
- activity.js: busy (backpressure) no longer increments failedInference; counted only under queueFailures as transient.
- content.js: busy results retry without consuming retry token or permanent failure count.

## Metrics
- maxQueue: 8 (offscreen serial queue).
- busy is transient backpressure, not terminal inference failure.
- No duplicate inference for identical in-flight request (sharedClassify dedups by URL).

## Status
- Unit tests pass. Full 100-image stress pending.