# PornGuard AI V025 — Cache Compatibility Report

Date: 18 December 2026
Status: IMPLEMENTED AND TESTED. Old records are rejected and rescanned.

## 1. Record schema (now written by background.js)

```
{
  schemaVersion: 1,              // EVIDENCE_SCHEMA_VERSION
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  explicit_score: number 0..1,
  suggestive_score: number 0..1,
  verdict: "explicit" | "suggestive",
  ts: epoch milliseconds
}
```

Rules in `policy.js rememberedVerdict(entry, sensitivity, expected)`:

- Before V025 the third argument was not needed; existing callers and tests
  keep the same behaviour.
- Background passes `memoryExpectation()` = `{schemaVersion, provider,
  model, maxAgeMs: 30 days}`.
- `schemaVersion`, `provider`, `model` must match. Unknown or old records
  are rejected (`invalid-record`), deleted, and rescanned.
- `ts` must be a finite positive number, not older than 30 days, and not
  more than 60 seconds in the future.
- Scores must be valid 0..1 numbers, verdict must be explicit/suggestive
  and agree with `verdictFromScores`. Stored `safe` verdicts are rejected.
- `remember()` now requires valid normalized evidence from the configured
  provider with `status:"ok"` and `evidence.category === result.verdict`.
  A flat legacy result or malformed result is not stored.

No migration is performed. No cross-model reinterpretation exists: a NudeNet
record with a missing or different provider/model is simply dropped.

## 2. Tests

`tools/v025_cache_test.mjs` through the real background worker:
**9 passed, 0 failed**, exit 0.

| Case | Result |
|---|---|
| Current valid record | served from cache, no provider call |
| Legacy record (no schema/provider/model) | rejected, fresh scan, new current record stored |
| Unknown provider (`owen-xs`) | rejected, not served |
| Unknown model (`notsosafety-vision-nano`) | rejected |
| Unsupported schema version 999 | rejected |
| Corrupt record (`"corrupt"`) | rejected |
| Expired record (31 days) | rejected and rescanned |
| Missing model identity | rejected |
| Mismatched provider/model pair | rejected |
| Stored `safe` verdict | rejected and never becomes safe |
| Bad timestamp (`"yesterday"`) | rejected |
| Safe fresh verdict | not remembered (unchanged behaviour) |
| Corrupt stored map | does not crash, returns object |

`tools/memory_test.mjs` (existing worker tests, updated seeds to the new
record format) still passes: phases 1, 2, 3, 4, 5 all exit 0.
Phase 4 now also seeds legacy, wrong-provider, wrong-model, wrong-schema
and expired records; all are dropped and only the current valid record and
the freshly rescanned record remain.
