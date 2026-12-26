# PornGuard AI 0.15.0 — model-free beta privacy policy

**Status: publication draft — not approved for store submission.** This policy must be completed with the eligible release operator's verified identity, postal address and dedicated privacy-request contact before publication.

## What the extension stores locally

The extension stores settings, custom website and keyword rules, timer/commitment state and activity counters in browser extension storage. It does not send those records to a PornGuard-operated server.

An upgrade from an earlier model-backed build may leave legacy media-verdict memory in local browser storage until the user clears it. This model-free beta does not use those old verdicts for classification and does not create new media verdicts.

## What the extension reads and processes locally

- The current page URL is used for packaged website rules and URL-keyword rules.
- The page title is inspected only when the user configures title-keyword rules.
- Visible, non-editable page text is inspected only when the user configures visible-text keyword rules. Form controls and editable content are excluded; each scan is limited to 5,000 text nodes. This may include text displayed in signed-in website areas (including message-like content) when rendered as ordinary visible page text. Leave this scope disabled on pages where you do not want such text scanned. The scan may include text a website renders inside a signed-in area, including message-like content, if it appears as ordinary visible page text. Leave this scope disabled on pages where you do not want such text scanned.
- Image and video elements may be enumerated. When media checking is enabled in settings, image URL strings may be passed locally to the extension service worker, which returns an unavailable result because no AI model is bundled. The media bytes are not fetched for classification. No image or video is classified, blurred or marked safe by AI in this beta.

## What is sent

The extension does not send page content, page addresses, keyword matches, settings or activity records to a PornGuard-operated service. The packaged block list is included in the extension; remote block-list updates are disabled. No telemetry, analytics or advertising SDK is configured.

The browser still makes ordinary network requests to websites the user chooses to visit. Those websites receive the request information inherent to normal browsing.

## Permissions

- storage: save settings, rules, timer state and activity counters.
- declarativeNetRequest: apply packaged and user-configured website-blocking rules.
- alarms: schedule local maintenance tasks.
- all-sites host access: apply URL rules and run the content script on websites. Title and visible-text inspection occurs only when the corresponding keyword rules are configured.

The model-free beta does not request the offscreen permission and does not bundle an AI model or inference runtime.

## Contact

General support: https://github.com/khem73/PornGuard-AI/issues

The release operator's verified name, postal address and dedicated privacy-request contact have not yet been supplied. This draft must not be published as the final policy until those details are added and reviewed.
