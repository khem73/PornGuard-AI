# Sprint 3 Code Review

## Scope

Reviewed: content.js, background.js, offscreen.js, model_nudenet.js, engine.js, policy.js, evidence.js, activity.js, provider_factory.js, queue.js, dashboard.js, ai_status.js.

## Findings (prioritised)

### Fixed in this sprint

1. **Video entry leak in activeVideos (content.js)** — `watchVideo` added the element to `activeVideos` before `checkVideoMemory` resolved. When the URL was already remembered (known bad), sampling never started, but the element stayed in `activeVideos` until `clearAll`. Removed videos accumulated. Fix: call `stopVideo(video)` when known. (A)

2. **Sprint 2 evidence quality** — report SHA unresolvable, stray shell text, frames mislabelled as ms. Fixed in phase 1. (A)

### Observed, not changed (behaviour acceptable)

3. **Queue saturation returns busy** — `createQueue` returns `{error:"busy"}` when saturated; background records queueFailures. No starvation: chain.tail uses both resolve and reject handlers. (B, existing tests)

4. **Cross-origin capture never becomes safe** — `captureFrame` catches SecurityError and returns null; `captureUnavailable` event fired once; activity counter unchanged. (B)

5. **Memory persistence** — remembered verdicts expire after 30 days; invalid records rejected; `saveNow` keeps newest 5000. (B)

6. **Privacy** — fetch uses credentials "omit"; remote blocklist disabled; no analytics endpoint. (B, see privacy report)

7. **Offscreen lifecycle** — idle close after 5 min; provider disposed on pagehide. (B)

8. **Stale provider rejection** — providerGeneration bumps on dispose; late results rejected as stale. (B)

### Known limitations (not fixed, documented)

9. **Process-tree memory is whole-browser** — not extension-specific. (C not claimed)

10. **Social-platform selectors** — only simulated; real platform compatibility not validated. (C not claimed)

11. **Timer cleanup on navigation** — sweepTimer not cleared in clearAll; minor. (documented)

12. **Scan budget counts cache hits** — cached images consume MAX_SCANS. Minor; documented.

## Regression impact

All existing suites re-run in phase 12. New detector/policy tests added in phase 5.