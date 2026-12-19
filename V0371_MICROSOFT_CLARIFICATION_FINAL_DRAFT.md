# PornGuard AI — Microsoft Edge Add-ons Policy Clarification Request (Final Draft)

Status: DRAFT FOR OWNER REVIEW. Not submitted.

Owner action: review, edit and submit through the Microsoft Partner Center support form.
Do not state that Microsoft has approved the extension. Do not publish or submit the extension until a response is received and reviewed.

## How to use this draft

1. Review and edit.
2. Submit through the Microsoft Partner Center support form or the official support route listed in `V037_EDGE_ADDONS_POLICY_AUDIT.md`.
3. Do not claim Microsoft approval at any point.
4. Do not publish or submit the extension until the response is received and reviewed.

## Draft request

Subject: Policy clarification for a content-blocking extension named PornGuard AI

Hello Microsoft Edge Add-ons support team,

I am preparing a browser extension for submission to the Microsoft Edge Add-ons store and would like clarification on whether its purpose and presentation are acceptable under current Edge Add-ons policies.

Product name: PornGuard AI - Model-Free Public Beta
Extension version: 0.14.1
Platform: Microsoft Edge on Windows
Source repository: khem73/PornGuard-AI
Branch: release/v037.1-final-submission-clearance

### Product purpose

PornGuard AI is a content blocker. Its purpose is to reduce access to adult websites and adult words in web addresses. It is intended for users who want a local browser filter for themselves or for a shared device. It is a model-free public beta: it performs no AI inference.

### What the extension does

- Blocks 501,245 adult domains from packaged lists, including their subdomains.
- Blocks a page when its address contains a standalone adult word.
- Allows custom block and allow rules.
- Adds safe search on Google, Bing and DuckDuckGo.
- Hides Shorts and Reels feeds on supported sites: YouTube, Instagram and Facebook. Verification on those sites is partial (synthetic DOM fixtures only; live page structure is not tested).
- Blocks optional categories: social media, gaming, gambling and dating.
- Shows a local block page.
- Provides a timer lock and a long-sentence lock.
- Keeps all settings and lists on the device.

### What the model-free public version does not do

- It does not include AI image detection.
- It does not include AI video analysis.
- It does not bundle or download a model.
- It does not upload pictures, video frames or browsing data.
- It does not use remote code.
- It does not update blocklists over the network.
- It does not claim complete protection.

### Content and safety of the packaged experience

The package contains no pornographic or sexually explicit imagery, video, audio or sample. The user interface uses neutral text, a shield icon and an "18+" badge. The blocked page shows the blocked host name and a neutral message. The store listing states the limitations of the product. No explicit content is used in screenshots or promotional assets.

### Policy questions

1. Is a content-blocking extension that names adult content as its target category acceptable under the current Edge Add-ons developer policies, including sections on inappropriate content, accurate description and certification?
2. Is the product name "PornGuard AI - Model-Free Public Beta" acceptable when the public package does not perform AI inference? The name and listing state that AI image and video detection are unavailable.
3. Is the "18+" badge on the shield icon acceptable, or should it be removed or changed?
4. Are the search terms "content blocker, adult blocker, porn blocker, site blocker, keyword blocker, family safety, web filter" acceptable?
5. Are there any additional metadata, disclosure or screenshot requirements for an extension whose stated purpose is to block adult content?
6. If any wording or branding change is required, please identify the specific policy section and the required change.

### Evidence available on request

- Reproducible package hash:
  6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Artifact validation result: 39 PASS, 0 FAIL.
- Negative archive cases: 16 PASS, 0 FAIL.
- Policy audit: V037_EDGE_ADDONS_POLICY_AUDIT.md.
- Store submission pack: release/edge-addons/.
- Screenshots: release/edge-addons/screenshots/01-block-page.png and 02-welcome.png. They contain neutral UI only.

Thank you for your guidance. I will not submit the extension until I receive a response and can apply any required changes.