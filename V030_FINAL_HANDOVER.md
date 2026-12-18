# V030 Final Handover

Date: 18 December 2026
Branch: `v030-final-product-acceptance`
HEAD: see `git rev-parse HEAD` on branch `v030-final-product-acceptance`

## Working tree

Clean at commit time. No uncommitted changes.

## Frozen release

- Tag `v0.14.1`: `cfe914774cfd17101e5109cf197cbb86f7da92d6`
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- ZIP SHA-256: `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`
Unchanged.

## Browsers tested

- Microsoft Edge 159.0.4402.55: all browser tests pass.
- Google Chrome: not installed on this machine; Chrome-specific acceptance
  could not be executed. The extension uses standard WebExtension APIs and
  the same code path is expected to work.

## Test commands and exit codes

- `python tools/run_validation.py`: exit 0, "All required checks passed".
  Includes 37 checks: Bun unit tests, Python research tests, model-free build
  tests, required-file tests, build boundary tests, and Edge browser tests.
- Bun tests: `bun test` (133 passed, 0 failed) plus per-file tests.
- Edge page-text test: `python tools/browser_page_text_test.py` (14 passed, 0 failed).
- Edge real NudeNet pipeline: `python tools/browser_real_nudenet_pipeline_test.py` (30 passed, 0 failed).
- Edge timeout/recovery: `python tools/browser_timeout_recovery_test.py` (14 passed, 0 failed).

## Feature status

- Extension install/startup: working, browser-tested.
- Domain/URL filtering: working, browser-tested.
- Keyword filtering: working, unit-tested.
- Image analysis pipeline (NudeNet): working, browser-tested.
- Video poster scanning: working, unit-tested.
- Page-text extraction/analysis: working, research-only advisory, browser-tested.
- Background/offscreen messaging: working, browser-tested.
- Queue/timeouts/retries/recovery: working, browser-tested.
- Cache/provider changes: working, unit-tested.
- Block page and controls: working, browser-tested.
- Diagnostics/privacy: working, unit-tested.

## Performance

- Bun page-text pipeline: small 0.013 ms, medium 0.089 ms, large 0.919 ms avg.
- Edge extraction: 0.4 ms for 147 chars / 5 nodes.
- Real NudeNet warm median ~267 ms, P95 ~306 ms, max 573 ms; 10 s deadline.

## Bugs found and fixed

- None new in V030. Prior V027/V028/V029 fixes remain in place.

## Remaining limitations

- No real adult-content page-text classifier; toy model is advisory only.
- Page-text classifier is English-only.
- Chrome not tested on this machine.
- Model licensing unresolved (AGPL evidence vs PyPI MIT).
- No public release ZIP or store submission.



## Delivered artifacts

- Extension ZIP: `dist/pornguard-ai-v030.zip`
  - Size: 17,122,661 bytes
  - SHA-256: `c4b0822fade3b030a746e150981e9e6545eceb0d72e9cdc7838cb37ab83d28fb`
  - Built from commit: `bb551cb344ec8115c80019196592e1d813a2079b`
  - Source: `extension/` directory (42 files, manifest name "PornGuard AI - Content Blocker", version 0.14.1)
- Demonstration video: `dist/v030-demo.mp4` (real screen recording of Edge with the extension loaded)
- Source code: this repository, branch `v030-final-product-acceptance`

## Installation instructions

1. Download `pornguard-ai-v030.zip`.
2. Unzip it to a folder (e.g. `pornguard-ai-v030`).
3. Open Edge or Chrome and go to `edge://extensions` or `chrome://extensions`.
4. Turn on "Developer mode".
5. Click "Load unpacked" and select the unzipped folder.
6. The extension "PornGuard AI - Content Blocker" appears in the toolbar.

## Installation and usage

1. Load `extension/` as an unpacked extension in Edge/Chrome.
2. Open options to configure protection.
3. Sites are blocked by domain rules; images are scanned by NudeNet.
4. Page-text analysis is research-only and advisory.