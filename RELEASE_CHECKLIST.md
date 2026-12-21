# PornGuard AI — Release Readiness Checklist

**Status checked:** 21 December 2026  
**Current decision:** **NO-GO for public distribution or store submission.**

This checklist is evidence-based. A task is complete only when its evidence is
linked or stored in the repository. A green build, a passing unit test, or a
model licence alone does not authorize release.

See RELEASE_READINESS_REGISTER.md for the current evidence and owners.

---

## Gate 1 — Model licence and model provenance

- [x] Pin one model: NotSoSafety Nano v0.10-preview, training run
      s1-v5.1-nano.
- [x] Pin the exact FP32 artifact, immutable revision, SHA-256 and size.
- [x] Preserve the publisher's Apache-2.0 LICENSE, NOTICE and CREDITS archive.
- [x] Record that the publisher's current model card declares Apache-2.0 and
      free commercial use.
- [x] Record explicitly that this is model-licence evidence, not complete
      project-wide legal clearance.
- [ ] Obtain qualified review of the training-data provenance and upstream
      rights disclosures, including the publisher's stated non-redistribution
      and attribution arrangements.
- [ ] Confirm any relevant model, dependency, dataset or trademark terms with
      the appropriate rightsholders or qualified reviewer.
- [x] Keep NudeNet excluded from active providers and distribution packages.

## Gate 2 — Project ownership and open-source obligations

- [ ] Identify every human or organization that contributed code, design,
      assets, documentation, data lists or other copyrightable material.
- [ ] Obtain and review written contractor terms showing the rights granted to
      the project, the scope of permitted use, modification and redistribution,
      and any third-party materials used.
- [ ] Confirm each contributor had authority to provide their contribution.
- [ ] Have a qualified adult/legal reviewer assess the project AGPL-3.0
      obligations for the actual extension and its distribution model.
- [ ] Verify the exact corresponding source for each candidate package.
- [ ] Verify notices, modification notices and source-access arrangements.
- [ ] Keep the repository's AGPL-3.0 LICENSE intact.
- [ ] Keep each third-party licence and notice separate and intact.

Do not treat a contractor's delivery summary, commit history or invoice alone
as proof that the project owns all contributed intellectual property. Review
the actual written agreement and contributor provenance.

## Gate 3 — Complete third-party inventory

- [ ] Generate an inventory from the exact staged package contents.
- [ ] Reconcile ONNX Runtime Web and all shipped WASM/runtime files against
      their exact versions, hashes, licences and upstream notices.
- [ ] Verify the Public Suffix List snapshot, source commit and MPL-2.0 notice.
- [ ] Verify every source merged into the adult-domain list, including the
      exact upstream versions/commits and required attribution.
- [ ] Verify the oisd list snapshot and licence text against the precise
      source used.
- [ ] Confirm assets, icons and any other included files have documented
      provenance and distribution rights.
- [ ] Remove stale or inaccurate component-inventory rows.
- [ ] Verify both generated ZIP files contain exactly the required notices.

## Gate 4 — Technical and model qualification

- [ ] Reproduce model acquisition from the pinned revision.
- [ ] Verify the model hash and size before loading.
- [ ] Independently verify preprocessing and model input/output contract.
- [ ] Run the harmless synthetic image qualification corpus through the
      actual model.
- [ ] Measure score stability across supported image transformations.
- [ ] Test malformed, unsupported and oversized inputs safely.
- [ ] Confirm unknown, unsupported and failed inference are never marked as
      successful safe classifications.
- [ ] Verify moderation-profile behaviour through the production policy path.
- [ ] Keep project-specific precision/recall marked NOT MEASURED unless an
      appropriately authorized, independently governed evaluation exists.
- [ ] Document model limitations and avoid claims of universal protection.

Only benign synthetic fixtures and simulated policy evidence are required for
the current engineering regression suite. Do not use private personal images
or collect sensitive test material.

## Gate 5 — Browser and user-journey verification

- [x] Source-tree smoke harness ran in Edge 159.0.4402.72 — 17/17 checks;
      report: tools/browser_smoke_report.json.
- [x] Source-tree smoke harness ran in Chrome 159.0.8154.113 — 17/17 checks;
      report: tools/browser_smoke_chrome_report.json.
- [x] Both source-tree smoke reports include real NotSoSafety FP32 inference
      on harmless generated synthetic fixtures and failure handling.
- [ ] Install the exact generated model-backed ZIP in a clean Edge profile.
- [ ] Install the exact generated model-backed ZIP in a clean Chrome profile.
- [ ] Verify image discovery, actual model inference, policy action and UI
      status using the packaged ZIP, not a source-tree copy.
- [ ] Verify supported video surfaces separately; unsupported captures remain
      explicitly unsupported/uncertain.
- [ ] Verify startup, service-worker restart, offscreen lifecycle, tab close,
      navigation, timeout and recovery in the packaged ZIP.
- [ ] Verify onboarding, settings, profiles and diagnostic export in the
      packaged ZIP.
- [ ] Record exact OS/browser versions, package hashes, console errors,
      screenshots and machine-readable results.
- [ ] Do not mark a packaged browser passed if the ZIP itself was not run.

**Qualification note:** the existing browser smoke harness copies the source
extension to a temporary profile, adds a test-only permission and a test-only
self-test page. Its 17/17 results are valid source-tree smoke evidence, not
proof that either generated ZIP passed browser acceptance.

## Gate 6 — Privacy and security

- [ ] Inspect the actual package's network requests, including startup,
      model/runtime acquisition, update checks and error paths.
- [ ] Verify that image pixels, frames, page text and browsing-derived content
      are not sent to external inference or analytics services.
- [ ] Reconcile manifest permissions and host permissions with a documented
      least-privilege justification.
- [ ] Verify storage retention, cache clearing, settings backup and diagnostic
      redaction in the packaged build.
- [ ] Run dependency vulnerability checks and record scanner/version/coverage.
- [ ] Generate an SBOM from the exact release candidate.
- [ ] Run static/security checks and inspect the actual ZIP contents.
- [ ] Add regression tests for any security or privacy defect found.
- [ ] Publish a privacy policy whose statements match observed behaviour.

## Gate 7 — Package and distribution approval

- [ ] Rebuild the model-free beta candidate from a clean checkout.
- [ ] Rebuild the NotSoSafety model-backed review candidate from a clean
      checkout.
- [ ] Independently inspect both ZIPs.
- [ ] Verify SHA-256 hashes and build manifests.
- [ ] Verify the model-backed ZIP contains
      MODEL_DISTRIBUTION_STATUS.json with
      public_distribution_authorized set to false until formal approval.
- [ ] Verify the model-free package contains no model weights or inference
      runtime.
- [ ] Verify the model-backed package contains no NudeNet weights or loader.
- [ ] Obtain project-wide legal/ownership review.
- [ ] Obtain product, privacy and security sign-off.
- [ ] Obtain explicit release authorization from the responsible owner and
      qualified adult/legal reviewer.

## Release decision

**Current result: NO-GO.**

The model's published Apache-2.0 licence is a positive model-level permission
basis. The remaining project-wide rights, ownership, technical, browser,
privacy, security and package gates have not all been evidenced. Do not
interpret a candidate ZIP as release authorization.
