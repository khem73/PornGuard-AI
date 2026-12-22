# Sprint 32 — Product review remediation and release-track plan

**Planning branch:** `work/sprint32-product-remediation-20261222`  
**Base commit:** `ed52ebfbbf5f316be1a06fd6e06b2b5a64173027`  
**Base package:** `pornguard-ai-0.14.2-model-backed.zip`  
**Base package SHA-256:** `8428da501b14833b3451e7a1f41b3dda7e0981c08ee86674cd893a916afe05e7`  
**Model revision:** `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`  
**Model SHA-256:** `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`

## 0. Non-negotiable preservation

- Preserve the existing NotSoSafety provider, pinned model bytes, model contract, ONNX Runtime Web/WASM setup, moderation policy, image queue and video-frame pipeline.
- Do not start another model-selection or AI-infrastructure rebuild.
- Keep this work on a new branch based on the exact base commit above.
- Never edit the prior exact-package ZIP in place. Every changed source build gets a new filename/hash record.
- Keep `training_data_cleared=false`, `training_data_review_status=not_independently_audited`, and `public_distribution_authorized=false`.
- The publisher's model-only commercial redistribution confirmation is now recorded separately. Do not conflate it with project-wide release approval.

## 1. P0 — Reliable website blocking

### Source facts to investigate

- `extension/rules/adult.json` is declared as the enabled static ruleset `adult` in `manifest.json`.
- The background worker calls `chrome.declarativeNetRequest.updateEnabledRulesets()` in `setBigRuleset()`.
- That function currently catches and suppresses errors.
- The background also records dynamic rule state in `ruleMode` and `ruleError`.

### Work

1. Diagnose actual live state with `getEnabledRulesets()`, `getAvailableStaticRuleCount()`, `getDynamicRules()` and relevant settings.
2. Stop silently swallowing static-ruleset activation/deactivation errors. Persist the error and surface it in the UI.
3. Verify whether the static ruleset contains the user's reported test domains and whether browser rule matching actually catches them.
4. Test through `declarativeNetRequest.testMatchOutcome()` or an equivalent non-navigation browser rule test. Do not navigate to real adult sites during automated tests.
5. Verify exact host, www host, subdomain, redirect to extension block page, iframe/subresource behavior, allowlist precedence, and rules after browser restart.
6. Test Chrome and Edge. Report each rule-set's enabled state and all errors.

### Acceptance

- All supplied test domains expected to be blocked match the actual browser rules.
- Static ruleset state is visible and truthful.
- One failed ruleset update cannot leave the UI claiming full protection.
- Allowlist behavior and false-block controls continue working.

## 2. P1 — Faster and more responsive AI scanning

### Source facts to profile

- The content script has a MutationObserver that schedules a sweep after a 400 ms debounce.
- It also has a 2,500 ms periodic page sweep.
- Video sampling currently uses a 2,500 ms interval.
- The image scheduler allows up to four concurrent image jobs.
- The background fetches the image with credentials omitted, decodes/transfers bytes to the offscreen model provider, and records classification latency.

### Work

1. Instrument discovery-to-result latency separately from network fetch, decode/preprocessing, queue wait, model inference and final DOM action.
2. Prioritize newly inserted, visible, in-viewport images over below-the-fold work.
3. Avoid redundant full-page sweeps when mutation events have already queued relevant media; retain a bounded fallback sweep for missed media.
4. Use `requestVideoFrameCallback` where supported, with a throttled fallback and strict backpressure.
5. Keep model initialization reusable; do not create repeated ONNX sessions.
6. Make concurrency adaptive and bounded. Do not overload WASM, CPU or memory.
7. Keep URL deduplication, pending-request sharing, retries and fail-safe states.
8. Verify lazy-loaded images, single-page-app route changes, social-feed reused elements, background images and videos.
9. Do not report a frame as scanned until real ONNX inference completes.

### Required benchmark report

Measure on the same machine/browser and same harmless synthetic fixtures before and after:

- time from media becoming eligible to scan dispatch;
- image fetch duration;
- decode/preprocessing duration;
- queue wait;
- ONNX inference duration;
- total time until blur/hide/block action;
- video frame capture-to-result duration;
- median and p95 for each relevant path;
- CPU/memory and queue peaks during a representative feed.

Do not claim “instant” protection. Set realistic performance acceptance targets from measured baselines and retain failure/unavailable accounting.

## 3. P1 — Configurable automatic site exit after an AI-positive result

### Desired behavior

