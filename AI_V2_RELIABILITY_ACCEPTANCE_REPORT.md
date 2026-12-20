# AI V2 Reliability Acceptance Report

Date: 20 December 2026
Source: `guardian/SPRINT6_FINAL_REPORT.md` (exact ZIP, private owner preview)
Status: **TECHNICAL MATRIX PASS on exact ZIP; production readiness NOT APPROVED**

## Baseline

- Branch: `feature/ai-production-readiness-sprint6`
- Source commit: `ad0b99b4a91b0acafce8f1ff914dbe3e27004fb1`
- ZIP: `dist/pornguard-ai-sprint6-private-owner-preview.zip`
- ZIP SHA-256: `60e2f34ca31fe039462ffed8482089555aa20537bcc324ffaf061991c5aace3a`
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Browsers: Edge `Edg/159.0.4402.55`, Chrome `Chrome/159.0.8154.113`, Windows 11 10.0.26300 AMD64

## Acceptance criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Branch and working tree preserved | PASS | commit above |
| 2 | Previous V040.3 ZIP preserved | PASS | SHA `0bf40c6a...` |
| 3 | Private owner-preview label and inventory | PASS | dashboard 21/21 both browsers |
| 4 | P0 harness loads real background.js + signed_update.js | PASS | v025 pipeline 29/29 |
| 5 | Bounded image scheduler, dedupe, bounded busy retries | PASS | image matrices 19/19 |
| 6 | Edge 100-image workload, 3 runs | PASS | 19/19 each |
| 7 | Chrome 100-image workload, 3 runs | PASS | 19/19 each |
| 8 | Chrome multi-video fairness + lifecycle | PASS | 15/15 |
| 9 | Edge multi-video fairness + lifecycle | PASS | 15/15 |
| 10 | Edge mixed-media workload | PASS | 13/13 |
| 11 | Chrome mixed-media workload | PASS | 13/13 |
| 12 | Performance and memory measurement | PASS (limited) | JS heap only |
| 13 | Safe-failure and privacy preservation | PASS | corrupt input checks; numeric-only telemetry |
| 14 | Exact-ZIP dashboard Edge | PASS | 21/21 |
| 15 | Exact-ZIP dashboard Chrome | PASS | 21/21 |
| 16 | Critical unit regression suites | PASS | 481/481 |
| 17 | Pipeline regression | PASS | 29/29 |
| 18 | Browser timeout-recovery regression | PASS | 14/14 both |
| 19 | No queue-limit increase or model replacement | PASS | static inspection |
| 20 | No public release / store upload / redistribution | PASS | no such action |
| 21 | 100-image phase under 5 min per run | PASS | 12.84–43.87 s |
| 22 | Full 3-run set under 5 min end-to-end | FAIL (Edge) / PASS (Chrome) | Edge harness restart retries |
| 23 | Real-world page accuracy / production performance | NOT RUN | synthetic fixtures only |
| 24 | Licensing clearance | NOT RUN / BLOCKED | see licensing gate |

## Key metrics

Edge 100-image (3 runs): completion 43.87 s, 41.05 s, 12.84 s; p50 295.5/303.0/102.0 ms; p95 435.6/473.8/123.5 ms; init 2086/1674/400 ms; 110 unique URLs fetched once; 15 deduped; saturation 24 requests → 15 busy + 9 safe; heap growth +1.23M/+0.82M/+1.13M B.

Chrome 100-image (3 runs): completion 13.38/14.03/13.79 s; p50 107.5/115.0/111.0 ms; p95 135.6/143.0/146.5 ms.

Video (both): 3 videos, 4/4/4 frames, fairness ratio 1.0, spread 0.

Mixed media (both): 125 images, 15 deduped, 110 unique URLs, 0 failed; video frames 5/3/4; completion 15.33 s Edge / 15.14 s Chrome.

## Limitations

- Memory: extension JS heap only (not WASM/native/whole-browser).
- Synthetic fixtures only; no real-world accuracy.
- Edge restart harness needed 2–3 attempts per image run (infrastructure, not extension).
- Licensing blocked. No public AI release allowed.