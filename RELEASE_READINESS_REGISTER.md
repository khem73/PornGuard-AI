# PornGuard AI — Release Readiness Register

**Last updated:** 21 December 2026  
**Current decision:** **NO-GO for public distribution, store submission or commercial launch.**

This register separates repository facts, publisher declarations,
contractor-reported tests and unresolved external reviews. It is not legal
advice.

## Status summary

| Gate | Status | Evidence / next action |
|---|---|---|
| Selected model licence | Publisher declares Apache-2.0 and free commercial use | Current NotSoSafety Nano model card |
| Model artifact identity | Pinned | Revision, FP32 artifact, SHA-256 and size in model_provenance.json |
| Model licence materials | Present in source tree | LICENSE, NOTICE and CREDITS archive; final ZIP verification still required |
| Training-data upstream rights | **Pending** | Publisher discloses sources/attributions; no independent audit by this project |
| PornGuard AI source licence | AGPL-3.0 | Repository LICENSE; qualified review of combined work and source obligations pending |
| Contractor/contributor ownership | **Pending** | Obtain and review actual written agreements and contribution provenance |
| Other third-party notices | **Pending final audit** | Reconcile exact package inventory and upstream versions/commits |
| NudeNet | Excluded | Do not add back without separate rights clearance |
| Real Edge E2E | **NOT RUN** in latest Sprint 34 report | Requires clean-profile browser test of actual staged package |
| Real Chrome E2E | **NOT RUN** in latest Sprint 34 report | Requires clean-profile browser test of actual staged package |
| New real model inference | **NOT RUN** in latest Sprint 34 report | Run pinned FP32 model through actual packaged extension |
| Project-specific precision/recall | **NOT MEASURED** | Do not claim an accuracy percentage |
| Real video-feed coverage | **NOT VERIFIED** | Test only supported surfaces using benign fixtures |
| Privacy/network audit | **PENDING** | Inspect all package-originated requests and data flows |
| Security scanner/package audit | **PENDING** | Run scanners and inspect actual candidate ZIPs |
| Public release authorization | **FALSE** | Requires all gates and qualified review |

## Model licence evidence

Selected model: NotSoSafety vision nano v0.10-preview, training run
s1-v5.1-nano, Apache-2.0 as declared by the publisher.

Pinned artifact:

- Revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19,870,256 bytes

The public model card states free commercial use under Apache-2.0. The model
LICENSE, NOTICE and CREDITS are included in the repository. Preserve the
relevant Apache notice conditions in every model-containing distribution.

The publisher says the model should not be used as the sole safety layer where
misses are costly. PornGuard AI must not claim universal coverage or model
accuracy that it has not independently measured.

**Important:** the publisher describes training-data sources and attributions,
but this project has not independently audited every upstream right. Do not
represent this as independent data-rights clearance.

## Required ownership evidence

Before distribution, a qualified adult/legal reviewer should inspect:

1. The contractor agreement and any later amendments.
2. The identity and authority of the contracting party.
3. Which contributions were made by the contractor, project owner and any
   subcontractors or other contributors.
4. The written rights granted to use, modify, reproduce, maintain and
   redistribute those contributions.
5. Any pre-existing contractor materials or third-party code included.
6. Whether all required contributor notices and attributions are present.

Do not infer ownership solely from GitHub commits, payment, or a delivery
summary.

## Technical evidence still needed

- Re-run model acquisition and verify the pinned artifact hash and size.
- Run the actual model using the staged model-backed extension.
- Run clean-profile Edge and Chrome tests independently.
- Inspect image discovery, supported video surfaces, profile application,
  navigation, worker restart, timeout and error recovery.
- Rebuild both package profiles from a clean checkout.
- Independently inspect ZIP contents, manifests and SHA-256 values.
- Run dependency scanners and generate an SBOM for the exact candidate.
- Inspect network requests, permissions, storage and diagnostic exports.
- Keep model accuracy/recall and unverified website coverage explicitly
  unmeasured.

## Build and distribution guard

model_approval.json is now an evidence record, not a release approval.
It must retain:

- training_data_cleared: false
- training_data_review_status: "not_independently_audited"
- public_distribution_authorized: false

The model-backed builder can produce only a review candidate. It must add
MODEL_DISTRIBUTION_STATUS.json to the package, clearly stating
public_distribution_authorized: false.

No person should change those flags to true just to make a build pass. They may
change only when actual written evidence has been reviewed and the release
decision has been documented.

## Final decision

**NO-GO.** The NotSoSafety model-level licence is a positive basis for use under
its stated Apache-2.0 terms. PornGuard AI's project-wide licensing, contractor
ownership, upstream component audit, browser testing, privacy/security
verification and final package review remain incomplete.
