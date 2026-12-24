# PornGuard AI V037 — Microsoft Edge Add-ons Policy Audit

Branch: release/v037-edge-production-candidate
Source commit: 73924847f0f81373a3c4941302e8a1949f559571
Package: model-free public beta (no NudeNet, no ONNX Runtime, no AI inference)
Policy source: https://learn.microsoft.com/en-us/legal/microsoft-edge/extensions/developer-policies (updated 2026-07-24)
Publishing source: https://learn.microsoft.com/en-us/microsoft-edge/extensions/publish/publish-extension

## A. Adult-content policy

Packaged experience review:

- Popup: neutral UI, shield icon, status text. No explicit images.
- Onboarding: shield icon, "18+" badge, text only. Public build replaces the
  model-backed step with "Public beta: site blocking only". No explicit images.
- Options/settings: neutral UI. No explicit images.
- Dashboard: neutral UI. No explicit images.
- Blocked page: shield, host name, neutral message. No explicit images.
- Notifications: none used.
- Error messages: neutral text.
- Icons: shield with "18+" badge. No explicit imagery.
- Manifest name: "PornGuard AI - Model-Free Public Beta". Description: "Blocks
  listed adult sites and URL keywords. AI image and video detection are not
  included." No explicit content.
- Third-party content: domain lists only (domain names). No images or media.
- Screenshots and promo assets: shield icon and neutral UI only.

Result: no pornographic or sexually explicit imagery, samples, videos or
material is packaged or displayed. The product blocks adult content; it does
not display or distribute it.

Name and wording risk: The name "PornGuard AI" and the "18+" shield icon state
the product purpose plainly. This is honest and matches policy 1.1.2 (accurate
description). It is not an attempt to evade review. The "-Model-Free Public
Beta" suffix and the "Public beta. Site blocking only." tag make the limited
scope clear, as required by 1.1.2 and 2.1.

Unresolved certification risk: Microsoft policy 2.7 prohibits content that a
reasonable person would consider pornographic or sexually explicit, and 2.1
lists pornography among inappropriate content. A content-filtering extension is
not pornography, but the store listing names adult content. Whether the reviewer
accepts a content blocker that names its target category is not guaranteed.
Official clarification route: Partner Center "New Support Request" form at
https://support.microsoft.com/supportrequestform/e7a381be-9c9a-fafb-ed76-262bc93fd9e4
(category: certification, policy, submission or technical help). Do not claim
guaranteed approval.

## B. Product quality

The package is a stable, working model-free product, not an internal
experimental build:

- Reproducible ZIP with byte-identical second build.
- Artifact validator: 39/39 PASS.
- Negative archive cases: 15/15 rejected, 1/1 accepted.
- Chrome and Edge regression suites pass (smoke, status, hardening, keyword,
  content, model-free).
- Edge lifecycle: 22/22 PASS.

Listing states accurately:

- Listed adult-domain blocking: yes.
- URL-keyword blocking: yes.
- Custom rules: yes (verified by tests).
- AI image detection unavailable: yes.
- AI video analysis unavailable: yes.
- Not complete protection: yes.
- No claim of an active AI inference engine: yes (manifest and onboarding).

## C. Single purpose

Core purpose: block listed adult websites and URL keywords in the browser. This
is narrow and consistent across the extension, the listing, the onboarding page
and the block screen. No calculator-style mixing of unrelated functions.

## D. Permissions

Manifest (public build): storage, declarativeNetRequest, alarms. Host:
`<all_urls>`.

- storage: essential. Settings, custom lists, timer lock and lock state are kept
  in chrome.storage.local.
- declarativeNetRequest: essential. All blocking runs through DNR rules; no
  script intercepts requests.
- alarms: used for the timer lock background recovery and periodic rule
  re-application. Remote updates are disabled, so the alarm makes no network
  request. Kept because the timer lock is a user-facing feature and rule repair
  is useful. Removal would drop periodic repair; not done without owner
  approval.
- `<all_urls>`: essential. Adult sites can be on any domain, safe search must
  apply on every search engine, and content scripts must inspect pictures and
  links on whatever page is open. The extension does not read page text, forms,
  passwords or messages.

No permission beyond these is requested. `offscreen` is removed in this build.

## E. Privacy and data

- No telemetry. No analytics. No ads.
- No browsing-data uploads. No server exists.
- No model download. No remote AI inference.
- No remote blocklist update activation.
- No signed remote update activation.
- All settings and lists stay in chrome.storage.local on the device.
- Privacy notice (release/edge-addons/privacy-policy.md) matches this behaviour.
- Statement "everything is local" is supported by the code: remoteSourceUrl()
  returns "", refreshBlocklist() calls disableRemoteUpdates() only, and no fetch
  is made for blocklists.

Result: permissions and privacy are CLEAR for the model-free build.
