# PornGuard AI V036.1 — CI Hotfix Report

Branch: release/v0361-ci-hotfix
Base: release/v036-beta-reliability-gate (24aef3650817d128a2627875580fb0487f3700b6)

## CI failure root cause

Previous push run (https://github.com/khem73/PornGuard-AI/actions/runs/50492335492) and
PR run (https://github.com/khem73/PornGuard-AI/actions/runs/50492347777) failed in
tools/signed_update_test.mjs with:

  TypeError [ERR_INVALID_ARG_TYPE]: The "path" argument must be of type string. Received undefined

Root cause: `import.meta.dir` is a Bun-specific API. The workflow runs Node.js 20,
where `import.meta.dir` is undefined. No artifact was uploaded by those failed runs.

## Correction

Replaced `join(import.meta.dir, "..")` with the portable Node ESM form:

  const BASE = join(dirname(fileURLToPath(import.meta.url)), "..");

in tools/signed_update_test.mjs (and tools/v027_privacy_test.mjs). Also removed Bun-only
`Bun.file()` calls in tools/content_test.mjs and tools/rules_test.mjs, replacing them
with `readFileSync` from node:fs. The same changes keep the tests runnable under Bun.

## Workflow changes

- Triggers now include release/v0361-ci-hotfix (push) and release/v036-beta-reliability-gate (PR).
- Removed the optional `if [ -f ... ]` guard around model_free_bg_test.mjs; a missing
  required script now fails the job.
- Added an artifact-validator negative-cases step.
- Least-privilege permissions and 30-day artifact retention preserved.

## Local verification

- signed_update_test.mjs: 24/24 PASS (Node-compatible APIs).
- model_free_bg_test.mjs: 33/33 PASS.
- content_test.mjs: 136/136 PASS.
- rules_test.mjs: 83/83 PASS.