Add an action that can leave the current tab and open PornGuard AI's own block page when the selected moderation policy returns a valid positive result.

The setting must support the existing explicit and suggestive categories. The user must be able to choose whether the automatic site-exit action applies to explicit only or both explicit and suggestive results. Keep the existing Blur and Hide media actions available.

### Implementation requirements

1. Add a typed, validated setting and migrate existing settings without overwriting user preferences.
2. Have the content script request a site-exit action only after the authoritative moderation policy returns an actionable explicit/suggestive result.
3. Add the new message type to `message_validation.js`.
4. In the background worker, validate the sender, use `sender.tab.id`, and navigate only that originating tab to the extension's own block page.
5. Deduplicate concurrent detections so a single tab is redirected once.
6. Handle detections originating in nested frames.
7. Include an AI-detection reason code on the block page; do not expose the media bytes, frame, image URL, or full browsing history.
8. Prevent redirect loops and avoid redirecting the extension's own pages.
9. Never redirect on safe, uncertain, invalid, unavailable, fetch-failed or inference-failed results.
10. Preserve allowlist behavior and do not let a frame in an allowlisted page trigger a redirect.
11. Keep video frame processing bounded and stop it after a redirect is requested.

### Acceptance

- Explicit positive result redirects the originating tab exactly once when configured.
- Suggestive positive result redirects only when the user has enabled that category.
- Safe/uncertain/error/unavailable results never trigger a redirect.
- Nested-frame positives redirect the correct top-level tab, not a separate unrelated tab.
- Back button returns to the previous page without an automatic redirect loop.
- Blur and Hide modes remain usable when automatic site exit is disabled.

## 4. P1 — Correct model status and remove misleading settings

### Verified UI defect

The settings page currently contains an “AI model (experimental)” file-upload section that says no model is bundled and reads a separate user-uploaded model slot. The model-backed package actually loads the pinned model directly from its packaged extension path and verifies its SHA in the production provider.

The user therefore sees “Model not installed” even though the model-backed package contains the model. This is a UI/state mismatch.

### Work

- Remove the old user-upload model upload/install/clear controls from the model-backed UI unless a genuinely supported custom-model feature is intentionally retained and separately labelled.
- Replace that section with live engine status from the real `engineStatus` / `warmUp` path:
  - model-backed build identity;
  - pinned model version/revision;
  - packaged model SHA status;
  - ONNX/WASM readiness;
  - initialization duration;
  - image/video capability status;
  - inference completed/failed and median/average latency.
- Never infer “ready” from model-file presence alone.
- Remove dummy controls for VPN filtering, guest mode, phone emulators, unsupported browsers and browser-profile blocking where no working product feature exists.
- Move privacy-safe diagnostics and settings backup into a compact Advanced area.
- Keep main navigation focused on Overview, AI Protection, Website Blocking, Media Actions, Lists and Advanced.
- Use consistent typography, spacing, responsive layout, clear status hierarchy, and concise descriptions.
- Capture before/after screenshots for desktop and a narrow viewport.

### Acceptance

- A model-backed build never says “No model is bundled” or “Model not installed” if the packaged model is present and the provider is healthy.
- A missing/corrupt model shows an accurate unavailable/error state.
- All visible controls are functional or clearly unavailable; no fake features.
- Diagnostics and backups remain available but do not dominate the main settings screen.

## 5. Test and release qualification

Run tests on the exact rebuilt ZIP in Chrome and Edge.

Required coverage:

- static and dynamic domain rules and their active states;
- supplied known-domain browser rule match tests without navigating to adult sites;
- real pinned model load and ONNX/WASM image inference;
- real video frame inference;
- performance and resource benchmarks;
- Blur and Hide;
- automatic site exit with explicit/suggestive configurations;
- no exit on safe/uncertain/failed results;
- allowlist, nested-frame, repeat-detection and restart cases;
- settings migration and live model status;
- responsive UI and all visible buttons.

For every final ZIP record source SHA, package SHA-256, file count, size, browser versions, test reports and known failures.

No mocked inference may be used to claim real AI acceptance.

## 6. Same-day work order boundaries

Do not combine unrelated legal cleanup, model replacement, retraining, or a visual-only redesign with these fixes. Work in this order:

1. Domain-blocking diagnostic and repair.
2. Correct misleading model status and remove nonfunctional controls.
3. Instrument latency and improve scheduling.
4. Add configurable automatic site exit.
5. Full exact-package Chrome/Edge acceptance and UI review.

