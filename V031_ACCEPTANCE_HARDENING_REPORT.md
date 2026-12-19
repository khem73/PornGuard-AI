# PornGuard AI V031 — Acceptance hardening report

## 1. Scope and safety

- Work performed on branch `feature/v031-acceptance-hardening` at baseline
  commit `afc621c6122d9d89a9f8eead7230f062ade69a62`.
- No model weights, architecture, thresholds, blocking policy, public release
  or store submission was made.
- No reset, rebase, history rewrite or deletion of historical deliverables.
- V030 branch and ZIP and the `v0.14.1` tag remain unchanged (hashes verified).

## 2. Files modified in this closeout

Documentation/licensing (this assignment):
- `extension/THIRD_PARTY_NOTICES.md` (rewritten, comprehensive)
- `build.py` (`DEV_NOTICES` rewritten)
- `tools/third_party_inventory.json` (new, machine-readable inventory)
- `MODEL_PROVENANCE_AND_LICENSING.md` (new)
- `V031_PRIVACY_ASSESSMENT.md` (new)
- `V031_SECURITY_ASSESSMENT.md` (new)
- `V031_USER_GUIDE.md` (new, supersedes base guide with hardening additions)
- `V031_TEST_EXECUTION_REPORT.md` (new)
- `V031_ACCEPTANCE_HARDENING_REPORT.md` (this file)

Functional changes (already in working tree from prior hardening step):
- `extension/commitment.js`, `extension/site_export.js` (new)
- `extension/keywords.js`, `extension/settings.js`, `extension/backup.js`,
  `extension/dashboard.js`, `extension/dashboard.html`, `extension/options.js`
- `build.py` (required package list: commitment.js, site_export.js, LICENSE,
  THIRD_PARTY_NOTICES.md, vendor/public_suffix_list/LICENSE)
- `tools/run_validation.py` (includes new hardening tests)

## 3. Deliverables

1. Completed third-party notice pack — `extension/THIRD_PARTY_NOTICES.md`
   plus `extension/third_party_licenses/` (actual upstream licence texts).
2. Third-party component inventory — `tools/third_party_inventory.json` plus
   the summary table in the notices file.
3. Model provenance/licensing assessment — `MODEL_PROVENANCE_AND_LICENSING.md`.
4. Updated V031 user guide — `V031_USER_GUIDE.md`.
5. Updated privacy assessment — `V031_PRIVACY_ASSESSMENT.md`.
6. Updated security assessment — `V031_SECURITY_ASSESSMENT.md`.
7. Test execution report — `V031_TEST_EXECUTION_REPORT.md`.
8. Final distributable (hardened candidate) —
   `dist/pornguard-ai-v031-hardened.zip`.
9. SHA-256 hashes — see section 6.
10. Git diff summary — section 7.
11. Release-readiness report — this file.

## 4. Third-party and model licensing status

- All shipped components are accounted for (see inventory).
- Required original licence texts are present (ONNX Runtime MIT, ORT third-party
  notices, ONNX Apache 2.0, Emscripten, musl, StevenBlack MIT, oisd GPL-3.0,
  PSL MPL-2.0).
- Ambiguous licensing explicitly flagged: NudeNet model weights UNRESOLVED.
- Model licensing independently checked: see MODEL_PROVENANCE_AND_LICENSING.md.
  The PyPI MIT metadata does not reliably cover the model file; repository,
  wheel licence and model metadata point to AGPL-3.0; Ultralytics YOLOv8 terms
  may also apply.

## 5. Privacy and security findings

- Privacy claims are supported by implementation evidence (see
  V031_PRIVACY_ASSESSMENT.md). Detection is local; no PornGuard endpoint.
- Security findings with severity are documented (see V031_SECURITY_ASSESSMENT.md).
  The highest-severity open item is the unresolved NudeNet licence (SEC-01, High).
- Credentialed fetch (`credentials: "include"`) is documented as a
  recommendation-only trade-off; credentials were not changed.
- mediaMemory disclosure added (URL + verdict metadata, max 5,000 / 30 days,
  flagged only, clear control).

## 6. Hashes

- V030 ZIP: `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda`
- V031 dev ZIP (original, unchanged): `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`
- V031 hardened candidate ZIP: `1917d193c0e056e20fbcd089801994e7b054794dc6aece75d0a1a535eda44791`
- Model `nudenet-320n.onnx`: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`

## 7. Git diff summary

- Modified (tracked): `build.py`, `extension/backup.js`, `extension/dashboard.html`,
  `extension/dashboard.js`, `extension/keywords.js`, `extension/options.js`,
  `extension/settings.js`, `tools/run_validation.py`.
- New (untracked): `extension/commitment.js`, `extension/site_export.js`,
  `extension/LICENSE`, `extension/third_party_licenses/`,
  `extension/vendor/public_suffix_list/`, `tools/browser_hardening_acceptance_test.py`,
  `tools/v031_hardening_unit_test.mjs`, `tools/third_party_inventory.json`,
  plus documentation files listed in section 2.
- No commits made yet.

## 8. Test results

- Unit: 103 passed, 0 failed.
- Browser (Edge) hardening: 25 passed, 0 failed.
- Full runner: attempted; see V031_TEST_EXECUTION_REPORT.md.
- Chrome: NOT TESTED (Chrome not installed).

## 9. Release-readiness recommendation

**NO-GO for public release or store submission.** Blocking reasons:
1. NudeNet model weight licence and training-data rights are UNRESOLVED.
   Public redistribution of a package containing the model remains blocked.
2. Chrome parity is NOT TESTED.
3. Shorts/Reels remain PARTIAL (synthetic Edge fixtures only; live services not
   verified).
4. Accuracy/precision/recall are NOT MEASURED.

**GO (with conditions) for personal/owner testing and continued development:**
the hardening functional changes pass unit and Edge acceptance tests, the
hardened candidate ZIP is intact with the required notices, and historical
artifacts remain unchanged.

## 10. Next steps (not performed in this assignment)

- Obtain written rights-holder clarification for NudeNet before any public
  distribution.
- Run Chrome compatibility/parity checks when Chrome is available.
- Verify live Shorts/Reels structures.
- Commit the functional and documentation/licensing changes separately once
  reviewed.
