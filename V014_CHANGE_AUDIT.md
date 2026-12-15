# v0.14.0 Change Audit

Date: 15 December 2026
Scope: repository state, baseline identification, change inventory.
No shipped feature was changed for this audit.

---

## 1. Git state

### As found before setup

| Check | Result |
| --- | --- |
| Repository root | `C:/Users/atnkh` (the Windows user profile, not the project) |
| Branch | `master` |
| Commits | **0** (`fatal: your current branch 'master' does not have any commits yet`) |
| `git status --short` in `guardian/` | `?? ./` (the whole folder is untracked) |
| `git diff --stat` | empty (nothing tracked) |
| `git diff --check` | empty (nothing tracked) |
| Tracked modified files | none (no tracked files exist) |
| Untracked | everything under `guardian/`; the home profile also shows many untracked personal folders |

The user-profile repository at `C:/Users/atnkh` had no commits and was left untouched.

### Repository set up for v0.14

- Git was initialized only inside the project folder `guardian/`, branch `master`
  (`C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian`).
- `git rev-parse --show-toplevel` must report this `guardian/` folder before every
  Git operation. It does.
- `dist/` (release ZIPs and unpacked copies), `__pycache__/` and `logs/` are ignored.
- **v0.13.0 is a reconstructed baseline, not original Git history.** No earlier
  commits existed. `extension/` was restored byte-for-byte from the preserved
  0.13.0 ZIP. The 0.13.0 package contains only the extension; tool and
  documentation files from 0.13.0 were not preserved separately.

## 2. Baseline identification

The release baseline is the preserved package, not a commit:

| Artifact | SHA-256 | Files |
| --- | --- | --- |
| `dist/pornguard-ai-0.12.0.zip` | `5f1a14261c1c24eb2247173c835bea1505e24e6e6e58ed8e6b9d697e245a75ce` | 29 |
| `dist/pornguard-ai-0.13.0.zip` | `eb62a2f53b78bd1f5fd993d69fbc35474f6282fd2f396da678cc1bc3ca60279d` | 29 |
| `dist/pornguard-ai-0.14.0.zip` | `124253691dd5347c08e1a22815e98c1f176010ed0ffb44913cdbfcf5bf5e8ac3` | 30 |

- **v0.13.0 baseline = `dist/pornguard-ai-0.13.0.zip`.**
- The current `extension/` tree is byte-identical to `dist/pornguard-ai-0.14.0.zip` (checked per file).
- No file on disk under `extension/` is missing from the 0.14.0 zip.
- Only source files in the zips can be compared. Tool and doc files from 0.13 exist only in
  their current (0.14) state plus the file list in `CHANGELOG.md`.

## 3. Change inventory: 0.13.0 to 0.14.0

### 3.1 Shipped extension (from zip diff)

| File | Group | Change |
| --- | --- | --- |
| `extension/policy.js` | v0.14 policy architecture | New. Label sets, `SENSITIVITY`, `verdictFromScores`, `scoreVerdict`. Pure, no imports, no browser API |
| `extension/engine.js` | v0.14 policy architecture | Removes the moved labels/thresholds/`scoreVerdict`; imports `scoreVerdict` from `policy.js` |
| `extension/background.js` | v0.14 policy architecture | Imports `verdictFromScores` from `policy.js`; `memoryVerdict` uses it; `scheduleSave()` duplicate removed |
| `extension/offscreen.js` | Cleanup | `readBytes` byte-buffer branch removed |
| `extension/rules.js` | v0.13 test correction (bug fix) | `groupDomains` measures the real regex; `MAX_REGEX_CHARS` 110 to 120; curated list 33 groups (66 dynamic rules) |
| `extension/manifest.json` | Release packaging | Version `0.13.0` to `0.14.0`. Permissions unchanged: `storage`, `declarativeNetRequest`, `alarms`, `offscreen` |

### 3.2 Tooling and docs

| File | Group | Change |
| --- | --- | --- |
| `tools/policy_test.mjs` | v0.14 policy architecture | New, 26 tests |
| `tools/rules_test.mjs` | v0.13 test correction | 3000-domain check now proves every domain matches |
| `tools/browser_smoke.py` | v0.13 test corrections | Phase two waits for `ruleCount` before it asks for rules |
| `build.py` | Release packaging | `policy.js` in required files and store scan |
| `CHANGELOG.md` | Documentation | 0.14.0 entry; 0.13.0 entry from the previous session |
| `ROADMAP_REVIEW.md` | Documentation | Status, §7 done, G6 fixed, §11 table |
| `EXTENSION_AI_PLAN.md` | Documentation | Version text and `policy.js` file row |
| `store/EDGE_LAUNCH.md` | Documentation | Package name `0.14.0` |
| `tools/browser_smoke_report.json` | Evidence | Last run 2026-12-15 08:35:21, version 0.14.0, 17 of 17 |
| `dist/pornguard-ai-0.14.0/` | Release packaging | Unpacked copy made by `build.py zip` (ignored by Git) |

### 3.3 Earlier v0.13.0 fixes (already in the 0.13.0 zip, documented in `CHANGELOG.md`)

- `background.js`: per-rule `isRegexSupported` check before `updateDynamicRules`; base64 `bytes64` for image bytes.
- `rules.js`: small regex groups, `requestDomains` and `extensionPath` for categories.
- `content.js`: `seenPosters` `WeakSet` to bounded `Set` (the sweep used to stop at the first video poster).
- `offscreen.js`: `readBytes` accepts `bytes64`.
- New in 0.13: `browser_smoke.py`, `browser_selftest.js`, `content_test.mjs`, `fake_dom.mjs`, `regex_probe.py`, `browser_probe.py`; `onnx_meta.py` real inference.

## 4. What this audit could not prove

- Tool and doc files from the 0.13.0 state are not recoverable byte-for-byte; only the 0.13.0
  extension package is preserved.
- The 0.12.0 zip was not compared file by file with 0.13.0. The 0.13.0 change list comes from
  `CHANGELOG.md` and the 0.14.0 diff.

## 5. Commit layout applied

| Commit | Contents |
| --- | --- |
| 1 `8e3b933` | Reconstructed v0.13.0 baseline: `extension/` from the 0.13.0 ZIP plus preserved project files. |
| 2 `064d7a4` | v0.14.0 policy split: `policy.js`, `engine.js`, `background.js`, `manifest.json`, `tools/policy_test.mjs`, `build.py`. |
| 3 (this commit) | v0.14.0 rules and offscreen cleanup, smoke-test wait fix, and matching tool and doc updates. |

Full hashes are shown in the handoff report and in `git log`.
