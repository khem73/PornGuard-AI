# PornGuard AI Privacy Policy

**Effective date:** 27 December 2026  
**Applies to:** PornGuard AI for Microsoft Edge, version 0.16.0

## Publisher and contact

PornGuard AI is published by the publisher identified in the official PornGuard AI listing on Microsoft Edge Add-ons. For privacy questions, use the support contact displayed on that listing. Do not send passwords, authentication codes, or unnecessary browsing or page content when contacting support.

## 1. What this extension does

PornGuard AI helps you apply website and keyword rules that you configure. Version 0.16.0 also includes an AI image-classification model and its runtime in the extension package. Supported images and sampled video frames can be processed locally in Microsoft Edge. The model is not a cloud moderation service.

This version does not include a default adult-domain database. Website blocking based on domains depends on the site rules you add and enable. Keyword blocking depends on the keyword rules you configure.

## 2. Information the extension accesses

Protection is off until you read and explicitly accept the privacy disclosure shown during setup. When you accept it and enable protection, the extension may access the following information on pages where it is active:

- **Page address:** the hostname, path, query string, and fragment are checked for website and URL-keyword rules.
- **Page title:** checked when you configure title-keyword rules.
- **Visible page text:** text nodes may be checked when you configure visible-text keyword rules. The scan excludes form controls and editable fields, and is limited to a bounded number of text nodes per pass. Visible text can include text displayed by the website.
- **Images and media:** image elements, image URLs, and supported image bytes may be accessed for classification. For video, the extension samples frames from supported video elements; it does not inspect every frame continuously.
- **Local classification results:** the model's verdict and scores are used to decide whether the extension should apply its configured visual filtering behaviour.

The extension uses this information to apply your configured rules and its local image/video checks. It does not use page information for advertising or cross-site analytics.

## 3. Where processing takes place

The model, ONNX Runtime Web code, and WebAssembly runtime are included in the extension package. AI inference is performed locally on your device. Page-rule matching and visible-text keyword matching are also performed locally.

When an image must be classified, the extension requests the image from its original media URL. That request is made to the website or media host that serves the image, not to a PornGuard server. The request omits browser credentials and the HTTP referrer. The source host may still see the request's IP address, the requested media URL, User-Agent, and other ordinary network metadata, and may process those details under its own privacy policy. Redirects may be followed by the browser.

Video frames are captured from the video displayed in the browser and passed to the packaged local model for classification. Page content, image bytes, video frames, model scores, and verdicts are not uploaded to a PornGuard-operated server.

## 4. Information stored on your device

The extension uses Microsoft Edge's local extension storage for information needed to operate, including:

- Your settings, protection preferences, custom blocked and allowed website entries, and custom keyword rules.
- Your privacy-disclosure acceptance state and related setup/protection state.
- Activity counters such as image scans, flagged images, sampled video frames, and processing failures.
- Page-workload counters and timing information used to show local processing status and performance.
- A local media-verdict memory for flagged media. A record can contain the media URL, verdict, model/provider/version identifiers, scores, selected profile, and timestamp. This memory is capped at 5,000 records. Records older than 30 days are treated as expired and are discarded when the cache is next loaded or accessed and a storage save occurs; this is not guaranteed deletion at the exact 30-day mark.

These records remain in the browser's local extension storage until you clear or reset them, or until the browser removes the extension's data. The extension does not maintain a server-side copy.

## 5. Network requests and third-party disclosure

The reviewed version does not configure a PornGuard-operated telemetry, analytics, advertising, or remote moderation endpoint. Remote blocklist downloads and signed remote updates are disabled. The bundled model and runtime are not downloaded from a remote model service at runtime.

The main extension's external media request is the image retrieval described in Section 3. The original media host receives that request and may process its connection and request metadata. The extension omits cookies/authorization credentials and the referrer for that image fetch. Websites you visit, including search providers, continue to receive the ordinary requests required to load and use those websites under their own privacy terms.

The extension's third-party model and runtime components are packaged locally; they do not receive your page or media data as a hosted service.

## 6. Optional exports and diagnostics

You may choose to export your website lists, settings backup, or a diagnostic report from the extension. These files are generated locally and are not automatically uploaded. Website-list and settings exports can contain the entries and preferences you configured, so protect those files if you save or share them.

The diagnostic report is designed to contain extension version, feature/runtime states, aggregate counters, timing information, and error categories. It is designed not to include page URLs, domains, keywords, page text, image/video content, or matched text. Review any file before you choose to share it with another person.

## 7. Your choices and controls

You can:

- Decline the setup privacy disclosure; protection remains off.
- Turn protection off. Scanning and blocking stop, but previously stored local information remains until you clear it.
- Add, edit, or remove your own blocked/allowed website entries and keyword rules.
- Use **Clear media memory** in the extension popup to clear the flagged-media cache.
- Use the extension's activity controls to reset activity counters.
- Delete exported files from your device when you no longer need them.
- Uninstall the extension. Microsoft Edge manages removal of the extension's local storage as part of uninstalling it.

There is no PornGuard account or cloud dashboard from which the publisher can retrieve your local settings, browsing information, media, or verdict memory. The publisher therefore cannot remotely inspect or erase those local records.

## 8. Changes to this policy

This policy applies to the version identified at the top. If a later version changes what the extension accesses, stores, or transmits, this policy will be updated to describe those changes. The revision date will be changed when the policy is updated.

## 9. Contact

For questions about this policy or the extension's privacy practices, use the support contact shown on the official PornGuard AI Microsoft Edge Add-ons listing. The publisher should keep that contact information current in the listing.

---

This policy describes the behaviour of the version 0.16.0 package reviewed for this release. It does not claim that the extension detects every image, video, or website, and it does not replace the publisher's responsibility to comply with applicable privacy laws and Microsoft Edge Add-ons policies.
