# Public Beta Privacy Notice — 0.15.0 model-free

This beta uses storage, declarativeNetRequest and alarms; it does not request offscreen. Packaged domain rules and URL-keyword rules are applied locally. Page titles and visible, non-editable page text are inspected only when the user configures the corresponding keyword rules; visible-text scans exclude form controls and editable content and are limited to 5,000 text nodes.

Image and video elements may be enumerated. Image URL strings may be passed locally to the extension service worker to return an unavailable result, but media bytes are not fetched for classification. AI image and video inference are unavailable, and unchecked media must not be treated as safe.

Settings, rules, timer state and activity counters are stored in browser extension storage. Legacy media-verdict memory from an earlier model-backed version may remain after upgrade until cleared. The extension does not send page content, page addresses, keyword matches, settings or activity records to a PornGuard-operated server. Remote block-list updates are disabled; no telemetry, analytics or advertising SDK is configured. Normal browsing requests to websites selected by the user still occur.
