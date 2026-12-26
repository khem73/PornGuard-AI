# Model-free keyword UX review

Date: 26 December 2026  
Scope: v0.15.0 model-free candidate on `work/model-free-publication-prep-20261226`.

## Review result

**Source-level review: PASS WITH FIXES. Automated exact-package interaction acceptance: PASS in Chrome and Edge (25/25 each). Human accessibility sign-off remains outside what CI can attest.**

This is a code and copy review, not a claim that a person physically clicked through the installed extension UI.

## Keyword flow reviewed

- Dashboard exposes a dedicated Keyword Blocking section.
- Each rule supports URL, page-title and visible-text scopes.
- Matching modes are Exact phrase and Any word.
- Add/edit validation rejects empty values, duplicates and entries over 120 characters; list validation caps the collection at 200 entries.
- Enabled state and delete/edit actions are represented in the dashboard.
- The matching implementation normalizes case, Unicode compatibility forms, accents, punctuation and zero-width characters; exact phrase uses token boundaries.
- Empty or invalid input is represented as unknown rather than safe.
- Existing automated browser keyword evidence covers add, persistence across restart, edit, enable/disable, delete, URL blocking, title overlays, visible-text filtering, dynamic text, form-field exclusion, hidden-text exclusion, non-ASCII URL keywords and the URL-rule token cap. The checked-in historical report is dated 19 December 2026 and is for a model-free development copy, not the current exact release ZIP.

## Defects found and corrected in this PR

1. The model-free dashboard's AI panel still described a bundled NudeNet model and AI media classification. The copy now says the model-free beta does not bundle an AI model or classify pictures/videos.
2. The model-free dashboard still labelled adult protection as including AI picture/video checks. It now says Adult website blocking.
3. The model-free dashboard offered a Start / warm up local model action. It is now disabled and labelled AI model not included in this build when the runtime reports a model-free package.
4. Model-specific sensitivity, blur/hide and reveal controls are disabled in model-free builds. The settings view now reads the package capability snapshot before rendering these controls.

## Exact-package evidence

Latest CI run #106: https://github.com/khem73/PornGuard-AI/actions/runs/51910253988  
Candidate ZIP SHA-256: `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`  
Chrome: 25/25. Edge: 25/25. Both suites loaded the exact ZIP produced by this run. Package checks 39/39, negative cases 16/16, background tests 33/33, signed-update tests 24/24, required-file checks 83/83, model-free build tests 56/56; checksum verified. Downloaded-artifact inspection confirmed the 47-file package contains no model/runtime/offscreen files and the visible-text scope is unchecked by default with its warning present.

The earlier run #94 evidence is historical and superseded for the latest source changes.

This closes the automated exact-package interaction acceptance gate for the tested flows. It is not a claim of independent accessibility certification or a human user study.

## Remaining independent review

The exact-package automated browser suites cover the scripted add/edit/enable/disable/delete, persistence, URL/title/visible-text filtering, dynamic text and exclusion cases in their test fixtures. A human accessibility review (keyboard-only operation, focus visibility, screen-reader labels, zoom/reflow and narrow-window layout) is still recommended and cannot be honestly certified by an automated CI run.

## Decision

The source review and automated exact-ZIP browser acceptance are complete for the tested flows. Human accessibility review remains recommended. No legal, operator, privacy-hosting or store authorization is implied by this review.
