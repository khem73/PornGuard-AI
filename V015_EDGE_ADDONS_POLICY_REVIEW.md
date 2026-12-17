# v0.15 Microsoft Edge Add-ons Policy Review

Date: 17 December 2026  
Status: documentation only. No submission was made and no store approval is claimed.

Source reviewed: https://learn.microsoft.com/en-us/legal/microsoft-edge/extensions/developer-policies

This review is an engineering checklist against the current PornGuard AI source
tree. It is not legal advice and it is not a submission. Items marked
**STORE POLICY REVIEW REQUIRED** need a final decision before any store upload.

## 1. Product description and single purpose

- PornGuard AI has one narrow purpose: block adult websites, adult URL
  keywords, and, in the full build, blur or hide explicit images and video
  frames on the device.
- The model-free development build is not the full product. It must not be
  described as AI image protection. Its description says that AI image
  detection is off.
- **STORE POLICY REVIEW REQUIRED:** final store wording must not claim accuracy,
  recall, precision or real-world detection coverage from synthetic tests.

## 2. Permissions

Manifest permissions: `storage`, `declarativeNetRequest`, `alarms`, `offscreen`
(full build only). Host permission: `<all_urls>`.

- `storage` is used for settings, site lists, cached verdicts and statistics.
- `declarativeNetRequest` is used for site blocking, safe search and URL
  keyword rules.
- `alarms` is used for rule refresh.
- `offscreen` is used only in the full build to run the local model.
- `host_permissions: <all_urls>` is needed because site blocking and content
  scanning apply to all sites.
- **STORE POLICY REVIEW REQUIRED:** Partner Center permission justifications must
  be written for each permission before submission. The model-free build removes
  `offscreen` and must not request it.

## 3. Remote code

- No remotely hosted code is loaded. All JavaScript ships in the package.
- `build.py check` rejects `eval(`, `new Function(` and `document.write(`.
- Remote blocklist updates are disabled until a signed update mechanism exists.
- **Status:** VERIFIED for the current source tree.

## 4. Privacy policy and data handling

- Settings, lists, cached verdicts and statistics stay in browser local
  storage.
- Pictures and video frames are processed on the device.
- There is no account, analytics, advertising or cloud inference in this build.
- The partner-account features are disabled and marked as needing a service.
- **STORE POLICY REVIEW REQUIRED:** a public privacy policy URL is still
  required if any user data is collected. Even though data stays local, the
  store listing should state that clearly.

## 5. Third-party data sharing

- No user data is sent to a third party in this build.
- The remote blocklist URL is empty and remote fetching is disabled.
- **Status:** VERIFIED for the current source tree.

## 6. Content requirements

- The extension blocks unwanted content. It does not display, host or
  distribute adult content.
- The block page and onboarding pages contain no explicit material.
- **STORE POLICY REVIEW REQUIRED:** Microsoft may still apply content rules to
  the listing, screenshots, keywords and any model or dataset assets. Blocking
  adult content does not automatically satisfy every content policy.

## 7. Adult-content policy section

- The extension is an adult-content blocker, not an adult-content product.
- The mature-content checkbox in the store listing must be answered according
  to Microsoft's definition, not assumed from the product purpose.
- **STORE POLICY REVIEW REQUIRED:** decide whether to mark the listing as mature
  content and document the reason.

## 8. Third-party intellectual property

- NudeNet model weights are not bundled in the model-free development build.
- The full build contains NudeNet weights whose licence and training-data
  rights are UNRESOLVED / BLOCKED / NOT CLEARED FOR PUBLIC REDISTRIBUTION.
- ONNX Runtime Web is MIT licensed and its notice must travel with copies.
- StevenBlack/hosts and oisd data require their upstream credits.
- The Public Suffix List snapshot is MPL-2.0 and its notice must travel with
  the data.
- **STORE POLICY REVIEW REQUIRED:** do not submit the full model-containing
  build until the NudeNet rights question is resolved.

## 9. Non-production build restrictions

- `python build.py dev` creates an unpacked development copy only.
- It makes no ZIP and must not be uploaded to the store.
- Its manifest name says "Model-Free Dev" and its description says AI image
  detection is off.
- **Status:** VERIFIED for the current build generator.

## 10. Store listing and age rating

- Store listing text, screenshots and age rating must match the actual build.
- Permission justifications, privacy policy URL and mature-content answer are
  required during submission.
- **STORE POLICY REVIEW REQUIRED:** final listing copy and screenshots have not
  been reviewed in this session.

## Summary

- VERIFIED: no remote code, no data sharing, development build is not a
  release ZIP.
- STORE POLICY REVIEW REQUIRED: final descriptions, permission
  justifications, privacy policy URL, mature-content answer, content-policy
  treatment and full-build third-party IP.
