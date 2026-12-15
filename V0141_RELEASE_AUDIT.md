# v0.14.1 Release Audit

Date: 15 December 2026
State: built and checked for user review. Not uploaded to a store.

---

## 1. Release identity

| Item | Value |
| --- | --- |
| Version | `0.14.1` |
| Manifest | `extension/manifest.json`, `"version": "0.14.1"` |
| Browser verified | Microsoft Edge 159.0.4402.55 on Windows 11 |
| Model | `models/nudenet-320n.onnx`, 12,150,158 bytes |
| Model SHA-256 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` |
| Model weights changed | No |
| Sensitivity thresholds changed | No |
| Permissions changed | No: `storage`, `declarativeNetRequest`, `alarms`, `offscreen` |
| Package | `dist/pornguard-ai-0.14.1.zip` |
| Package size | 17,019,002 bytes (16.23 MiB) |
| Package file count | 30 |
| ZIP integrity test | OK (`zipfile.testzip()` returned `None`) |
| ZIP SHA-256 | `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` |
| Parity investigation commit | `b2702310f6abad6fa65f49996829e01292e6f1d3` |

The release commit adds this audit, the manifest bump, the final changelog and
the 0.14.1 generated reports. Its hash is reported in the final review message.

## 2. Package verification

Commands run from `guardian`:

- `python build.py check` -> OK, version 0.14.1, 150 curated + 501,245 big-list
  domains, 502 rules, package 35.4 MB, model 11.6 MB.
- `python build.py zip` -> wrote `dist/pornguard-ai-0.14.1.zip`: 30 files,
  16.2 MB.

Checked against the ZIP:

- `manifest.json` inside the ZIP has version `0.14.1`.
- The file list has 30 names and is identical to the preserved 0.14.0 ZIP.
- The model in the ZIP is 12,150,158 bytes and matches SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- The model bytes are identical to the preserved 0.14.0 ZIP.

Package files (30):

`background.js`, `blocked.html`, `blocked.js`, `blocklist-meta.json`,
`blocklist.txt`, `categories.json`, `content.css`, `content.js`, `engine.js`,
`icons/icon128.png`, `icons/icon16.png`, `icons/icon32.png`, `icons/icon48.png`,
`manifest.json`, `models/nudenet-320n.onnx`, `offscreen.html`, `offscreen.js`,
`onboarding.html`, `onboarding.js`, `options.html`, `options.js`, `policy.js`,
`popup.html`, `popup.js`, `rules.js`, `rules/adult.json`, `settings.js`,
`vendor/ort/ort-wasm-simd-threaded.mjs`, `vendor/ort/ort-wasm-simd-threaded.wasm`,
`vendor/ort/ort.wasm.min.mjs`.

## 3. Preserved ZIPs

All earlier ZIP files were kept. Their SHA-256 values are unchanged before and
after the 0.14.1 build:

| ZIP | SHA-256 | State |
| --- | --- | --- |
| `dist/pornguard-ai-0.12.0.zip` | `5f1a14261c1c24eb2247173c835bea1505e24e6e6e58ed8e6b9d697e245a75ce` | Preserved |
| `dist/pornguard-ai-0.13.0.zip` | `eb62a2f53b78bd1f5fd993d69fbc35474f6282fd2f396da678cc1bc3ca60279d` | Preserved |
| `dist/pornguard-ai-0.14.0.zip` | `124253691dd5347c08e1a22815e98c1f176010ed0ffb44913cdbfcf5bf5e8ac3` | Preserved |
| `dist/pornguard-ai-0.14.1.zip` | `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` | New release |

`dist/` remains ignored by Git.

## 4. Test results after the version change

All checks listed below were rerun after the manifest changed to `0.14.1`.

| Check | Result | Status |
| --- | --- | --- |
| `tools/policy_test.mjs` | 127 passed, 0 failed | VERIFIED |
| `tools/status_test.mjs` | 54 passed, 0 failed | VERIFIED |
| `tools/rules_test.mjs` | 68 passed, 0 failed | VERIFIED |
| `tools/content_test.mjs` | 47 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs --phase=1` | 8 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs --phase=2` (same store) | 8 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs --phase=3` (fresh store) | 8 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs --phase=4` (fresh store) | 13 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs --phase=5` (fresh store) | 4 passed, 0 failed | VERIFIED |
| `tools/parity_test.py` | OK: math within 0.001, browser emulation within 0.05; 1 documented border warning (`suggestive-tall.jpg` low) | PARTIALLY VERIFIED (known border case explained) |
| `python build.py check` | OK, version 0.14.1 | VERIFIED |
| Edge smoke test | 17 of 17 checks, extension version 0.14.1 | VERIFIED |
| Edge status test | 18 of 18 checks, extension version 0.14.1 | VERIFIED |
| Edge lifecycle test | 22 of 22 checks, extension version 0.14.1 | VERIFIED |
| Edge fallback test | 9 of 9 checks, extension version 0.14.1 | VERIFIED |
| Edge UI capture and keyboard checks | 24 of 24 checks; 16 screenshots updated for 0.14.1 | VERIFIED |
| Edge performance comparison | 3 runs each for 0.13.0 and 0.14.1; all runs OK; timing gate passes | VERIFIED |
| Parity investigation | 10 fixtures x 3 sensitivities; 1 flip (tall, low); policy and postprocess score difference 0.0 | VERIFIED |

