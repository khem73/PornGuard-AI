# Model-free keyword UX review

Date: 26 December 2026  
Scope: v0.15.0 model-free candidate on `work/model-free-publication-prep-20261226`.

## Review result

**Source-level review: PASS WITH FIXES. Human hands-on usability/accessibility sign-off: still pending.**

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

CI run #89: https://github.com/khem73/PornGuard-AI/actions/runs/51898294822  
Candidate ZIP SHA-256: `92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972`  
Chrome: 25/25. Edge: 25/25.

These exact-ZIP browser checks are automation evidence. They do not establish that a human has completed the optional title/visible-text workflow, accessibility review, or usability sign-off after the dashboard copy/control corrections. Because dashboard files changed, the exact release ZIP must be rebuilt and both browser suites rerun before those changes can be considered package-validated.

## Remaining hands-on checks

- Add a title-only keyword; verify a title match is handled and an unrelated title is not.
- Add a visible-text-only keyword; verify visible non-editable text is handled while inputs, textareas, editable content and hidden nodes are excluded.
- Edit, disable, re-enable and delete a rule; verify saved state and live behavior after each action.
- Restart the browser and verify rules persist.
- Verify keyboard-only operation, focus visibility, screen-reader labels, zoom/reflow and narrow-window layout.

## Decision

The code-level review is recorded as passed with fixes. Human hands-on UX review remains pending, and the current source changes still require a new exact-ZIP build plus Chrome/Edge acceptance. No legal, operator, privacy-hosting or store authorization is implied by this review.
