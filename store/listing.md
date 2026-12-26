# PornGuard AI — store listing draft for version 0.15.0

**Product:** PornGuard AI — Model-Free Public Beta  
**Publication status:** Draft. This build does not provide AI image or video detection.

## Short description

Blocks listed adult sites and configured URL, title and page-text keywords. No AI media checks.

## Single purpose

Help users block listed adult websites and user-configured website and keyword matches in their browser.

## Detailed description

PornGuard AI 0.15.0 Model-Free Public Beta provides website blocking and keyword filtering.

**What it does**
- Blocks adult websites included in its packaged domain lists.
- Blocks URLs that match packaged adult keywords.
- Lets users add their own websites to block or allow.
- Provides safe-search rules for supported search engines.
- Provides Shorts/Reels and category controls where supported by the current settings.
- Offers a block screen, timer lock and long-sentence lock.

**Optional keyword rules**
- URL keywords are checked locally.
- Page-title keywords are checked only when configured by the user.
- Visible, non-editable page text is checked only when the user enables the optional visible-text scope, which is off by default. Form controls and editable content are excluded; each scan is limited to 5,000 text nodes. It may include text a site renders inside signed-in areas, including message-like content. Leave this scope off on pages where you do not want it scanned.

**What this beta does not do**
- It does not include an AI model or perform AI image classification.
- It does not analyze video frames.
- It does not mark unchecked images or videos as safe.
- Remote block-list updates are disabled.
- It is not complete protection and may miss adult content on sites or URLs not covered by its rules.

## Privacy summary

Settings, custom rules, timer state and activity counters are stored in browser extension storage. The extension does not send page content, page addresses, keyword matches, settings or activity records to a PornGuard-operated server. No telemetry, analytics or advertising SDK is configured. The browser still makes ordinary network requests to websites the user chooses to visit.

See store/privacy.html for the detailed publication-draft policy. That page is not final until the eligible release operator supplies verified contact details and completes review.

## Permissions

| Permission | Purpose |
| --- | --- |
| storage | Save settings, rules, timer state and activity counters locally. |
| declarativeNetRequest | Apply packaged and user-configured blocking rules. |
| alarms | Schedule local maintenance tasks. |
| all-sites host access | Apply URL rules and run user-configured title/visible-text keyword rules across websites. |

The model-free beta does not request offscreen.

## Category and language

- Category: Productivity (subject to the store's available categories).
- Language: English.

## Support

General support: https://github.com/khem73/PornGuard-AI/issues

## Publication fields still required

The eligible release operator must provide accurate publisher identity, postal address, support/privacy contact details, privacy-policy hosting URL, and complete the store's data-use and trader/non-trader declarations. Do not submit this draft as-is.
