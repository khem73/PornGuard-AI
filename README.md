# PornGuard AI

A Chromium browser extension project for local-first content moderation. The
project combines website and keyword rules with an optional on-device image
classification path. It is not universal protection and must not be described
as detecting every unsuitable image or video.

## Current release status — 21 December 2026

**No public release is currently authorized.** The repository is in technical
and rights review. The build profiles create test/review packages; a successful
build does not constitute legal approval or store-submission approval.

### Selected model

- Publisher: NotSoCompany
- Model: NotSoSafety vision nano, v0.10-preview
- Training run: s1-v5.1-nano
- Licence declared by publisher: Apache-2.0
- Publisher's model card says free for commercial use under Apache-2.0.
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19,870,256 bytes

The project keeps the publisher's Apache-2.0 LICENSE, NOTICE and CREDITS
archive. The publisher describes the training-data sources and attribution
approach. PornGuard AI has not independently audited every upstream data
right. See the release-readiness register.

**NudeNet is excluded** from the selected provider and current distribution
profiles. Its unresolved model rights are not part of the selected model path.

## Source and third-party licences

PornGuard AI source code is licensed under GNU AGPL-3.0; see LICENSE.
The selected NotSoSafety model is separately declared Apache-2.0 by its
publisher. These are separate licence grants with separate obligations.
Do not remove or replace either licence. Before distributing a package, review
the complete source, notices, corresponding-source obligations, and the exact
combination of components with a qualified reviewer.

The project's current model evidence record is model_approval.json. Despite its
historical filename, it is **not a release approval**. It records the
publisher's model-licence declaration and explicitly marks training-data
review, third-party review, contributor ownership and public distribution
authorization as pending.

## Build profiles

The names below identify build configurations, not permission to publish.

### Model-free beta candidate

Contains site/domain and keyword functionality supported by this build.
It contains no model weights or ONNX Runtime inference files. AI image/video
classification is unavailable.

Run:
    python build.py check --profile public
    python build.py zip --profile public

### NotSoSafety model-backed review candidate

Uses the pinned NotSoSafety FP32 artifact and local ONNX Runtime Web. The
builder writes MODEL_DISTRIBUTION_STATUS.json into the package with
public_distribution_authorized set to false. It is for internal testing and
review only; do not submit it to a store or distribute it publicly.

Run:
    python tools/acquire_notsosafety_model.py
    python build.py deps --profile model-backed
    python build.py check --profile model-backed
    python build.py zip --profile model-backed

Load the staged extension only in a controlled development browser profile.
The staging path is dist/staging/<profile>/extension.

## Verification status

## Browser acceptance evidence (Sprint 27/28, 21 December 2026)

Exact generated ZIP files were installed in clean browser profiles.

**Model-backed profile** (NotSoSafety FP32 + ONNX Runtime Web):
- Google Chrome: 27/27 checks passed (tools/qual_modelbacked_chrome.json)
- Microsoft Edge: 27/27 checks passed (tools/qual_modelbacked_edge.json)

**Model-free profile** (site/domain and keyword filtering only):
- Google Chrome: 17/17 checks passed (tools/qual_public_chrome.json)
- Microsoft Edge: 17/17 checks passed (tools/qual_public_edge.json)

These checks cover extension installation and startup, cold/warm model
initialization, real inference on harmless synthetic fixtures, error and
malformed-input handling, offscreen lifecycle and queue recovery, settings
persistence, blocking rule installation and application, false-positive
protection with benign cases, network and permissions behaviour, and console
errors. They use synthetic fixtures only. They are not proof of real-world
accuracy or recall, and they are not proof of universal protection.

The following gaps remain open:

- Clean-checkout rebuild and independent inspection of the exact ZIP artifacts:
  **PENDING** (Sprint 29 rebuild of 0.14.2).
- Project-specific precision/recall qualification: **NOT MEASURED**.
- Real-world feed/video coverage: **NOT VERIFIED**.
- Full network/privacy audit: **PENDING**.
- Independent training-data/upstream-rights review: **PENDING**.
- Contractor/contributor ownership evidence: **PENDING**.
- Final AGPL and complete third-party distribution review: **PENDING**.
- Public distribution authorization: **false**.

Unit and policy-path test results in sprint handovers are contractor-reported;
they are not a substitute for the browser, package and independent review gates
above. No accuracy, recall, or universal-protection claim is made.

## Privacy and data handling

The intended model-inference architecture is local. Do not make an absolute
"nothing leaves the device" claim until the complete packaged extension's
network behaviour, permissions, storage and diagnostics have been independently
inspected. The privacy policy and store disclosures must match observed code,
not marketing assumptions.

## Release rule

Do not publish, upload to an extension store, make a public model-backed ZIP
available, or advertise commercial availability until every mandatory item in
RELEASE_CHECKLIST.md and RELEASE_READINESS_REGISTER.md has evidence and the
required adult/legal review has been completed.


## Current 0.16.0 website-blocking scope — 27 December 2026

The model-backed 0.16.0 review candidate intentionally includes **no bundled
default adult-domain database**. The package has an empty blocklist, an empty
adult DNR ruleset, and no third-party domain feeds. This is an explicit
product-scope decision, not a missing download.

Website filtering is limited to website block/allow entries and keyword rules
created by the user. A fresh install does not automatically block websites
from a packaged default catalogue. Supported images and sampled video frames
may be checked locally when the AI runtime is available and the privacy
disclosure has been accepted. AI media checks are separate from website rules
and do not provide comprehensive site coverage.

See extension/PRODUCT_SCOPE.md. The exact package and all listing materials
must retain this limitation. Do not claim a preloaded domain list,
comprehensive domain coverage, or universal protection.
