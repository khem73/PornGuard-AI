// Performance probe page for tools/eval/perf_mem.py. Not part of the release.
// It times the real offscreen.js classifyImage() in a temporary extension copy.
// The picture is drawn with a canvas: gradient and shapes, no people.

import { classifyImage } from "./offscreen.js";

const RESULT = { done: false, timings: {}, verdicts: {} };
window.__RESULT = RESULT;

async function jpeg(width, height, seed) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  const gradient = ctx.createLinearGradient(0, 0, width, height);
  gradient.addColorStop(0, seed % 2 ? "#3355aa" : "#aa5533");
  gradient.addColorStop(1, "#f0e0d0");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, width, height);
  ctx.fillStyle = "#203040";
  ctx.fillRect(width * 0.2, height * 0.2, width * 0.25, height * 0.4);
  ctx.fillStyle = "#d0b090";
  ctx.beginPath();
  ctx.arc(width * 0.7, height * 0.45, Math.min(width, height) * 0.18, 0, Math.PI * 2);
  ctx.fill();
  const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
  return new Uint8Array(await blob.arrayBuffer());
}

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

function heapUsed() {
  return performance.memory && typeof performance.memory.usedJSHeapSize === "number"
    ? performance.memory.usedJSHeapSize
    : null;
}

async function runBase() {
  const bytes = await jpeg(640, 480, 1);
  const cold = await classifyImage(bytes, "medium");
  const warm = [];
  for (let i = 0; i < 10; i += 1) {
    const one = await classifyImage(bytes, "medium");
    warm.push(one.ms);
  }
  const wide = await classifyImage(await jpeg(1280, 720, 2), "high");
  const tall = await classifyImage(await jpeg(300, 500, 3), "low");
  RESULT.timings = {
    cold_ms: cold.ms,
    warm_median_ms: median(warm),
    warm_max_ms: Math.max(...warm),
    wide_ms: wide.ms,
    tall_ms: tall.ms,
  };
  RESULT.verdicts = { cold: cold.verdict, wide: wide.verdict, tall: tall.verdict };
  RESULT.heap_used = heapUsed();
  RESULT.done = true;
}

window.__run500 = async () => {
  const bytes = await jpeg(640, 480, 1);
  const first = await classifyImage(bytes, "medium");
  const heapBefore = heapUsed();
  let flips = 0;
  let errors = 0;
  const times = [];
  const started = performance.now();
  for (let i = 0; i < 500; i += 1) {
    try {
      const one = await classifyImage(bytes, "medium");
      if (one.verdict !== first.verdict) flips += 1;
      times.push(one.ms);
    } catch (err) {
      errors += 1;
    }
  }
  const elapsed = performance.now() - started;
  const heapAfter = heapUsed();
  const sorted = [...times].sort((a, b) => a - b);
  return {
    scans: 500,
    flips,
    errors,
    first_verdict: first.verdict,
    elapsed_ms: Math.round(elapsed),
    warm_median_ms: times.length ? Math.round(median(times) * 10) / 10 : null,
    warm_max_ms: times.length ? Math.max(...times) : null,
    heap_before: heapBefore,
    heap_after: heapAfter,
    heap_growth_mb:
      heapBefore !== null && heapAfter !== null
        ? Math.round(((heapAfter - heapBefore) / (1024 * 1024)) * 100) / 100
        : null,
  };
};

runBase().catch((err) => {
  RESULT.error = String((err && err.stack) || err);
  RESULT.done = true;
});
