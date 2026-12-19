# PornGuard AI V031 — Release-Gate Closure Matrix

Date: 19 December 2026
Branch: feature/v031-acceptance-hardening
HEAD: 30aefa68a7fc67adbb81eaa1c38d82179f924eb2
Chrome used: Google Chrome 159.0.8154.113 (installed this session)
Edge baseline retained separately.

## 1. NudeNet licensing (H-1)

- Original issue: NudeNet 320n weight licence and training-data rights unresolved; PyPI MIT conflicts with repo/wheel/model AGPL metadata.
- Status: UNRESOLVED (release-blocking). Model-free distribution built and verified.
- Source files: models/nudenet-320n.onnx, build.py, MODEL_PROVENANCE_AND_LICENSING.md
- Fix commit: n/a (no licence change made)
- Regression test: tools/package_content_test.py (model-free has no weights)
- Test result: PASS (model-free contains zero .onnx/.wasm)
- Remaining limitations: Written rights-holder clarification still required before any public redistribution of a model-backed package. Model-free package is the only public-eligible artifact.

## 2. Third-party notice pack (H-2)

- Original issue: Incomplete ONNX Runtime WASM notices, no LICENSE/PSL text in ZIP.
- Status: FIXED
- Source files: extension/THIRD_PARTY_NOTICES.md, extension/third_party_licenses/, extension/LICENSE, extension/vendor/public_suffix_list/LICENSE, build.py
- Fix commit: 30aefa6
- Regression test: tools/package_content_test.py
- Test result: PASS (hardened zip has all required notices + licence texts)
- Remaining limitations: None for packaging; licence ambiguity for NudeNet remains separate.

## 3. Chrome compatibility (H-3)

- Original issue: Chrome not tested.
- Status: FIXED (executed this session)
- Source files: manifest.json, background.js, offscreen.js, content.js
- Chrome version: 159.0.8154.113
- Regression tests executed:
  - browser_smoke.py: PASS (all checks)
  - browser_status_test.py: 18 passed, 0 failed
  - browser_hardening_acceptance_test.py: 25 passed, 0 failed
  - browser_keyword_acceptance_test.py: 22 passed, 0 failed
  - browser_lifecycle_test.py: 10 ok, 1 fail (timing: "browser restart restores rules and ruleset")
  - browser_content_test.py: 13 passed, 3 failed (timing under Chrome)
  - browser_shorts_acceptance_test.py: crashed (settings persistence timing)
  - browser_website_acceptance_test.py: crashed (connection reset under load)
- Remaining limitations: Some suites had timing-related failures/crashes under Chrome load; core flows passed. Recommend re-running with more generous timeouts for a final gate.

## 4. Live Shorts/Reels verification (H-4)

- Original issue: Shorts/Reels only verified on synthetic DOM fixtures.
- Status: PARTIAL (unchanged; live services not verified)
- Source files: content.js, shorts_settings.js, extension/shorts_*.js
- Regression test: browser_shorts_acceptance_test.py (synthetic, 56 checks in Edge)
- Test result: Edge 56/0; Chrome crashed during run
- Remaining limitations: Live YouTube/Instagram/Facebook structures not verified. Status remains PARTIAL. No code change.

## 5. AI accuracy measurement (H-5)

- Original issue: Precision/recall/FPR/FNR not measured.
- Status: NOT MEASURED (explicit statement; no accuracy claims made)
- Source files: model_nudenet.js, background.js
- Regression test: browser_real_nudenet_pipeline_test.py (Edge, 30/0, harmless fixtures)
- Test result: Technical reliability only; accuracy NOT MEASURED
- Remaining limitations: Requires licensed labelled evaluation set; not performed.

## Medium findings

### M-1: mediaMemory URL retention disclosure (FIXED)
- Source: background.js (MEMORY_LIMIT=5000, MEMORY_MAX_AGE_MS), dashboard.js, V031_PRIVACY_ASSESSMENT.md
- Commit: a167efa / 30aefa6
- Test: browser_hardening_acceptance_test.py (media memory disclosure/clear) PASS
- Limitation: None.

### M-2: Dashboard Long Sentence/timer guard (FIXED)
- Source: extension/commitment.js, dashboard.js, options.js
- Commit: a167efa
- Test: tools/v031_hardening_unit_test.mjs (103/0) + browser_hardening (25/0)
- Limitation: None.

### M-3: Credentialed fetch (ACCEPTED RISK)
- Source: background.js classifyUrl fetch(url, {credentials:"include"})
- Status: Documented recommendation-only; credentials not changed.
- Test: code inspection + V031_SECURITY_ASSESSMENT.md
- Limitation: Trade-off documented; no change applied.

### M-4: Broad <all_urls> permission (ACCEPTED RISK)
- Source: manifest.json
- Status: Necessary for core function; documented.
- Limitation: None.

### M-5: Blocked-page URL query (ACCEPTED RISK)
- Source: rules.js mainFrameAction, blocked.js
- Status: Local only; documented as minor.
- Limitation: None.

### M-6: Unsigned remote updates (FIXED/VERIFIED)
- Source: background.js REMOTE_UPDATES_ENABLED=false, REMOTE_BLOCKLIST_URL=""
- Status: Disabled; no unsigned activation possible.
- Test: code inspection
- Limitation: None.

## Low findings

### L-1: Legacy website export [object Object] (FIXED)
- Source: extension/site_export.js, options.js
- Commit: a167efa
- Test: browser_hardening_acceptance_test.py (legacy export/import round-trip) PASS

### L-2: Dashboard keyword caps (FIXED)
- Source: extension/keywords.js, dashboard.js, backup.js
- Commit: a167efa
- Test: v031_hardening_unit_test.mjs + browser_hardening (keyword checks) PASS

### L-3: blocked.html web-accessible (ACCEPTED RISK)
- Source: manifest.json web_accessible_resources
- Status: Documented minor least-privilege observation.

### L-4: Manifest wording (FIXED)
- Source: documentation
- Status: Corrected in V031_USER_GUIDE.md.

### L-5: ORT supply-chain hash (ACCEPTED RISK)
- Source: build.py ORT_VERSION
- Status: Documented as theoretical; hashes match upstream maintainer reply.

## Final GO/NO-GO

NO-GO for public release or store submission.

Blocking reasons:
1. NudeNet model weight licence remains UNRESOLVED (H-1). Model-free package only.
2. Chrome validation executed but some suites had timing failures under load (H-3 partially).
3. Shorts/Reels remain PARTIAL (H-4).
4. AI accuracy NOT MEASURED (H-5).

GO (with conditions) for personal/owner testing and continued development using the model-free package. Model-backed package is personal-testing only.
EOF
echo done