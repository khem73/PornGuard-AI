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

CI run #94: https://github.com/khem73/PornGuard-AI/actions/runs/51906195063  
Candidate ZIP SHA-256: `370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0`  
Chrome: 25/25. Edge: 25/25. Both suites loaded the exact ZIP produced by this run. The package build and validation job also passed (39 package checks, 83 required-file checks, 56 model-free build checks; checksum verified).

This closes the automated exact-package interaction acceptance gate for the tested flows. It is not a claim of independent accessibility certification or a human user study.

## Remaining independent review

The exact-package automated browser suites cover the scripted add/edit/enable/disable/delete, persistence, URL/title/visible-text filtering, dynamic text and exclusion cases in their test fixtures. A human accessibility review (keyboard-only operation, focus visibility, screen-reader labels, zoom/reflow and narrow-window layout) is still recommended and cannot be honestly certified by an automated CI run.

## Decision

The source review and automated exact-ZIP browser acceptance are complete for the tested flows. Human accessibility review remains recommended. No legal, operator, privacy-hosting or store authorization is implied by this review.
