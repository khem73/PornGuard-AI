# PornGuard AI — licensing and distribution policy

Date: 19 December 2026

## Current decision

The NudeNet 320n model remains **UNRESOLVED / NOT CLEARED FOR PUBLIC REDISTRIBUTION**.

- File: `models/nudenet-320n.onnx`
- Upstream: `notAI-tech/NudeNet`, release `v3.4-weights`, file `320n.onnx`
- Frozen SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Training-data rights: unresolved.

The repository's AGPL-3.0 source licence does not automatically settle the separate model artifact's licence or redistribution rights. Neither package metadata nor an unrelated mirror is sufficient to prove rights in the exact model bytes.

## Distribution profiles

### 1. Private AI testing

The model and ONNX Runtime may be used for owner-controlled testing, subject to the terms that apply to the materials. The corresponding ZIP is explicitly named and stored as private testing. It must not be published, uploaded to stores, or shared as a public download while the model licence remains unresolved.

### 2. Model-free review candidate

The candidate excludes NudeNet weights, ONNX Runtime assets and model-specific runtime files. It retains the extension's domain and URL-keyword features and must say clearly that AI image detection and video-frame analysis are unavailable.

This is a **review candidate**, not an automatic legal clearance. The remaining source code, compiled blocklist data and Public Suffix List material retain their own licence and attribution obligations. The candidate must be reviewed as a separate distributable before public release.

### 3. Public full-AI build

The public full-AI build is blocked unless all of the following are present and verified:

1. The exact model SHA-256 matches the artifact covered by the permission.
2. An authoritative written grant or clarification explicitly covers public redistribution of that artifact.
3. The exact upstream licence text and required copyright/attribution notices are included.
4. The grantor/rightsholder and permission scope are recorded.
5. Qualified legal review explicitly addresses both the model licence and the provenance/training-data rights.
6. The training-data rights status is explicitly recorded as cleared, with an affirmative approval field.
7. The policy SPDX identifier matches the approval record exactly.
8. The evidence files are committed to the repository and their SHA-256 values match the approval record; the applicable upstream licence text must be under `extension/` so it is included in the public ZIP.
9. `licensing_policy.json` is updated to `license_status: "cleared"`, `training_data_rights_status: "cleared"` and `public_redistribution_allowed: true` only after the prior steps are complete.

The build script checks the approval structure, matching SPDX identifiers, explicit training-data-rights clearance, evidence-file presence and hashes, and exact model hash. These checks prevent accidental packaging; they cannot determine whether a letter is authentic, whether the reviewer is qualified, or replace legal judgement.

## Build commands

- Public review candidate: `python build.py model-free-candidate`
- Unpacked model-free development: `python build.py dev`
- Owner-controlled model download: `python build.py deps`
- Owner-controlled local integrity check: `python build.py check`
- Owner-controlled model-backed test archive: `python build.py private-ai-zip`
- Public full-AI build: `python build.py zip` — fails closed until formal approval is documented.

The default `build.bat` builds only the model-free review candidate. The separate `build-private-ai-testing.bat` explicitly creates an owner-testing archive.

## Change control

- Do not overwrite frozen release ZIPs, tags or historical model artifacts.
- Do not alter the model hash to reuse a previous approval.
- Any new model, quantisation, conversion, fine-tune or replacement artifact needs a new provenance and licensing review.
- Keep model licence status separate from project source code licensing.
- Do not describe the model-free candidate as fully protected: images and video frames are not analysed.
