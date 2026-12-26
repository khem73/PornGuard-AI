# PornGuard AI — Microsoft Edge Add-ons listing draft (0.15.0 model-free beta)

**Publication status:** Draft; not approved for submission.

## Product name

PornGuard AI — Model-Free Public Beta

## Short description (max 132 characters)

Blocks listed adult sites and configured URL, title and page-text keywords. No AI media checks.

## Single purpose

Help users block listed adult websites and user-configured website and keyword matches in the browser.

## Full description

PornGuard AI 0.15.0 Model-Free Public Beta provides packaged website blocking and local keyword filtering.

**Features**
1. Blocks adult domains from packaged lists using the browser's declarative network filtering.
2. Checks URLs against packaged adult keywords.
3. Lets users add custom websites to block or allow.
4. Provides safe-search rules for supported search engines.
5. Includes Shorts/Reels and category controls where supported by the current settings.
6. Offers a block screen, timer lock and long-sentence lock.
7. Supports optional user-configured keyword rules for page titles and visible, non-editable page text. The visible-text scope is off by default. Visible-text scans exclude form controls and editable content and are limited to 5,000 text nodes. They may include text a site renders inside signed-in areas, including message-like content; users should leave this scope off on pages where they do not want such text scanned.

**Limitations**
- No AI model is bundled; AI image detection and video analysis are unavailable.
- Pictures and video frames are not classified, blurred or marked safe by AI.
- Remote block-list updates are disabled.
- It is not complete protection; content on an unlisted site or an address without a matching keyword may not be blocked.

**Privacy**
Settings, rules, timer state and activity counters are stored in browser extension storage. Page URL components are processed locally; page titles are processed only when title rules are configured, and visible text is processed only when the optional visible-text scope is enabled (off by default). Image URL strings may be passed locally to the extension service worker to return an unavailable result; media bytes are not fetched for classification. No page content, page address, keyword match, setting or activity record is transmitted to a PornGuard-operated service. No telemetry, analytics or advertising SDK is configured. Normal browser requests to websites the user visits still occur.

## Search terms (max 7)

content blocker, adult blocker, site blocker, keyword blocker, family safety, web filter, safe browsing

## Support URL

https://github.com/khem73/PornGuard-AI/issues

## Privacy policy URL

Not supplied. The policy draft must be hosted at a stable public URL after operator contact details are completed and reviewed.

## Publisher / developer identification

Publisher name, eligible operator identity, postal address and dedicated privacy contact: not supplied. Do not submit until the responsible eligible operator provides and verifies these details.
