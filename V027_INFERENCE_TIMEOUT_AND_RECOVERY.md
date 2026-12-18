# V027 Inference Timeout and Recovery

## 1. Inspection of the V026 runtime

Files inspected: `extension/offscreen.js`, `extension/queue.js`,
`extension/provider_factory.js`, `extension/background.js`,
`extension/model_nudenet.js`, and the provider lifecycle.

V026 behaviour:

- `queue.js` is a serial queue with `MAX_QUEUE = 8`; it protects the offscreen
  runtime from unbounded concurrent work, but a task whose promise never
  settles would block the queue chain forever.
- `offscreen.js` had no independent inference timer. `classify()` could run
  without an internal deadline.
- `providerGeneration` already invalidated in-flight answers after disposal or
  provider change (`stale-provider`), but a hanging classify call had no way
  to free the queue slot.
- Background `askOffscreen()` awaits a response; `validateProviderResult()`
  rejects errors and never turns them into SAFE. Timed-out results are not
  written to memory because `remember()` rejects error results.

## 2. Timeout contract (implemented)

A timeout in `extension/offscreen.js`:

1. returns an explicit error state: `{ error: "inference-timeout" }`;
2. never returns SAFE, explicit or suggestive;
3. invalidates the timed-out request (`requestSerial` changes, so a late
   answer cannot pass the request/generation check);
4. prevents late results from changing page state: the late result is dropped
   without validation, response, memory write or cache write;
5. preserves request correlation: the already-sent response belongs only to
   the original request;
6. prevents duplicate execution: while a timed-out call is pending, new
   inference is refused with `{ error: "inference-timeout", reason:
   "provider-stalled" }` and no second provider call starts;
7. avoids unbounded pending work: the queue task resolves at the deadline, so
   queue slots drain; at most one stalled operation is tracked;
8. preserves queue limits (`MAX_QUEUE = 8`, `busy` response unchanged);
9. an expired request is never reused as a valid cache result (no
   `remember()`/media-memory entry; `cachedVerdicts` stays empty).

The deadline is a fixed internal constant, not a user setting:
`INFERENCE_TIMEOUT_MS = 10000`. See the benchmark report for the margin.

## 3. Implementation summary

In `extension/offscreen.js`:

- `classifyWithDeadline(active, payload, startedGeneration)` races
  `active.classify(payload)` with a `setTimeout` deadline.
- On deadline: it marks `stalledProvider = active`, increments
  `requestSerial`, and resolves `{ error: "inference-timeout" }`.
- While `stalledProvider` is set, new classify tasks return
  `{ error: "inference-timeout", reason: "provider-stalled" }` immediately.
- When the timed-out promise finally settles (resolve or reject), the late
  result is ignored and `retireProvider(active)` disposes that provider once
  and clears the provider slot, so the next request creates a fresh model
  instance. No new instance is created while the timed-out call is still
  pending.
- `disposeProvider()` (close, idle close, pagehide) increments generation and
  request serial, clears `stalledProvider`, and releases the active provider
  once. Offscreen close/reopen recovers from a hung call.
- `classifyImage()` (direct helper used by selftest) uses the same deadline
  and throws the timeout error instead of returning a result.

## 4. Behaviour cases

| Case | Behaviour |
| --- | --- |
| 1. Takes longer than expected | Returns `inference-timeout` at the deadline; never SAFE. |
| 2. Returns an error | Existing error path: `ai-failed` with reason; never SAFE; next request recovers normally. |
| 3. Never settles | Deadline still resolves the queue task; provider is marked stalled; further inference refused; queue drains; offscreen close/reopen recovers. |
| 4. Returns after caller timed out | Late result is dropped; provider retired once; no response, cache or memory write from the late result. |
| 5. Disposed while pending | Generation/request invalidation returns `stale-provider` (or timeout if deadline expires first); never a verdict; provider disposed once; reinit works. |
| 6. Replaced/reinitialized while pending | Old generation results are rejected as stale; new provider starts after close/reopen. |

## 5. Cancellation and resource limits

JavaScript `Promise.race`-style deadline does **not** cancel the underlying
ONNX Runtime Web WASM operation. This is documented as a limitation:

- The provider interface has no cancel method and ONNX Runtime Web
  `session.run` is not cancellable here.
- If WASM inference is genuinely synchronous and blocks the page event loop,
  the `setTimeout` callback cannot fire until the event loop yields. In that
  case the timer cannot interrupt the blocking call. The browser/OS process
  limits still bound the host, and offscreen close or page navigation
  terminates the runtime. No hard cancellation of a blocking WASM call is
  claimed.
- For asynchronous hangs or slow promises, the deadline is effective (tested
  in Bun and real Edge).
- To avoid unbounded concurrent work, at most one stalled operation is
  tracked, new work is refused while it is pending, and no second model
  instance is created as a workaround for hung work.
- A healthy runtime is not terminated on a normal or slightly slow request;
  the provider is only retired after a timed-out call actually settles, or by
  normal close/reinit lifecycle.

## 6. Tests

### Bun / real production modules (`tools/v027_timeout_recovery_test.mjs`)

Command: `"${FREEBUFF_BUN:-bun}" tools/v027_timeout_recovery_test.mjs`
Result: **42 passed, 0 failed**.

Uses the real `offscreen.js`/`background.js` through the V025 pipeline harness
with an injected test provider in a temporary build. The temporary copy sets
`INFERENCE_TIMEOUT_MS = 250` so timeout cases run quickly; production keeps
10000. Covered:

- fast inference, normal inference, delayed inference under deadline;
- before-deadline acceptance and after-deadline rejection (with timer jitter
  margin, not nanosecond-exact boundary);
- late resolution after timeout is ignored and not cached;
- stalled-provider refusal, immediate refusal, no duplicate inference, no
  concurrent provider calls (`maxActive <= 1`);
- never-resolving inference bounded by deadline; queue drains; offscreen
  restart recovers;
- disposal during inference, single dispose, reinitialization;
- queue saturation (`busy`), queue empty after;
- repeated timeouts and recovery;
- provider error recovery;
- timed-out URLs absent from cached verdicts; no SAFE after timeout.

### Real Edge (`tools/browser_timeout_recovery_test.py`)

Command: `python tools/browser_timeout_recovery_test.py`
Result: **14 passed, 0 failed** (exit 0).

Temporary build omits models/vendor and injects the deterministic test provider
from `tools/browser_provider_pipeline_test.py` with hang/late paths. Production
`INFERENCE_TIMEOUT_MS = 10000` is unchanged.

- Hung request returned `{"error":"inference-timeout"}` after **10,389 ms**
  (near the 10 s deadline), never SAFE.
- Request during stalled work returned
  `{"error":"inference-timeout","reason":"provider-stalled"}` in **10.6 ms**.
- Offscreen close/reopen recovered from hung work and returned safe.
- Late URL request returned `inference-timeout` after **10,030 ms**; the late
  provider result was ignored, no cache entry was written, and the next request
  reloaded a fresh provider instance (`initCount` 1 -> 2) and returned safe.

### Privacy (`tools/v027_privacy_test.mjs`)

**27 passed, 0 failed**. See `V027_PROVIDER_TIMEOUT_PRIVACY_REVIEW.md`.

## 7. Boundary of claims

- Timeout does not prove the underlying WASM operation stopped.
- Exact timer-order boundary cannot be tested deterministically; tests use a
  margin around the deadline.
- Edge timeout test uses an injected async test provider; real NudeNet was
  validated separately in `tools/browser_real_nudenet_pipeline_test.py` and
  the benchmark, without changing the timeout constant.
