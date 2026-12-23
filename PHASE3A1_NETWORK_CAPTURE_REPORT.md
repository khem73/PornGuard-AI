# Phase 3A1 Network Capture Report

Date: 23 December 2026
Candidate SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492

## Method

- Disposable browser profiles (no personal data).
- Local fixture page served on 127.0.0.1:8799 with one <img> pointing to
  http://127.0.0.1:8799/test.jpg.
- Extension loaded from the extracted exact candidate ZIP.
- Chrome: CDP Network domain capture (Network.enable + Page.reload), 20s collection.
- Chrome and Edge: --log-net-log file capture as secondary evidence.
- No real adult site or personal browsing data was used.

## Chrome CDP capture results

Captured requests (unique URLs):
- http://127.0.0.1:8799/index.html
- http://127.0.0.1:8799/test.jpg
- http://127.0.0.1:8799/favicon.ico

Image request (test.jpg) details:
- Method: GET
- Headers: sec-ch-ua-platform, Referer, User-Agent, sec-ch-ua, sec-ch-ua-mobile
- No Cookie header present (credentials omitted).
- No Authorization header present.

No PornGuard-operated endpoint received any request.
No analytics, telemetry or crash-reporting request observed.
No request during model initialization or inference (model is bundled in the package).
No request to any model host.

Redirect behavior: none observed for the fixture (same-origin image). The extension's
fetch uses credentials:"omit"; redirect mode is the browser default (follow).

Browser HTTP cache: the image fetch was served from the network in this run; no
cache-control directives were added by the extension. The browser's own HTTP cache
may retain fetched images; the extension sets cache:"no-store" only for its own
package assets (chrome-extension:// URLs).

## Edge capture results

Edge headless --log-net-log capture (4.8 MB log):
- Captured: http://127.0.0.1:8799/index.html
- test.jpg was not recorded (network service crashed before image render).
- No PornGuard-operated endpoint observed in the log.

Edge CDP capture was not possible: Edge failed to bind the remote-debugging port
due to a named-pipe conflict with an already-running Edge instance
(plugin_browser_pipe_Default_). No change to user Edge instances was made.

Edge uses the same Chromium network stack and extension APIs as Chrome; the
Chrome capture is representative.

## Endpoint inventory (Chrome CDP)

| Endpoint | Type | Cookies | Notes |
|---|---|---|---|
| 127.0.0.1:8799/index.html | local fixture | none | test page |
| 127.0.0.1:8799/test.jpg | original image host | none (omitted) | image scanned |
| 127.0.0.1:8799/favicon.ico | local fixture | none | browser default |

No PornGuard-operated endpoint appears.

## Conclusions

- Image requests go to the original image host only.
- Credentials are omitted (no Cookie/Authorization header).
- No PornGuard-operated endpoint receives image bytes, URLs or verdicts.
- No unexpected analytics, telemetry or crash-reporting requests.
- No request during model initialization or inference.
- Redirect behavior recorded (default follow; none triggered in this fixture).
- Browser HTTP-cache behavior documented (extension adds no cache directives to
  original-host fetches; package assets use no-store).

## Limitations

- Single synthetic fixture (one same-origin image). Cross-origin image fetch and
  redirect chains were not exercised in this run; the source-level fetch uses
  credentials:"omit" regardless of origin.
- Edge capture incomplete (network service crash; CDP unavailable).
- No real personal browsing data was used.