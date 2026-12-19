# PornGuard AI V036 — CI Report

Workflow: `.github/workflows/public-beta-ci.yml`

## Triggers

- Pull requests targeting `release/v035-public-beta-package`.
- Pushes to `release/v036-beta-reliability-gate`.
- Manual workflow dispatch.

## Permissions

Least privilege: `contents: read`.

## Steps

1. Checkout exact commit.
2. Set up Python 3.12.
3. Set up Node 20.
4. Run public-profile build (`python build.py zip --profile public`).
5. Run ZIP-level artifact test (`tools/public_beta_artifact_test.py`).
6. Run model-free background tests.
7. Run signed-update tests (`tools/signed_update_test.mjs`).
8. Run required-file tests (`tools/build_required_files_test.py`).
9. Run model-free build tests (`tools/model_free_build_test.py`).
10. Verify SHA-256 (`sha256sum -c`).
11. Upload ZIP, checksum, build manifest, test logs, and reports as a GitHub Actions
   artifact with a 30-day retention period. This is a controlled evaluation artifact,
   not a public release.

## Status

The V036 workflow was created but its first two remote runs FAILED:
- Push run: https://github.com/khem73/PornGuard-AI/actions/runs/50492335492 (failed)
- PR run: https://github.com/khem73/PornGuard-AI/actions/runs/50492347777 (failed)

Root cause: tools/signed_update_test.mjs used the Bun-specific `import.meta.dir`,
which is undefined under Node.js 20. No artifact was uploaded by those failed runs.

The CI PASS wording from V036 is retracted. The failure is corrected in the
V036.1 hotfix (release/v0361-ci-hotfix), which produced a successful run:
https://github.com/khem73/PornGuard-AI/actions/runs/50498792866 (SUCCESS).
