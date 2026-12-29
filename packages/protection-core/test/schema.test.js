import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const schema = JSON.parse(await readFile(new URL("../scan-result.schema.json", import.meta.url), "utf8"));

test("JSON Schema publishes the same five states as the runtime contract", () => {
  assert.deepEqual(schema.properties.status.enum, ["safe", "flagged", "uncertain", "unavailable", "error"]);
});

test("JSON Schema requires explicit request, source and local-only privacy metadata", () => {
  assert.deepEqual(schema.required, ["requestId", "source", "status", "localOnly", "imageUploaded"]);
  assert.deepEqual(schema.properties.localOnly, { const: true });
  assert.deepEqual(schema.properties.imageUploaded, { const: false });
  assert.deepEqual(schema.not.required, ["verdict"]);
});

test("completed outcomes require model identity; non-verdict outcomes require a reason", () => {
  const condition = schema.allOf[0];
  assert.deepEqual(condition.if.properties.status.enum, ["safe", "flagged", "uncertain"]);
  assert.deepEqual(condition.then.required, ["providerId", "modelVersion"]);
  assert.deepEqual(condition.else.required, ["reasonCode"]);
});
