# Data usage declaration — PornGuard AI 0.15.0 model-free beta

**Status: draft for review; not a completed store declaration.**

This build does not include AI image or video classification.

## Local processing

- Page URL components are processed locally for packaged site rules and URL-keyword rules.
- Page titles are processed locally only when the user configures title-keyword rules.
- Visible, non-editable page text is processed locally only when the user enables the optional visible-text keyword scope, which is off by default. Form controls and editable content are excluded; each scan is bounded to 5,000 text nodes. This can include text displayed in signed-in website areas (for example, message-like content) when the site renders it as ordinary visible page text. Users should not enable this scope on pages where they do not want such text scanned.
- Image and video elements may be enumerated. Image URL strings may be passed locally to the extension service worker to return an unavailable result; media bytes are not fetched for classification.
- Settings, custom rules, timer state and activity counters are stored in browser extension storage. Legacy media-verdict memory from an earlier model-backed version may remain after an upgrade until cleared.

## Transmission and sharing

- Page content, page addresses, keyword matches, settings and activity records are not transmitted to a PornGuard-operated service.
- No telemetry, analytics or advertising SDK is configured.
- Remote block-list updates are disabled.
- Normal browser requests to websites selected by the user still occur; those websites receive ordinary request information.

**Store-form caution:** distinguish local on-device processing from data transmitted to the developer. Do not answer “no data is processed” or claim that the extension never reads page text. Complete the actual Partner Center declarations only after the eligible release operator reviews the live form and the final package.
