# Permission justification — PornGuard AI 0.15.0 model-free beta

| Permission | Why it is needed |
| --- | --- |
| storage | Save protection settings, custom website and keyword rules, timer/commitment state and activity counters in browser extension storage. |
| declarativeNetRequest | Apply the packaged adult-domain rules, safe-search rules and user-configured website-blocking rules. |
| alarms | Schedule local maintenance tasks. |
| Host permission, all sites | Apply site and URL rules across websites. The content script checks page titles and visible non-editable text only when the user configures the corresponding keyword rules. It may pass image URL strings locally to the extension service worker to receive an unavailable AI result; it does not fetch media bytes for classification. |

The model-free beta does not request offscreen, tabs, webRequest or cookies. It does not run AI image or video inference.

The content script does not read form controls, editable content, passwords, private messages or keystrokes. Visible-text keyword scanning is user-configured and limited to 5,000 text nodes per scan.
