# Browser AI Integration Design V2

Date: 20 December 2026

Status: DESIGN ONLY. No production change.

## 1. Multiple image providers

- Provider selection is static and allowlisted. No page or message can choose a provider.
- A model-neutral evidence schema lets multiple providers coexist.
- Each provider declares capabilities (input, output, regions, wholeImage).

## 2. Video frame sampling

- Sample frames at a bounded rate.
- Pause stops work; resume continues.
- Removal stops work.
- Cross-origin unavailable capture is counted and never safe.

## 3. Queue fairness

- Bounded queue (MAX_QUEUE = 8). No increase.
- Busy responses on saturation; no unbounded retries.

## 4. Deduplication

- Duplicate image URLs deduplicated; unique fetches counted once.

## 5. Retry and timeout

- Bounded retries. Timeout treated as error, never safe.

## 6. Whole-image vs region-based

- Whole-image classification (Owen) vs region-based detection (NudeNet).
- Dashboard shows model-specific limitations.

## 7. Model readiness and unavailable status

- Model-unavailable is explicit. Never treated as safe.

## 8. User-controlled protection preferences

- Sensitivity levels (low/medium/high) applied by policy, not by model.

## 9. Dashboard visibility

- Show provider, model, version, queue state, failures, memory (JS heap only).