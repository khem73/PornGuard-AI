// Run the browser engine maths on a model output saved by parity_test.py.
// This tests the real code in extension/engine.js, not a copy.
//
//   bun tools/parity_run.mjs out.bin <channels> <rows> <width> <height> <input>
//
// Prints JSON: labels for each sensitivity level and the time it took.

import { readFileSync } from "node:fs";
import { classifyTensor } from "../extension/engine.js";

const [, , file, channels, rows, width, height, input] = process.argv;
if (!file) {
  console.error("usage: bun tools/parity_run.mjs out.bin <channels> <rows> <w> <h> <input>");
  process.exit(2);
}

const buf = readFileSync(file);
const bytes = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
const data = new Float32Array(bytes);

const meta = {
  width: Number(width),
  height: Number(height),
  input: Number(input || 320),
};
const dims = [1, Number(channels), Number(rows)];

if (data.length !== Number(channels) * Number(rows)) {
  console.error(`size mismatch: ${data.length} floats, expected ${channels} x ${rows}`);
  process.exit(2);
}

const started = performance.now();
const out = {};
for (const sensitivity of ["low", "medium", "high"]) {
  out[sensitivity] = classifyTensor(data, dims, meta, sensitivity);
}
const ms = performance.now() - started;

process.stdout.write(JSON.stringify({ ...out.medium, all: out, math_ms: Math.round(ms * 100) / 100 }));
