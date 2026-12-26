# Permission justification — PornGuard AI 0.15.0 model-free beta

| Permission | Why it is needed |
| --- | --- |
| storage | Save protection settings, custom website and keyword rules, timer/commitment state and activity counters in browser extension storage. |
| declarativeNetRequest | Apply the packaged adult-domain rules, safe-search rules and user-configured website-blocking rules. |
| alarms | Schedule local maintenance tasks. |
| Host permission, all sites | Apply site and URL rules across websites. The content script checks page titles only when title rules are configured. Visible non-editable text is checked only when the optional visible-text scope is enabled, and that scope is off by default. It may pass image URL strings locally to the extension service worker to receive an unavailable AI result; it does not fetch media bytes for classification. |

The model-free beta does not request offscreen, tabs, webRequest or cookies. It does not run AI image or video inference.

The content script excludes form controls and editable content. It does not access browser password-manager data. If visible-text keyword scanning is enabled, it can process any visible non-editable text rendered in the page, including text displayed inside signed-in website areas if rendered as ordinary page text. Users should leave this scope disabled on pages where they do not want such text scanned. Each scan is limited to 5,000 text nodes.