The publisher's model redistribution confirmation is tracked in `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md`. Keep all other project release gates visible and unchanged until their own evidence is complete.


## 0.1 Model artifact variant decision

The project already integrates **NotSoSafety Vision Nano v0.10-preview** through the production provider path:

`ai_config.js` → `provider_factory.js` → `model_notsosafety.js` → ONNX Runtime Web/WASM.

The currently qualified project artifact is the **FP32** export:

- Upstream file: `onnx/notsosafety-vision-nano.fp32.onnx`
- Pinned revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Size: 19,870,256 bytes
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`

The publisher's 2026-12-22 written reply explicitly confirms that the same Apache-2.0 terms apply to this FP32 export as to the FP16 export. Therefore there is no need to replace the working FP32 model merely to obtain commercial redistribution permission.

The publisher also identifies an FP16 alternative (10,200,625 bytes; SHA-256 `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`). It is a separate model artifact, not the binary currently qualified by PornGuard AI. Do not silently substitute it. If a smaller download/runtime footprint is desired, evaluate FP16 on a separate candidate: verify its ONNX input/output contract, WASM operator compatibility, numerical score drift, moderation-threshold behavior, real image/video inference, latency and exact-package Chrome/Edge acceptance. Retain FP32 as the known-good baseline unless FP16 passes the same qualification gates.

No model weight, model precision, provider or inference runtime change is part of Sprint 32's product-remediation work.


---

## Implementation log — 22 December 2026

**Working branch:** `work/sprint32-product-remediation-20261222`  
**Untouched AI integration base:** `ed52ebfbbf5f316be1a06fd6e06b2b5a64173027`

### Completed source changes in this branch

1. **Static adult ruleset health is now verified rather than silently assumed.**
   - The background worker reads `getEnabledRulesets()` before and after changes.
   - It only attempts enable/disable when the actual state differs from the requested state.
   - It persists `adultRulesetStatus`, including requested state, verified enabled state, capacity telemetry and any activation/deactivation error.
   - Static-ruleset failures are incorporated into the existing website-rule error state so the product reports partial protection rather than falsely reporting full protection.

2. **Settings UI now surfaces website-rule health.**
   - It warns when the large adult-domain ruleset is requested but not enabled.
   - It no longer silently hides rule errors when dynamic rules still use redirect mode.
   - The retry button still requests a full rule rebuild.

3. **xhamster regression coverage added.**
   - Unit regressions assert the curated source contains `xhamster.com` and the generated rules match the root, `www` and a subdomain without matching a look-alike hostname.
   - The real-browser acceptance script now checks the actual DNR match evaluator for `xhamster.com` and `www.xhamster.com`, checks the enabled static ruleset through the browser API, and compares that with persisted status.
   - The browser acceptance test uses a test-only feedback permission in its throw-away test copy; no such permission was added to the shipped manifest.

4. **Misleading experimental model upload section removed.**
   - Removed the unused file picker, verify/install and clear-model controls.
   - Replaced them with a live packaged AI engine status view using the real `engineStatus` and `warmUp` messages.
   - The view reports the model version, provider, execution backend, pinned SHA, initialization status, inference counters and runtime latency.
   - Model-free builds now display an accurate unavailable state.

5. **Sprint 32 CI workflow added.**
   - Workflow: `.github/workflows/sprint32-product-remediation.yml`
   - It runs the rule-builder, protection-status, packaged-model UI, model-contract, capability and engine regression tests, and compiles the browser acceptance scripts.

### CI evidence

- Run `51070973323` on commit `783f4d726c2371a6dffa36770edd13596368a7dd`: **success**. All included test steps passed. This run predates the final packaged-model UI replacement and UI regression test.
- Run `51071583412` on commit `77cea0c69cea32ca96633376d80ca998b394eaf1`: queued at the time of this log update; do not treat it as passed until GitHub reports a conclusion.

### Still not claimed complete

- The modified browser website acceptance script has not yet been run in a real Edge session on this branch.
- No fresh model-backed ZIP has been built after these changes.
- No new exact-package Chrome/Edge AI acceptance or visual screenshots have been produced after the UI changes.
- The root cause of the user's installed-browser website blocking failure has not yet been confirmed. We have improved diagnostics and added xhamster match tests, but must still inspect the actual browser's settings, enabled rulesets and allowlist state to identify the exact runtime cause.
- AI latency profiling, automatic site exit, full interface redesign and remaining legal gates are still outstanding.

**Distribution remains disabled. No model weights, provider configuration or AI architecture have been changed by this remediation work.**
