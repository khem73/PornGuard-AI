# Permission Minimization Analysis

Date: 23 December 2026
Candidate SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492

## Current permissions

| Permission | Exact usage | Necessary? | Narrower alternative? | Effect of change |
|---|---|---|---|---|
| storage | Settings, mediaMemory, activity, stats, pageWorkload, onboarding | Yes | None (required for persistence) | Removing breaks all persistence. |
| declarativeNetRequest | Block adult domains via rules/adult.json | Yes | None (core blocking) | Removing breaks domain blocking. |
| alarms | Periodic tasks (remote update disabled) | Partial | Could remove if no periodic task needed | Removing disables any future scheduled update. |
| offscreen | Host ONNX model and WASM in offscreen document | Yes (model-backed only) | None for MV3 model inference | Removing breaks AI detection. |
| <all_urls> host permission | Content script injection on all sites; image fetches | Yes for automatic protection | activeTab cannot support automatic cross-site protection | Removing breaks automatic detection. |
| content_scripts all_frames | Detect media in iframes | Yes for embedded content | Could limit to top frame only | Reduces coverage of embedded adult content. |

## Optional host permissions investigation

Chrome optional host permissions (`optional_host_permissions`) could reduce the
initial prompt, but automatic protection across all sites requires broad access
at runtime. Replacing `<all_urls>` with `activeTab` would disable automatic
scanning. A separate technical design and regression tests are required before
any change.

## Proposed changes

None in this phase. Any permission change requires a separate commit and
rerun of Chrome/Edge acceptance tests. No runtime behavior changed.