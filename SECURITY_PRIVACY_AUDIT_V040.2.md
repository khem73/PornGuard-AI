# Security and Privacy Audit — V040.2 / 0.15.0 model-free public beta

## Permissions and purpose

| Permission | Justification |
| --- | --- |
| storage | Store settings, custom website and keyword rules, timer state and activity counters locally. |
| declarativeNetRequest | Apply packaged domain, safe-search and user-configured website rules. |
| alarms | Schedule local maintenance tasks. |
| all-sites host access | Apply website rules across pages and run the content script for URL rules and user-configured title/visible-text keyword rules. |

The model-free manifest does not request offscreen.

## Page access and local processing

- The content script runs on pages the user visits.
- The current URL is inspected for packaged website rules and URL-keyword rules.
- The page title is inspected only when title-keyword rules are configured.
- Visible, non-editable page text is inspected only when the user enables the optional visible-text keyword scope, which is off by default. Form controls and editable content are excluded; scans are bounded to 5,000 text nodes.
- Image/video elements may be enumerated. When media checking is enabled, image URL strings can be sent locally to the extension service worker, which returns an unavailable result. The model-free path does not fetch media bytes for classification and does not create AI verdicts.
- The extension does not access browser password-manager data or form-control values. However, when you enable visible-text keyword rules, it processes visible non-editable text rendered in the page. That can include text displayed inside a signed-in website area, such as message-like content, if the site renders it as ordinary page text. Do not enable visible-text rules on pages where you do not want that text scanned.

## Network

- Packaged block lists are included in the extension.
- Remote block-list updates are disabled.
- No page content, page address, keyword match, setting or activity record is transmitted to a PornGuard-operated service.
- Ordinary browser requests to websites the user visits still occur.
- No telemetry, analytics or advertising SDK is configured.

## Storage and lifecycle

Settings, rules, timer state and activity counters are stored in browser extension storage. Legacy media-verdict memory may remain locally after upgrading from a previous model-backed build until the user clears it.

## AI status

No AI model or inference runtime is bundled in this model-free package. Image and video checks return an unavailable state; failures never produce a safe verdict. The beta must not be described as AI image/video protection.

## Remaining publication review

This engineering audit is not an independent privacy review or store approval. The final release operator must supply verified identity and contact details and review the actual Partner Center declarations before submission.
