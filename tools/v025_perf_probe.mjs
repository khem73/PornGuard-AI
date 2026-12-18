// V025 provider lifecycle and queue performance probe (synthetic mock only).
// Measures JavaScript-side timings and heap, not Edge process memory.
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { createConformingMockProvider, MAX_QUEUE } from "./v025_provider_conformance.mjs";
import { createQueue } from "../extension/queue.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const expected = { providerId: "mock-conformance", model: "mock-model", modelVersion: "v1.0" };
const now = () => performance.now();
const heapMb = () => process.memoryUsage().heapUsed / (1024 * 1024);

const report = {
  date: new Date().toISOString(),
  environment: { bun: Bun.version, platform: process.platform, note: "synthetic mock provider, JavaScript heap only" },
  initialization_ms: [],
  reinitialization_ms: [],
  disposal_ms: [],
  queue_wait_ms: [],
  processing_ms: [],
  completion_ms: [],
  workload: {},
};

// Initialization and disposal.
for (let i = 0; i < 5; i += 1) {
  const p = createConformingMockProvider("safe", { ...expected, initDelay: 0 });
  const t0 = now();
  await p.load();
  report.initialization_ms.push(now() - t0);
  const t1 = now();
  await p.dispose();
  report.disposal_ms.push(now() - t1);
  const t2 = now();
  await p.load();
  report.reinitialization_ms.push(now() - t2);
  await p.dispose();
}

// 200-request queue workload with short synthetic inference time.
const provider = createConformingMockProvider("delayed", { ...expected, delay: 1 });
await provider.load();
const queue = createQueue(MAX_QUEUE);
const heapBefore = heapMb();
const started = now();
let completed = 0;
let rejected = 0;
const waits = [];
const procs = [];
const totalTimes = [];

for (let round = 0; round < 25; round += 1) {
  const batch = [];
  for (let i = 0; i < MAX_QUEUE; i += 1) {
    const enqueuedAt = now();
    batch.push(
      queue.enqueue(async () => {
        const taskStart = now();
        waits.push(taskStart - enqueuedAt);
        const r = await provider.classify({ sensitivity: "medium" });
        const taskEnd = now();
        procs.push(taskEnd - taskStart);
        totalTimes.push(taskEnd - enqueuedAt);
        return r;
      })
    );
  }
  const results = await Promise.all(batch);
  completed += results.length;
}
const elapsed = now() - started;
const heapAfter = heapMb();
await provider.dispose();
const disposalAfterWorkload = now();

const avg = (arr) => (arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0);
const p95 = (arr) => {
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(s.length * 0.95))];
};

report.workload = {
  requests: completed,
  rejected,
  elapsed_ms: Math.round(elapsed * 100) / 100,
  queue_wait_avg_ms: Math.round(avg(waits) * 100) / 100,
  queue_wait_p95_ms: Math.round(p95(waits) * 100) / 100,
  processing_avg_ms: Math.round(avg(procs) * 100) / 100,
  processing_p95_ms: Math.round(p95(procs) * 100) / 100,
  completion_avg_ms: Math.round(avg(totalTimes) * 100) / 100,
  completion_p95_ms: Math.round(p95(totalTimes) * 100) / 100,
  queue_length_after: queue.getLength(),
  heap_before_mb: Math.round(heapBefore * 100) / 100,
  heap_after_mb: Math.round(heapAfter * 100) / 100,
  heap_delta_mb: Math.round((heapAfter - heapBefore) * 100) / 100,
  provider_calls: provider.getStats().classifyCount,
};

// Queue cleanup after saturation.
{
  const q = createQueue(2);
  const slowP = createConformingMockProvider("delayed", { ...expected, delay: 5 });
  const tasks = [q.enqueue(() => slowP.classify({})), q.enqueue(() => slowP.classify({}))];
  const busy = await q.enqueue(() => slowP.classify({}));
  await Promise.all(tasks);
  report.queue_saturation = {
    busy_returned: Boolean(busy && busy.error === "busy"),
    length_after_drain: q.getLength(),
  };
}

const avgMs = (arr) => Math.round(avg(arr) * 1000) / 1000;
report.initialization_avg_ms = avgMs(report.initialization_ms);
report.reinitialization_avg_ms = avgMs(report.reinitialization_ms);
report.disposal_avg_ms = avgMs(report.disposal_ms);

const out = join(HERE, "v025_perf_report.json");
writeFileSync(out, JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report, null, 2));
process.exit(0);
