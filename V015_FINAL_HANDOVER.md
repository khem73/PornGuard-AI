# PornGuard AI v0.15 final handover

Date: 17 December 2026

## 1. Repository state

- Repository root: `C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian`
- Branch: `v015-model-independent`
- Code HEAD before this documentation commit: `2153d5ca4cd0e775db2221a2fa7b8dc91a74279e`
- Working tree before this documentation commit: clean
- Annotated tag `v0.14.1`: `cfe914774cfd17101e5109cf197cbb86f7da92d6`
- Frozen model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Frozen ZIP SHA-256: `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`

The frozen v0.14.1 model, ZIP and tag were not changed.

## 2. Commits in this development phase

1. `e9144fa` - Vendor pinned Public Suffix List and use it for domain normalization
2. `efc976b` - Make model-free protection status and onboarding text accurate
3. `2c0f0f9` - Require all runtime modules and harden model-free build exclusions
4. `d3b46e7` - Correct third-party notices and document unresolved NudeNet status
5. `6981006` - Disable unauthenticated remote blocklist updates
6. `ec23fac` - Add Edge Add-ons policy review and keyword consistency checks
7. `2153d5c` - Restore conservative www handling in content allowlist matching
8. This documentation commit adds `V015_FINAL_HANDOVER.md` and `V015_RELEASE_READINESS_MATRIX.md`

## 3. Final session scope

This session performed verification and closure work. It did not add features.
It did not download or integrate a model. It did not modify v0.14.1.
It did not build a release ZIP.

## 4. Test results

Bun tests:

- `tools/rules_test.mjs`: 83 passed, 0 failed
- `tools/status_test.mjs`: 70 passed, 0 failed
- `tools/content_test.mjs`: 133 passed, 0 failed
- `tools/domains_keywords_test.mjs`: 140 passed, 0 failed
- `tools/model_free_bg_test.mjs`: 33 passed, 0 failed
- `tools/keyword_consistency_test.mjs`: 17 passed, 0 failed

Model research tests:

- `tools/model_research/owen_tests.py`: 289 passed, 0 failed
- `tools/model_research/owen_scoring_test.mjs`: 54 passed, 0 failed
- `tools/model_research/tests.py`: PASS

Build tests:

- `python build.py check`: OK, package looks ready to zip
- `python tools/model_free_build_test.py`: 60 PASS, 0 FAIL
- `python tools/build_required_files_test.py`: 57 PASS, 0 FAIL

Edge tests:

- `tools/browser_status_test.py`: 18 passed, 0 failed
- `tools/browser_lifecycle_test.py`: 22 passed, 0 failed
- `tools/browser_fallback_test.py`: 9 passed, 0 failed
- `tools/browser_model_free_test.py`: 20 passed, 0 failed
- `tools/browser_content_test.py`: 16 passed, 0 failed
- `tools/browser_smoke.py`: every browser check passed
- `tools/browser_perf_test.py --runs 1`: `all_runs_ok: true`

Memory tests were not present in this repository, so they were not run.

## 5. Public Suffix List audit

Verified facts:

