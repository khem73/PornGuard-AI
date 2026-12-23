# Privacy Policy — PornGuard AI (Model-Backed Candidate)

Draft for review. Owner-supplied fields are marked [OWNER].

## 1. Scope

This policy applies to the model-backed build of PornGuard AI (browser extension,
Manifest V3). It does not apply to the model-free beta.

## 2. What the extension accesses

- Web page content: images, video frames, URLs, hostnames, page structure and
  (where used) page title, to find media to classify and apply blocking rules.
- User settings, allowlists, keywords and blocklists.
- Locally stored verdict memory, activity counters and diagnostics.

## 3. What is processed locally

- Image classification runs on your device using an on-device ONNX model.
- No image bytes are sent to PornGuard AI servers.
- Scores and verdicts are computed locally in the browser.

## 4. Requests to original image hosts

- To classify an image, the extension fetches the image from its original URL
  using a request with credentials omitted (no cookies, no authorization
  headers).
- These requests go to the website that hosts the image, not to PornGuard AI.
- Redirects are followed by the browser. No PornGuard server participates.

## 5. What is retained locally

- Verdict memory: URL, scores, verdict and timestamp, up to 5000 entries,
  retained for 30 days, in browser local storage.
- Activity counters and scan statistics until you reset them.
- Settings, allowlists and keywords until you change them.
- The AI model in browser IndexedDB storage until you clear it.
- Onboarding and diagnostic state until cleared.

## 6. What is never sent to the project operator

- Image bytes, video frames, URLs of classified media, scores, verdicts, page
  content, browsing history and personal data are not sent to the project
  operator.
- Remote blocklist updates are disabled by default.

## 7. Third-party components

- NotSoSafety Vision Nano model (Apache-2.0), bundled locally.
- ONNX Runtime Web (MIT).
- Public Suffix List (MPL-2.0).
- StevenBlack/hosts and other blocklist sources (MIT / CC BY 4.0 / GPL-3.0 as listed).
- See THIRD_PARTY_NOTICES.md in the package.

## 8. User controls

- Enable/disable protection.
- Clear verdict memory.
- Reset activity and statistics.
- Clear the stored model.
- Edit or remove allowlists, keywords and custom rules.
- Uninstall, which removes extension storage.

## 9. Contact and deletion requests

Operator identity and contact details: [OWNER to supply].
To request privacy information or deletion, contact: [OWNER to supply].

This draft is not a legal opinion. Public distribution remains unauthorized.