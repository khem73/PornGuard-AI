// V027 inference timeout and recovery tests.
//
// Uses the real extension background.js and offscreen.js through the V025
// pipeline harness with a test provider injected into a temporary build. The
// temporary offscreen.js copy uses a shorter INFERENCE_TIMEOUT_MS (250 ms) so
// timeout cases run quickly; the production constant is 10000 ms and is
// exercised by tools/browser_timeout_recovery_test.py in real Edge.
//
// Covered: fast/normal/delayed inference, before/after boundary, never-
// resolving inference, late result after timeout, stalled-provider refusal,
// disposal during inference, reinitialization, queue saturation, repeated
// timeouts, recovery after failure, no stale cache writes, never SAFE.

import { createPipelineHarness } from "./v025_pipeline_harness.mjs";

const TIMEOUT_MS = 250;

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log("  ok   " + name);
  } else {
    fail += 1;
    console.log("  FAIL " + name + (extra ? " -> " + extra : ""));
  }
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const isError = (r) => Boolean(r) && r.verdict === undefined && Boolean(r.error);
const isSafe = (r) => Boolean(r) && r.verdict === "safe";
const loads = (h) => h.pipeline.log.filter((e) => e.event === "load").length;
const disposes = (h) => h.pipeline.log.filter((e) => e.event === "dispose").length;