- Snapshot file: `vendor/public_suffix_list/public_suffix_list.dat`
- Snapshot SHA-256: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`
- Pinned commit: `d55ac0cfb7319178f9a0fa26a12a5d259a553226`
- Licence: MPL-2.0, text present in `vendor/public_suffix_list/LICENSE`
- Generated file: `extension/psl_data.js`
- Generator: `tools/update_psl_data.py`
- Rule count: 10,602 rules
- ICANN and PRIVATE sections are both included

Behaviour verified by tests:

- Normal rules
- Wildcard rules
- Exception rules
- Internationalised domains converted to punycode
- `www.` handling for multi-label public suffixes
- Public-suffix-only allowlist rejection
- Subdomain matching
- Look-alike rejection

Fallback limitation:

- When no rule matches, `publicSuffixOf()` returns the last label. This follows the upstream implicit `*` rule.
- This can be broader than intended for a suffix that is absent from the pinned snapshot. For example, if a multi-label private suffix is missing, a parent domain may be treated as registrable.
- No code change was made for this in the final session. The behaviour follows the upstream format. The risk is documented here and in `V015_RELEASE_READINESS_MATRIX.md`.
- Recommended mitigation before release: keep the pinned snapshot current and prefer exact host entries when the registrable domain is uncertain.

## 6. Privacy and data flow

Verified network and data access:

| Component | Data accessed | Data transmitted | Destination | Reason |
|---|---|---|---|---|
| `background.js` local file reads | Packaged files such as `blocklist.txt`, `blocklist-meta.json`, `categories.json` | No user data | None | Load packaged rules and categories |
| `background.js` classifyUrl, full build only | Image bytes from the original image URL | Standard HTTP request to the original image host, with credentials | Original image host | Retrieve an image for local AI analysis |
| `background.js` classifyUrl, model-free build | None for AI classification | None | None | Returns `ai-unavailable` before any fetch |
| `background.js` classifyDataUrl | Data URL content | No network request | None | Convert a data URL locally |
| `model_nudenet.js` | Bundled model file | No user data | None | Load the local model |
| `content.js` | Page DOM, settings, stats | No network request | None | Warning chip, allowlist handling, local stats |
| `popup.js`, `options.js`, `settings.js` | Settings and stats | No network request | None | User interface |
| Remote blocklist | Stored URL is ignored | No network request | None | Remote updates disabled |

Additional findings:

- No analytics or telemetry code was found.
- No external script loading was found.
- No WebSocket, EventSource or sendBeacon usage was found.
- Remote blocklist fetching remains disabled even if a URL is stored.
- Disabling remote updates clears `remoteBlocklist` and writes a disabled status.
- Image analysis in the full build fetches the image from its original host, then processes it locally in the offscreen document. PornGuard AI has no server endpoint for image data.

## 7. Licensing

Verified licence positions:

- Repository source: AGPL-3.0
- Public Suffix List snapshot and generated `psl_data.js`: MPL-2.0
- StevenBlack/hosts porn-only data: MIT for the project, with upstream credits kept
- oisd nsfw data: GPL-3.0, compatible with AGPL-3.0
- ONNX Runtime Web: MIT
- NudeNet model weights: UNRESOLVED / NOT CLEARED FOR PUBLIC REDISTRIBUTION

The model-free development build includes the project and third-party notices.
It does not include model weights, ONNX Runtime, `engine.js`, `model_nudenet.js`,
`offscreen.js` or `offscreen.html`.

## 8. Microsoft Edge Add-ons policy review

The review is documented in `V015_EDGE_ADDONS_POLICY_REVIEW.md`.

Key points:

- The extension has one narrow purpose: block adult sites, adult URL keywords, and, in the full build, blur or hide explicit images and video frames on the device.
- No remotely hosted code is loaded.
- The model-free build is internal-demo-only and must not be represented as an approved store package.
- The full build contains NudeNet weights whose rights are unresolved.
- Final store wording, permission justifications, privacy policy URL, mature-content answer and content-policy treatment remain unresolved.
- Microsoft policy states that an extension and its associated data must not contain or display content that a reasonable person would consider pornographic or sexually explicit. The product blocks such content, but the extension's own content, listing, screenshots and bundled data still require review.
- No submission was made and no approval is claimed.

## 9. Model-free internal demonstration

Status: ready for internal demonstration.

Verified:

- `python build.py dev` creates an unpacked copy only
- No model weights
- No ONNX Runtime
- No model-specific inference implementation
- No offscreen AI runtime
- Manifest name: `PornGuard AI - Model-Free Dev`
- Manifest description: `Development build: blocks sites and URL keywords. AI image detection is off.`
- Permissions: `storage`, `declarativeNetRequest`, `alarms`
- AI image and video checking is clearly unavailable
- Site and keyword protection was verified in Edge with harmless fixtures

## 10. Remaining limitations

- Real-world accuracy, precision, recall and site coverage were not measured.
- Browser testing was performed in Edge only. Chrome and Firefox were not tested.
- The pinned Public Suffix List can become stale.
- Remote blocklist updates remain disabled.
- NudeNet rights remain unresolved.
- Owen XS and other model candidates are not integrated.
- No public privacy policy URL exists yet.
- Final store listing copy and screenshots were not reviewed.

## 11. What must happen before a public release

1. Resolve NudeNet rights or choose a model with clear redistribution rights.
2. Keep or refresh the pinned Public Suffix List snapshot.
3. Implement and test signed, authenticated remote updates, or keep them disabled.
4. Publish a privacy policy that matches the actual data flow.
5. Complete Partner Center permission justifications.
6. Decide and document the mature-content rating.
7. Review store listing text, screenshots and keywords.
8. Test in the target browsers.
9. Run the full regression suite again after any change.
10. Keep the frozen v0.14.1 release unchanged.

## 12. Classification key

- VERIFIED: checked in this session or by repository tests
- PARTIALLY VERIFIED: checked in part, with a remaining gap
- NOT TESTED: not checked
- NOT MEASURED: no measurement was made
- UNRESOLVED: a decision or fact is still open
- BLOCKED: cannot proceed without an external decision or right
