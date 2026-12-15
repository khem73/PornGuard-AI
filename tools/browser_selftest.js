// Self test page for the browser smoke test (tools/browser_smoke.py).
//
// This file is NOT part of the release package. The smoke test copies it into
// a throw-away copy of the extension, opens it in a tab, and reads
// window.__RESULT. It uses synthetic pictures only: gradients and shapes that
// this file draws with a canvas. No picture from the internet, and no file
// with adult content, is read here.

import { classifyImage } from "./offscreen.js";

const RESULT = { steps: [], ok: false };
window.__RESULT = RESULT;

function record(name, ok, extra = {}) {
  RESULT.steps.push({ name, ok, ...extra });
  return ok;
}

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

async function run() {
  // 1. Model load plus the first classification. This is the cold number.
  const bytes = await jpeg(640, 480, 1);
  const cold = await classifyImage(bytes, "medium");
  record("cold run returns a verdict", ["explicit", "suggestive", "safe"].includes(cold.verdict), {
    verdict: cold.verdict,
    ms: cold.ms,
    labels: cold.labels.length,
  });

  // 2. Warm runs, same bytes.
  const warm = [];
  for (let i = 0; i < 10; i += 1) {
    const one = await classifyImage(bytes, "medium");
    warm.push(one.ms);
  }
  record("ten warm runs", warm.length === 10, {
    first: warm[0],
    median: median(warm),
    max: Math.max(...warm),
    min: Math.min(...warm),
  });

  // 3. A picture that is not square and not small. Pad maths get exercised.
  const big = await jpeg(1280, 720, 2);
  const wide = await classifyImage(big, "high");
  record("wide picture returns a verdict", Boolean(wide.verdict), { verdict: wide.verdict, ms: wide.ms });

  // 4. A 4:3 picture must not crash the box maths.
  const tall = await classifyImage(await jpeg(300, 500, 3), "low");
  record("tall picture returns a verdict", Boolean(tall.verdict), { verdict: tall.verdict, ms: tall.ms });

  // 5. Junk bytes must fail loudly. A failure must never look like "safe".
  let junk = null;
  try {
    const answer = await classifyImage(new Uint8Array([1, 2, 3, 4, 5, 6]), "medium", "image/jpeg");
    junk = { threw: false, answer: answer.verdict };
  } catch (err) {
    junk = { threw: true, message: String((err && err.message) || err).slice(0, 120) };
  }
  record("junk bytes do not give a safe answer", junk.threw === true || junk.answer === undefined, junk);

  // 6. The real message path: page -> worker -> offscreen -> verdict. This is
  //    the path a content script uses, and it carries bytes over a JSON
  //    message, so it is the one that broke before base64.
  const dataUrl = await new Promise((resolve) => {
    const canvas = document.createElement("canvas");
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#445566";
    ctx.fillRect(0, 0, 320, 240);
    ctx.fillStyle = "#d8c0a0";
    ctx.fillRect(80, 60, 80, 120);
    resolve(canvas.toDataURL("image/jpeg", 0.85));
  });
  const viaMessage = await chrome.runtime.sendMessage({ type: "classifyData", dataUrl });
  record("the message path gives a verdict", Boolean(viaMessage && viaMessage.verdict), {
    answer: viaMessage,
  });

  // 7. The engine reports what it is.
  const status = await chrome.runtime.sendMessage({ target: "offscreen", type: "status" });
  record("engine status says ready", Boolean(status && status.ready), {
    ready: status && status.ready,
    labels: status && status.labels,
    threads: status && status.threads,
    queue: status && status.queue,
  });

  RESULT.timings = {
    cold_ms: cold.ms,
    warm_median_ms: median(warm),
    warm_max_ms: Math.max(...warm),
    wide_ms: wide.ms,
    model_and_inference: "cold_ms is model load + decode + resize + inference",
  };
  RESULT.ok = RESULT.steps.every((step) => step.ok);
  RESULT.done = true;
  document.title = RESULT.ok ? "SELFTEST OK" : "SELFTEST FAIL";
}

run().catch((err) => {
  RESULT.ok = false;
  RESULT.error = String((err && err.stack) || err);
  RESULT.done = true;
  document.title = "SELFTEST ERROR";
});
