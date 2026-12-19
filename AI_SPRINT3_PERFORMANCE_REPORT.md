# Sprint 3 Performance Report

## Measured values

- Warm inference (Sprint 1 baseline): median 129.1 ms, p95 146.4 ms, max 156.9 ms.
- Sprint 3 image stress (100 images, Edge): avg 724 ms, max 1450 ms, 25 scanned in 240 s, 25 queue failures.
- Sprint 3 image stress (100 images, Chrome): avg 716 ms, max 1512 ms, 25 scanned, 25 queue failures.
- Video stress (3 videos): 11 frames scanned, avg ~1s per frame, no timeouts.

## Memory

- Process-tree RSS is whole-browser (Edge ~989-998 MB observed in Sprint 1). Not extension-specific.
- Offscreen `performance.memory` is null in service worker context; not measured.
- No per-extension RSS available without psutil (not installed). Reported as not measured.

## Findings

1. Queue saturation on 100-image pages: MAX_QUEUE=8, inference ~0.7s. Backpressure handling added (busy retries without consuming retry token or counting as permanent failure).
2. Page responsiveness: 100 images cause many concurrent classify messages; queue becomes saturated. No long-task measurement captured.
3. Canvas/toDataURL strings scoped to captureFrame; eligible for GC.

## Before/after

- Before fix: 14/100 scanned, 44 queue failures (permanent), retries capped.
- After fix: 25/100 scanned, 25 queue failures (retried), no permanent failures.

## Recommendations

- Consider increasing MAX_QUEUE or batching; measure with profiling before changing.
- Add long-task observer for responsiveness. Not implemented this sprint.