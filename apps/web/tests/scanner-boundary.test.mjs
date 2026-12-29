import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { scanImageInLocalWorker } from "../src/lib/scanner-client.ts";

test("worker-unavailable environments fail closed without a verdict", async () => {
  const result = await scanImageInLocalWorker({ type: "image/png", size: 128 });
  assert.deepEqual(result, { status: "unavailable", reasonCode: "WORKER_UNSUPPORTED" });
  assert.equal("verdict" in result, false);
});

test("placeholder worker has no remote or model-loading path", async () => {
  const source = await readFile(new URL("../src/lib/scanner.worker.ts", import.meta.url), "utf8");
  assert.match(source, /MODEL_NOT_CONFIGURED/);
  for (const forbidden of ["fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "onnxruntime", "WebAssembly", "createImageBitmap"]) {
    assert.equal(source.includes(forbidden), false, `unexpected capability in placeholder worker: ${forbidden}`);
  }
});
