# Sprint 32.3 — Instruction 1/5: Canonical Blocklist Source Synchronisation Report

Date: 2026-12-23 (UTC)

Branch: `work/sprint32-product-remediation-20261222`

## 1. Clean source environment

- Expected remote HEAD at start: `054cc846cd93cfcd5d0cc48a2e7d566c29d584d9`
- Fetched remote branch and verified local HEAD: `054cc846cd93cfcd5d0cc48a2e7d566c29d584d9` (match)
- Fresh detached Git worktree: `../guardian-sprint33-instr1-20261223`
- Worktree source commit before the change: `054cc846cd93cfcd5d0cc48a2e7d566c29d584d9`
- `git status --porcelain` in the fresh worktree: empty
- The old dirty worktree (`guardian-sprint27`) was not used for the edit or build.

## 2. Canonical source correction

Files inspected:

- `blocklist.txt` (canonical maintained source)
- `extension/blocklist.txt` (packaged copy)
- `tools/curated_blocklist_provenance.json`

At the start commit `054cc84`, `extension/blocklist.txt` contained the curated `hotmaals.art` addition, but root `blocklist.txt` did not.

Change made in root `blocklist.txt`:

- Added the existing curated block at the end of the file, with the same provenance comment already present in the packaged copy and in `tools/curated_blocklist_provenance.json`:
  - comment lines 169–174
  - one exact hostname entry `hotmaals.art` on line 175
- No domain was duplicated.
- No third-party source attribution was invented. The entry remains a curated entry, not an OISD or StevenBlack entry.
- `tools/curated_blocklist_provenance.json` was not changed.

Commit that contains the canonical source correction:

`9749f64866a877147a5a2e840eab3124a7a06b25` — `fix(sprint32.3): record curated hotmaals.art in canonical blocklist source`

## 3. Build pipeline synchronisation

Command run in the fresh worktree:

`python build.py deps --profile model-backed`

Result: exit 0, `copy blocklist.txt (151 domains)`.

Verification after the command:

- `blocklist.txt` SHA-256: `b373711998fc69ee0b397ca446aff8ad0ef167ea970d612650dcd791f8cea20a`
- `extension/blocklist.txt` SHA-256: `b373711998fc69ee0b397ca446aff8ad0ef167ea970d612650dcd791f8cea20a`
- `cmp` result: **byte-for-byte identical**
- Both files: 175 lines
- `hotmaals.art` domain entry appears exactly once (line 175). The string also appears on comment line 170.
- Curated domain count: **151**
- `tools/blocklist_provenance.json`: `curated_excluded_count = 151`, `final_rule_count = 539312`
- `extension/blocklist-meta.json`: count 539312, 540 rules
- `hotmaals.art` remains curated (`hotmaals_curated = true`); it is not derived from OISD or StevenBlack.

### Test results

| Command | Result |
| --- | --- |
| `bun tools/rules_test.mjs` | Exit 0 — **94 passed, 0 failed** (includes `hotmaals.art` root/www/subdomain match and look-alike clear) |
| `bun tools/model_free_bg_test.mjs` | Exit 0 — **33 passed, 0 failed** |
| `python build.py check --profile model-backed` | Exit 0 — `OK: the package looks ready to zip`; `151 curated + 539312 in the big ruleset (540 rules)` |

## 4. Rebuild and package identity

Before rebuild, the previously verified ZIP `5ccd83f6…` was archived in the main repository `dist/`:

- `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`
- `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip.sha256`

The ZIP was rebuilt in the fresh worktree from commit `9749f64866a877147a5a2e840eab3124a7a06b25`:

`python build.py zip --profile model-backed`

Result: exit 0.

Package identity:

- Filename: `pornguard-ai-0.14.2-model-backed.zip`
- ZIP SHA-256: `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` (**unchanged**)
- ZIP size: 27,432,154 bytes
- ZIP file count: 89
- Sidecar SHA-256 matches actual ZIP: yes
- Build manifest source commit: `9749f64866a877147a5a2e840eab3124a7a06b25` (matches worktree HEAD at build time)
- Build manifest archive SHA-256: `5ccd83f6…` (matches)
- Model path: `models/notsosafety-nano.onnx`
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` (matches expected)
- Model size: 19,870,256 bytes (matches expected)

### Integrity checks

Evidence: `evidence/sprint32_3/canonical_blocklist_zip_audit.json` and `evidence/sprint32_3/canonical_blocklist_zip_syntax.json`

- Packaged `extension/blocklist.txt` in the ZIP equals canonical root `blocklist.txt` byte-for-byte: yes (SHA-256 `b3737119…`)
- Staging directory file count 89 equals ZIP file count 89
- Missing, extra, or mismatched files versus staging: none
- Build manifest member hashes and sizes versus ZIP: none missing, extra, or mismatched
- JavaScript conflict markers in packaged files: **0**
- Packaged JavaScript files parsed with Bun.Transpiler: **52 of 52 pass, 0 failed**

Because the ZIP SHA-256 remains `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0`, the existing Chrome exact-package product acceptance evidence remains applicable to the exact archive bytes:

- `evidence/sprint32_3/product_chrome_clean_rebuild.json`
- Browser: Chrome 159.0.8154.113, headless
- Result: 29 of 29 passed, `all_pass: true`, `partial: false`

## 5. Updated facts

`evidence/sprint32_3/facts.json` was updated with:

- Current branch and verified remote HEAD values
- Code/package source commit `9749f64866a877147a5a2e840eab3124a7a06b25`
- Canonical blocklist path `blocklist.txt` and packaged copy `extension/blocklist.txt`
- Curated domain count 151 and `hotmaals.art` entry count 1
- ZIP identity (SHA-256, size, file count) and model identity
- Rules test (94/94), model-free background test (33/33), and build check results
- Chrome exact-package evidence applicability for the unchanged ZIP

## 6. Scope and status

- No model replacement, threshold change, fine-tuning, or feature development.
- No main merge, public release, or store submission.
- `public_distribution_authorized=false`, `training_data_cleared=false`.
- AI accuracy is not claimed.
- Edge exact-package acceptance and the remaining AI/video/site-exit/diagnostics suites were not started. Stopped after Instruction 1/5 as instructed.