Evidence files: `tools/browser_smoke_report.json`,
`tools/browser_status_report.json`, `tools/browser_lifecycle_report.json`,
`tools/browser_fallback_report.json`, `tools/browser_ui_report.json`,
`tools/browser_perf_report.json`, `tools/parity_investigate_report.json`.

The parity test intentionally keeps the known border warning. The model and
thresholds were not changed to hide it. See `V0141_PARITY_INVESTIGATION.md`.

## 5. Parity summary

- Cause: **preprocessing**, not policy logic, postprocess math, inference
  backend or numerical rounding.
- Python desktop OpenCV path: pads, then resizes -> 0.7526 suggestive at low.
- JavaScript on the same Python output: 0.7526 suggestive. Policy matches
  exactly.
- Real production Edge path: resizes, then pads -> 0.7490 safe at low.
- Python on the exact Edge canvas tensor: labels and rounded scores match Edge
  (0.0 difference).
- Other inputs: 1 flip in 30 fixture/sensitivity cases. Any score within about
  0.02 of a threshold can flip between preprocessing paths. No weights,
  thresholds, preprocessing or model were changed.

## 6. Release statement and unverified items

**Chrome is NOT TESTED. AI precision and recall are NOT MEASURED. Blur on real
social feeds and real video playback are NOT TESTED. This release is not
universal or complete content protection.**

| Item | Status | Note |
| --- | --- | --- |
| Edge 159.0.4402.55 automated browser checks | VERIFIED | Smoke, status, lifecycle, fallback, UI, performance and parity investigation passed |
| Chrome browser behaviour | NOT TESTED | No Chrome run was made |
| AI precision and recall | NOT MEASURED | No labelled evaluation set was used. Do not claim accuracy |
| Real social-feed blur (Instagram, Reddit, X) | NOT TESTED | Only synthetic/demo pages and fixtures were used |
| Real video playback / frame blur | NOT TESTED | Video frame path was not watched in a real playing video |
| Real store install and update | NOT TESTED | No store upload or update flow was run |
| Screen reader and high-contrast review | NOT TESTED | Keyboard focus and labels were checked only |
| Remote blocklist fetch | NOT TESTED | Address is still empty |
| Chrome/Edge store policy review for 0.14.1 | NOT TESTED | No upload was made |

## 7. Release audit conclusion

The 0.14.1 package is built, the file list is verified, the model checksum is
unchanged, all automated tests pass, and all earlier ZIPs are preserved. The
documented border case and the unverified items above remain limits of this
release. The package is ready for user review and stop. Do not begin v0.15.