const h = await createPipelineHarness({ timeoutMs: TIMEOUT_MS });
try {
  console.log("v027 timeout: fast and normal inference");
  {
    const first = await h.classifyUrl("https://example.test/first.jpg");
    check("fast request returns safe", isSafe(first), JSON.stringify(first));
    h.pipeline.delayMs = 40;
    const normal = await h.classifyUrl("https://example.test/delayed-normal.jpg");
    check("normal delayed request returns safe", isSafe(normal), JSON.stringify(normal));
    h.pipeline.delayMs = 170;
    const slow = await h.classifyUrl("https://example.test/delayed-slow.jpg");
    check("delayed request under deadline returns safe", isSafe(slow), JSON.stringify(slow));
  }

  console.log("v027 timeout: deadline boundary (with timer jitter margin)");
  {
    h.pipeline.delayMs = TIMEOUT_MS - 50;
    const before = await h.classifyUrl("https://example.test/delayed-before.jpg");
    check("result before the deadline is accepted", isSafe(before), JSON.stringify(before));

    h.pipeline.delayMs = TIMEOUT_MS + 100;
    const started = performance.now();
    const after = await h.classifyUrl("https://example.test/delayed-after.jpg");
    const elapsed = performance.now() - started;
    check("result after the deadline is rejected", isError(after) && after.error === "inference-timeout", JSON.stringify(after));
    check("deadline rejects near the configured timeout", elapsed >= TIMEOUT_MS - 40 && elapsed < TIMEOUT_MS + 160, `elapsed=${elapsed.toFixed(1)}`);
    check("timed-out response has no verdict", after && after.verdict === undefined, JSON.stringify(after));
    await sleep(TIMEOUT_MS + 50);
    h.pipeline.delayMs = 20;
    const recovered = await h.classifyUrl("https://example.test/after-boundary.jpg");
    check("provider works after boundary timeout settles", isSafe(recovered), JSON.stringify(recovered));
  }

  console.log("v027 timeout: late result after timeout is ignored and not cached");
  {
    const loadsBefore = loads(h);
    h.pipeline.lateMs = TIMEOUT_MS + 300;
    const callsBefore = h.pipeline.calls;
    const started = performance.now();
    const timedOut = await h.classifyUrl("https://example.test/late-cache.jpg");
    const elapsed = performance.now() - started;
    check("late request returns timeout error", isError(timedOut) && timedOut.error === "inference-timeout", JSON.stringify(timedOut));
    check("timeout returns at the deadline, not when the late result arrives", elapsed < TIMEOUT_MS + 120, `elapsed=${elapsed.toFixed(1)}`);
    check("timed-out request never returns safe", timedOut.verdict === undefined, JSON.stringify(timedOut));

    const callsDuringStall = h.pipeline.calls;
    const second = await h.classifyUrl("https://example.test/during-stall.jpg");
    check("request during stalled inference is refused", isError(second) && second.error === "inference-timeout" && second.reason === "provider-stalled", JSON.stringify(second));
    check("stalled refusal does not start another inference", h.pipeline.calls === callsDuringStall, `${callsDuringStall} -> ${h.pipeline.calls}`);
    check("no concurrent provider inference", h.pipeline.maxActive <= 1, String(h.pipeline.maxActive));
    check("requests still reached the provider once", h.pipeline.calls === callsBefore + 1, `${callsBefore} -> ${h.pipeline.calls}`);

    await sleep(400); // late result settles, provider retires
    const cached = await h.send({
      type: "cachedVerdicts",
      urls: ["https://example.test/late-cache.jpg", "https://example.test/during-stall.jpg"],
      sensitivity: "medium",
    });
    check("late result wrote no cache entry", cached && typeof cached.verdicts === "object" && Object.keys(cached.verdicts).length === 0, JSON.stringify(cached));

    h.pipeline.lateMs = 20;
    const afterLate = await h.classifyUrl("https://example.test/after-late.jpg");
    check("recovery after late result returns safe", isSafe(afterLate), JSON.stringify(afterLate));
    check("late result retired the old provider and reloaded", loads(h) === loadsBefore + 1, `${loadsBefore} -> ${loads(h)}`);
  }

  console.log("v027 timeout: never-resolving inference is bounded");
  {
    const callsBefore = h.pipeline.calls;
    const started = performance.now();
    const hung = await h.classifyUrl("https://example.test/hang.jpg");
    const elapsed = performance.now() - started;
    check("never-resolving request returns timeout error", isError(hung) && hung.error === "inference-timeout", JSON.stringify(hung));
    check("never-resolving request is bounded by deadline", elapsed >= TIMEOUT_MS - 40 && elapsed < TIMEOUT_MS + 200, `elapsed=${elapsed.toFixed(1)}`);
    check("never-resolving request never safe", hung.verdict === undefined, JSON.stringify(hung));
    const callsAfterHang = h.pipeline.calls;
    const start2 = performance.now();
    const refused = await h.classifyUrl("https://example.test/hang-second.jpg");
    const elapsed2 = performance.now() - start2;
    check("further work is refused while hung call is pending", isError(refused) && refused.error === "inference-timeout" && refused.reason === "provider-stalled", JSON.stringify(refused));
    check("refusal is immediate", elapsed2 < 150, `elapsed=${elapsed2.toFixed(1)}`);
    check("hung call did not start extra inference", h.pipeline.calls === callsAfterHang && h.pipeline.calls === callsBefore + 1, `${callsBefore} -> ${h.pipeline.calls}`);
    const status = await h.send({ target: "offscreen", type: "status" });
    check("queue drains after refused work", status && status.queue === 0, JSON.stringify(status));

    await h.closeOffscreen();
    const restart = await h.classifyUrl("https://example.test/after-hang-restart.jpg");
    check("offscreen restart recovers from hung inference", isSafe(restart), JSON.stringify(restart));
  }

  console.log("v027 timeout: disposal during inference");
  {
    const disposesBefore = disposes(h);
    h.pipeline.lateMs = 600;
    const pending = h.classifyUrl("https://example.test/late-dispose.jpg");
    await sleep(30);
    await h.closeOffscreen();
    const answer = await pending.catch((e) => ({ error: String(e) }));
    check("pending request after disposal is an error", isError(answer), JSON.stringify(answer));
    check("pending disposal error is stale-provider or inference-timeout", answer && (answer.error === "stale-provider" || answer.error === "inference-timeout"), JSON.stringify(answer));
    check("pending disposal never returns a verdict", answer && answer.verdict === undefined, JSON.stringify(answer));
    check("provider disposed once on close", disposes(h) === disposesBefore + 1, `${disposesBefore} -> ${disposes(h)}`);
    const reopened = await h.classifyUrl("https://example.test/after-dispose-timeout.jpg");
    check("reinitialization after disposal returns safe", isSafe(reopened), JSON.stringify(reopened));
    await sleep(700);
  }

  console.log("v027 timeout: queue saturation preserves limits");
  {
    h.pipeline.delayMs = 60;
    const urls = Array.from({ length: 10 }, (_, i) => `https://example.test/q-${i}.jpg`);
    const answers = await Promise.all(urls.map((u) => h.classifyUrl(u)));
    check("saturation returns busy", answers.some((r) => r && r.error === "busy"));
    check("all saturated requests answered", answers.every((r) => r && (r.verdict === "safe" || r.error === "busy")), JSON.stringify(answers));
    check("busy is never a verdict", answers.every((r) => !r || r.verdict !== "busy"));
    const status = await h.send({ target: "offscreen", type: "status" });
    check("queue empty after saturation", status && status.queue === 0, JSON.stringify(status));
  }

  console.log("v027 timeout: repeated timeouts and recovery");
  {
    h.pipeline.lateMs = TIMEOUT_MS + 120;
    for (let i = 0; i < 2; i += 1) {
      const r = await h.classifyUrl(`https://example.test/late-repeat-${i}.jpg`);
      check(`repeated timeout ${i + 1} returns inference-timeout`, isError(r) && r.error === "inference-timeout", JSON.stringify(r));
      await sleep(TIMEOUT_MS + 100);
      const ok = await h.classifyUrl(`https://example.test/repeat-recovery-${i}.jpg`);
      check(`recovery after repeated timeout ${i + 1} returns safe`, isSafe(ok), JSON.stringify(ok));
    }
  }

  console.log("v027 timeout: error recovery and no stale cache");
  {
    const thrown = await h.classifyUrl("https://example.test/throw.jpg");
    check("provider error is ai-failed, not safe", isError(thrown) && thrown.error === "ai-failed", JSON.stringify(thrown));
    const recovered = await h.classifyUrl("https://example.test/after-throw.jpg");
    check("recovery after provider error returns safe", isSafe(recovered), JSON.stringify(recovered));
    const cached = await h.send({
      type: "cachedVerdicts",
      urls: ["https://example.test/late-cache.jpg", "https://example.test/after-late.jpg", "https://example.test/late-repeat-0.jpg"],
      sensitivity: "medium",
    });
    check("safe results may be cached but timed-out URLs are absent", cached && !(cached.verdicts || {})["https://example.test/late-cache.jpg"] && !(cached.verdicts || {})["https://example.test/late-repeat-0.jpg"], JSON.stringify(cached));
  }
} finally {
  h.cleanup();
}

console.log(`\nV027 timeout/recovery: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
