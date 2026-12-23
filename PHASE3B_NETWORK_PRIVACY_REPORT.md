# Phase 3B Network Privacy Report

Date: 23 December 2026
New candidate SHA-256: ae52f6b2ace0e210c78c869cce9428ccc4aeaa07450a787046f309bfafbd8c7f

## Before vs after

Before Phase 3B: image fetch used credentials:"omit" but the browser sent a Referer
header containing the page URL to the original image host.

After Phase 3B: image fetch uses credentials:"omit", referrerPolicy:"no-referrer",
cache:"no-store". No Referer header is sent. No cookies or authorization headers
are sent.

## What the original image host can observe
- Request IP
- Requested image URL
- User-Agent and other browser-generated headers
- It cannot observe the page URL (Referer suppressed).
- It cannot observe cookies or authorization (credentials omitted).

## Verification method
Static source review of extension/background.js fetch calls. Chrome CDP capture from
Phase 3A.1 established the baseline Referer presence. The mitigation is the
smallest safe change: adding referrerPolicy without changing redirect mode or
classification behavior.

## Redirect behavior
Redirects are still followed (browser default). Credentials remain omitted on every
hop. Referer remains suppressed.

## No PornGuard endpoint
No request is made to any PornGuard-operated endpoint. Image bytes, URLs, scores
and verdicts are not transmitted to PornGuard. Model and runtime are bundled.