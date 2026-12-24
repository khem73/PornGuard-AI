# Permission Minimization Analysis — 0.16.0 AI Review Candidate

**Scope:** source usage audit for the model-backed review candidate.
**Date:** 24 December 2026.
**Distribution:** review candidate only; public distribution remains disabled.

## Current manifest scope

| Permission / scope | Observed use | Current assessment |
|---|---|---|
| `storage` | Settings, user-created rules, onboarding consent, activity and media-verdict memory | Required for persistence and current controls |
| `declarativeNetRequest` | Dynamic URL blocking rules | Required for domain blocking; packaged default adult rules remain empty and disabled |
| `alarms` | Re-apply/refresh local rules on a 12-hour schedule | Used; remote list updates are disabled. Removing it requires redesign and regression coverage |
| `offscreen` | Host ONNX Runtime WebAssembly model inference | Required for the current model-backed Manifest V3 design |
| `<all_urls>` host permission | Inject the content script on all sites and fetch page media for classification | Broad; required for current automatic all-site behavior, but a significant store-review risk |
| content script `all_frames` | Detect media embedded in frames | Supports current coverage; top-frame-only would reduce functionality |

## Narrower alternatives considered

- `activeTab` cannot replace automatic all-site scanning; it would require
  user interaction on each site.
- Optional host permissions could reduce initial access, but automatic
  protection would then be limited to hosts the user explicitly grants.
- Removing `alarms` is possible only after changing the local-rule refresh
  lifecycle; it is not unused in the current implementation.
- Removing `offscreen` breaks the current local ONNX/WASM inference design.
- Removing `declarativeNetRequest` breaks domain blocking.

## Decision

No permission change is made in this phase. The current permissions have
identified code paths, but this does not itself establish store-policy
acceptability. The broad `<all_urls>` scope must be clearly disclosed and
reviewed independently before publication. A future optional-host-permission
architecture can be considered as a separate product trade-off, not silently
substituted into this candidate.
