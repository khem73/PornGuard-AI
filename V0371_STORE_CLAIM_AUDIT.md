# PornGuard AI V037.1 — Store Claim Audit

Scope: release/edge-addons/listing.md and related store assets.
Baseline package: dist/pornguard-ai-0.14.1-public-beta.zip,
SHA-256 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee.

## 1. Audit method

Each public claim in the listing was checked against:
- extension source and build output
- packaged manifest
- browser and artifact test reports
- store assets in release/edge-addons/

No explicit content was added to listing text or assets.

## 2. Claim-to-evidence matrix

| Claim | Evidence | Result |
|---|---|---|
| Product name "PornGuard AI" | Manifest name after public build: "PornGuard AI - Model-Free Public Beta" | Supported, but branding risk remains because the public package has no AI inference. |
| Short description "Blocks listed adult sites and URL keywords. AI image and video detection are not included." | Manifest description after public build; onboarding public beta step | Supported. |
| "Blocks more than 500,000 known adult sites and their subdomains" | extension/blocklist-meta.json count 501245; rules/adult.json has 501245 domains in 502 rules; SHA-256 e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c | Supported as a packaged domain count. Wording should say "domains", not "sites", and should not imply completeness. |
| "Blocks a page when its address contains a standalone adult word" | content.js keyword logic; browser_keyword_acceptance_test 22/22 PASS | Supported. |
| "Lets you add your own sites to block and sites to allow" | settings UI and custom rules; certification notes | Supported. |
| "Adds safe search on Google, Bing and DuckDuckGo" | content.js and rules; browser tests | Supported. |
| "Hides Shorts and Reels feeds" | content.js SHORTS_PLATFORMS for YouTube, Instagram and Facebook; browser_shorts_acceptance_report.json shows YouTube, Instagram and Facebook checks PASS; platform_verification is PARTIAL for all three platforms | Supported only on YouTube, Instagram and Facebook. Verification is partial, not complete. Wording must name the supported platforms. |
| "Blocks categories: social media, gaming, gambling, dating" | categories.json has at least 4 groups; browser tests | Supported. |
| "Shows a block screen with your own message and quote" | blocked.html and settings; browser tests | Supported. |
| "Has a timer lock and a long-sentence lock" | commitment.js and settings; browser tests | Supported. |
| "No AI image detection. Pictures are not checked or blurred." | PUBLIC_CONFIG sets provider none and MODEL_FREE true; manifest has no offscreen permission; artifact test 39/39 PASS | Supported. |
| "No AI video analysis. Video frames are not checked." | Same evidence as above | Supported. |
| "No model is bundled or downloaded." | Artifact test confirms no model files; build check confirms public profile | Supported. |
| "No remote blocklist updates. Remote updates are disabled." | remoteSourceUrl() returns ""; refreshBlocklist() disables remote updates; privacy policy | Supported. |
| "No signed remote updates. Signed updates are disabled." | Public build and V035/V036 reports | Supported. |
| "No telemetry, analytics or ads. Nothing is sent to a server." | No server endpoint in public build; privacy policy; data usage declaration | Supported. |
| "All data stays on the device." | chrome.storage.local usage; privacy policy | Supported. |
| "This is not complete protection." | Listing known limitations; onboarding public beta step | Supported and required. |
| "Lists are packaged and update only with a new extension version." | Remote updates disabled | Supported. |
| "AI image and video detection are unavailable in this build." | Manifest, onboarding, popup, settings | Supported. |

## 3. Findings

### F1. Shorts and Reels claim is too broad

The current listing says "Hides Shorts and Reels feeds." The code only handles
YouTube, Instagram and Facebook. The acceptance report marks all three platforms
as PARTIAL.

Required change: name the supported platforms and state that verification is
partial.

### F2. "Sites" wording overstates the domain count

The current listing says "Blocks more than 500,000 known adult sites and their
subdomains." The packaged data is a domain list with 501,245 domains. The
word "sites" can imply tested websites rather than domains.

Required change: say "adult domains from packaged lists."

### F3. "PornGuard AI" branding can imply AI detection

The product name contains "AI", but the public package has no AI inference,
model or image detection. The model-free build already uses the name
"PornGuard AI - Model-Free Public Beta" and states the limitation in the
description. The branding is honest only if the limitation stays prominent in
the listing, screenshots, onboarding and store metadata.

Required change: keep "Model-Free Public Beta" in the product name and keep the
AI-unavailable statements in the first screen of the description.

### F4. No "comprehensive protection" claim is present

The listing already says "This is not complete protection" and lists known
limitations. This is acceptable and should remain.

### F5. Placeholders remain

Support URL, privacy policy URL, publisher name, contact email and website are
placeholders. These must be supplied by the owner before submission.

### F6. Screenshots and assets

- edge-logo-300.png and promo-440x280.png are neutral.
- screenshots/01-block-page.png and 02-welcome.png are neutral UI images.
- No explicit content is present.
- Only two screenshots are provided; up to six may be submitted. This is not a
  blocker, but the owner may want more neutral screenshots.

## 4. Revised store copy for owner approval

Use this revised copy if the owner approves. It keeps the product scope clear and
qualifies the two claims above.

### Product name

PornGuard AI - Model-Free Public Beta

### Short description

Blocks listed adult domains and URL keywords. AI image and video detection are not included.

### Full description

PornGuard AI is a content blocker for adult websites and adult words in addresses.

What it does:

1. Blocks more than 500,000 adult domains from packaged lists, including their
   subdomains. The browser does the blocking through declarativeNetRequest rules;
   no script intercepts the request.
2. Blocks a page when its address contains a standalone adult word, for example
   `reddit.com/r/porn`. A word must stand on its own, so `essex.gov.uk` and
   `reddit.com/r/pornfree` still open.
3. Lets you add your own sites to block and sites to allow.
4. Adds safe search on Google, Bing and DuckDuckGo.
5. Hides Shorts and Reels feeds on supported sites: YouTube, Instagram and
   Facebook. Verification on those sites is partial.
6. Blocks categories: social media, gaming, gambling, dating.
7. Shows a block screen with your own message and quote.
8. Has a timer lock and a long-sentence lock.

What it does not do in this build:

- No AI image detection. Pictures are not checked or blurred.
- No AI video analysis. Video frames are not checked.
- No model is bundled or downloaded.
- No remote blocklist updates. Remote updates are disabled.
- No signed remote updates. Signed updates are disabled.
- No telemetry, analytics or ads. Nothing is sent to a server.

Known limitations:

- AI image and video detection are unavailable in this build.
- This is not complete protection. It cannot find adult images on a site that
  is not on a list and has no adult word in its address.
- Lists are packaged and update only with a new extension version.
- Shorts and Reels hiding is limited to supported sites and is verified
  partially.

## 5. Owner decision required

- Approve or reject the revised wording above.
- Decide whether to add more neutral screenshots.
- Provide the missing support URL, privacy policy URL and publisher details.
- Decide whether the "PornGuard AI" name remains acceptable for a model-free
  public beta.