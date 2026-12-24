# Privacy notice — PornGuard user-configured site-blocking beta (no AI)

**Review candidate only. Not a published privacy policy or legal approval.**  
Applies only to the isolated 0.14.2 user-configured-only, no-AI candidate. It does not describe the model-backed PornGuard AI build.

## What this build does

This build has no bundled adult-domain list. It applies only website entries and keyword rules that the user adds or enables in the browser, together with configured safe-search and Shorts/Reels page rules. It has no image or video classifier.

## Page information processed locally

The content script runs on pages covered by its broad `<all_urls>` match after the user accepts the in-extension privacy disclosure. To apply the features the user enabled, it may:

- read the current page URL, hostname, path, query and fragment for URL-keyword matching;
- read `document.title` when the user has configured title-keyword rules;
- examine a bounded set of visible text nodes (up to 5,000 nodes per scan) when the user has configured visible-text keyword rules. Script/style/noscript and form-control elements, editable content, and elements hidden by display/visibility checks are excluded;
- enumerate image and video elements and inspect their media URLs only to count nearby items that this no-AI build did not scan. It does not retrieve those media URLs, read their pixels, capture video frames, or classify media.

These checks take place on the device. The page text and page URL are not sent to the project operator or to a PornGuard-operated service.

## Data stored on the device

The extension uses the browser's `chrome.storage.local` area for:
- user settings, custom website allow/block lists, and custom keyword rules;
- onboarding state and the user's privacy-disclosure acceptance/version;
- local activity and protection counters, rule status, and a numeric page-workload summary.

The page-workload summary contains counts and timing fields, not page URLs, page titles, visible text, image bytes, or video frames. This no-AI build does not create new AI verdict memory. Settings and counters persist in the browser profile until the user clears/resets them or removes the extension. The browser controls removal of the extension's stored data on uninstall.

## Network behavior

This candidate's background code loads packaged resources using extension-local URLs. Remote blocklist updates and signed updates are disabled. The candidate does not fetch page image/video URLs and does not send page content, page URLs, keyword matches, or activity counters to a remote analytics or moderation service.

The browser still makes the ordinary network requests required to load websites the user chooses to visit. Those requests are made by the browser to the sites being visited, not by a PornGuard-operated server.

## Permissions and scope

The extension asks for access to all sites because its user-configured website and keyword rules are intended to work across sites. The content script is configured for all matching pages and frames. This is broad access and should be reviewed against the actual store policy requirements before any submission.

## Important limitation

This is a site and keyword blocking beta only. It does not inspect images or video content and does not provide AI moderation. It should not be described as comprehensive adult-content protection.

## Operator contact and publication

The project operator's legal name, address, privacy contact and request-handling process have not been supplied and independently reviewed in this notice. This file is only an in-package engineering disclosure for reviewer inspection. A separate privacy policy with complete operator details and approved retention commitments is required before public distribution.

Public distribution is not authorized.
