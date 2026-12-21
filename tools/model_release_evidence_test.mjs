import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const build = require("../build.py");

const record = JSON.parse(fs.readFileSync("model_approval.json", "utf8"));
assert.equal(record.model_spdx, "Apache-2.0");
assert.equal(record.model_licence_verified, true);
assert.equal(record.publisher_declared_commercial_use, true);
assert.equal(record.training_data_cleared, false);
assert.equal(record.training_data_review_status, "not_independently_audited");
assert.equal(record.public_distribution_authorized, false);

const [loaded, errors] = build.read_model_evidence();
assert.deepEqual(errors, []);
assert.equal(loaded.public_distribution_authorized, false);

assert.ok(build.required_files("model-backed").includes("MODEL_DISTRIBUTION_STATUS.json"));
assert.ok(!build.required_files("public").includes("MODEL_DISTRIBUTION_STATUS.json"));

const temp = fs.mkdtempSync(path.join(os.tmpdir(), "pg-release-status-"));
try {
  build.write_model_distribution_status(temp, loaded);
  const status = JSON.parse(fs.readFileSync(path.join(temp, "MODEL_DISTRIBUTION_STATUS.json"), "utf8"));
  assert.equal(status.status, "REVIEW_CANDIDATE_ONLY");
  assert.equal(status.public_distribution_authorized, false);
  assert.equal(status.model.spdx, "Apache-2.0");
  assert.equal(status.model.sha256, record.model_sha256);
} finally {
  fs.rmSync(temp, { recursive: true, force: true });
}

console.log("model release evidence and candidate-only build guard: PASS");
