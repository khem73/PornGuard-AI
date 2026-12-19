# Permission justification

| Permission | Why PornGuard AI needs it |
| --- | --- |
| `storage` | Keep settings, custom block/allow lists, timer lock and long-sentence lock state on the device. |
| `declarativeNetRequest` | Block adult sites, add safe search and route blocked requests to the block screen. The browser does the blocking, not a script. |
| `alarms` | Run the timer lock in the background so a lock cannot be skipped by closing a tab. Also periodically re-applies the packaged rules to repair a lost list. Remote updates are disabled, so no network request is made. |
| Host permission, all sites (`<all_urls>`) | The block list must work on any adult site, safe search must work on every search engine domain, and content scripts must read the pictures and links on the page the user opens. PornGuard AI does not read page text, forms, passwords or messages. |

Permissions not requested in this build: `offscreen` (removed; no AI model runs).
`tabs`, `webRequest`, `cookies` and similar are not requested.
