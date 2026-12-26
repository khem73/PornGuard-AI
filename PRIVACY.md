# Privacy Summary — PornGuard AI 0.15.0 Model-Free Beta

**Publication status:** Draft. The hosted policy at `store/privacy.html` is not approved for publication until the release operator supplies verified contact details and completes review.

## Data stored locally

The extension stores protection settings, custom website and keyword rules, timer/commitment settings, and activity counters in `chrome.storage.local`. It does not send these records to a PornGuard-operated server.

## Page access and local processing

The manifest grants access to all websites and injects a content script on all pages so the extension can apply its blocking rules. In this model-free beta:

- The packaged domain rules are applied by the browser's declarative network filtering.
- The current page URL is inspected locally for configured URL keyword rules.
- The page title is inspected locally when title keyword rules are configured.
- Visible non-editable text is inspected locally only when the user enables the optional visible-text keyword scope, which is off by default. Form controls and editable content are excluded; each scan is bounded to 5,000 text nodes. This can include text a website renders inside a signed-in area, including message-like content, if it appears as ordinary visible page text. Leave this scope disabled on pages where you do not want such text scanned.
- Image and video elements may be enumerated for status reporting. Image URL strings may be passed locally to the extension service worker to receive an unavailable result; they are not sent to a PornGuard server or stored as media verdicts. Media bytes are not fetched for classification. AI image and video detection are unavailable and an unchecked item must not be treated as safe.
- An upgrade from an earlier model-backed build may leave legacy media-verdict memory in local browser storage until the user clears it. This model-free beta does not use those old verdicts for classification or create new media verdicts.

## Network activity

- The packaged block list is included in the extension.
- Remote block-list updates and signed updates are disabled in this candidate.
- The extension does not transmit page content, page addresses, keyword matches, settings or activity records to a PornGuard-operated service.
- The browser still makes ordinary requests to the websites the user chooses to visit. Those websites receive the request information inherent to normal browsing.
- No telemetry, analytics or advertising SDK is configured in this candidate.

## Permissions

- `storage`: save settings, rules and activity counters.
- `declarativeNetRequest`: apply packaged and user-configured website blocking rules.
- `alarms`: schedule local maintenance tasks.
- `host_permissions: <all_urls>`: apply site rules and the content script on websites the user visits.

## Contact and publication

General support can be directed to the public GitHub issue tracker at https://github.com/khem73/PornGuard-AI/issues. The release operator's verified name, postal address and dedicated privacy-request contact must still be added to `store/privacy.html` before public store submission. Do not publish this draft as final until those details are supplied and reviewed.
