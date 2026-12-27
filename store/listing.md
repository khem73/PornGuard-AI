# PornGuard AI — current store listing draft

<badge>DRAFT — NOT FOR SUBMISSION</badge>

Date: 27 December 2026
Candidate: 0.16.0 model-backed review candidate
Product scope: see extension/PRODUCT_SCOPE.md

This file supersedes older listing copy in this repository. The current package
does **not** include a bundled default adult-domain database. The package is a
private review candidate, not authorized for public distribution. Do not paste
this draft into a store listing or submit the candidate ZIP.

## Product name

PornGuard AI

## Short description

On-device AI checks for supported media, with website and keyword rules you configure.

## Single purpose

Provide user-controlled browsing content filtering through user-configured
website and keyword rules, together with local AI checks for supported images
and sampled video frames when the model runtime is available.

## Detailed description

PornGuard AI is a Chromium browser extension with configurable website and
keyword filtering, supported Shorts/Reels controls, and an on-device AI media
checking feature.

### Website and keyword rules

- There is no preloaded default adult-domain database in this candidate.
- Website blocking applies to sites the user adds to their own block list.
- Trusted exceptions and keyword rules are configured by the user.
- A fresh installation does not automatically know or block a catalogue of
  sites. Do not describe this feature as comprehensive or automatic coverage
  of all adult websites.

### Local AI media checks

- The package includes the pinned NotSoSafety Vision Nano v0.10-preview model
  and ONNX Runtime Web.
- Supported images and sampled video frames may be checked locally when the
  model runtime is available and required privacy consent has been accepted.
- The project has not established real-world precision, recall, false-positive
  rate or false-negative rate. No accuracy percentage is claimed.
- Supported capture behaviour is not universal across every site, frame,
  video player or browser state.

To retrieve an image for local classification, the extension requests it from
its original media host with browser credentials omitted and a no-referrer
policy. The original host still receives that request and may observe normal
request metadata, including the requesting IP address and requested media URL.
The image is processed locally; this is not a claim of zero network activity.

### Other controls

The extension includes user-facing settings for Shorts/Reels, protection
profiles, timer/commitment controls, activity counters and local diagnostics.
Availability and effectiveness depend on the actual browser, site structure,
settings and runtime state. Live site compatibility should not be assumed from
synthetic browser fixtures alone.

## Important limitations

- No bundled default adult-domain database.
- No claim of comprehensive website coverage.
- Real-world AI detection accuracy and false-positive/false-negative rates
  have not been established.
- Not every image, video frame or page structure is guaranteed to be checked.
- Original media hosts receive image-fetch requests and may observe normal
  network metadata.
- Public distribution authorization remains false.

## Store submission fields — owner must complete after review

- Publisher/developer identity: owner to provide and verify.
- Support contact: owner to provide and verify.
- Public privacy-policy URL: owner to publish and approve after privacy review.
- Data-use declarations: must be reconciled with the exact package and current
  store forms by the authorized publisher.
- Screenshots and listing claims: must match the exact final authorized ZIP.

## Status

This is a truthful working draft for scope review only. It is not a completed
store submission packet, a privacy-policy approval, or permission to publish.
