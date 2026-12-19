# PornGuard AI V034 — Build and Distribution Security Report

Branch: feature/v034-release-gate-closure
V034 HEAD: 682965678fbe88ca1e35139dd5e4c6fc272ccdfc
Parent: 73645f247ce3db0a96b7bab68f0bd727b3722bce

## Summary

Build profiles are now explicit and fail-closed. Public (model-free) is the default for `check` and `zip`. Model-backed distribution requires verified approval evidence.

## Profiles

| Profile | Command | Model assets | Gate |
|---|---|---|---|
| public (default) | `python build.py check` / `zip` | forbidden | refuses if any model/ort/engine file present; notices must disclose NudeNet |
| private-testing | `--profile private-testing` + `PORNGUARD_PRIVATE_TESTING=1` | required | deliberate env opt-in |
| model-backed | `--profile model-backed` + `model_approval.json` | required | fails closed unless SPDX + training-data + licence verified |

## Changes

- `build.py`: added `required_files(profile)`, `FORBIDDEN_PUBLIC`, profile gates in `cmd_check` and `cmd_zip`, `--profile` argparse.
- Legacy `build.bat`/`build.py all` now default to public profile and fail if model assets present.

## Tests

- `python build.py check --profile public` → FAIL (refuses 9 restricted assets) — correct.
- `PORNGUARD_PRIVATE_TESTING=1 python build.py check --profile private-testing` → PASS.
- `python build.py check --profile model-backed` → FAIL (no approval file) — correct.
- `python tools/build_required_files_test.py` → 63 PASS.
- `python tools/model_free_build_test.py` → 63 PASS.

## Acceptance

- One unmistakably safe model-free public review build: YES (`python build.py dev`).
- No accidental route to publishing unresolved model: YES (public profile refuses model assets; model-backed requires approval evidence).

Status: Implemented, Tested, Verified.