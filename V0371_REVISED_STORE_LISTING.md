# PornGuard AI V037.1 — Revised Store Listing (for owner approval)

Status: DRAFT FOR OWNER APPROVAL. Not published.

Baseline package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## 1. Corrections applied (from V0371_STORE_CLAIM_AUDIT.md)

- "501,245 packaged domains" is described as "adult domains from packaged lists", not as 501,245 individually tested websites.
- The Shorts/Reels claim is limited to YouTube, Instagram and Facebook, and states that verification is partial.
- Model-free status is kept prominent.
- AI image detection and AI video analysis are stated as not included.
- No "comprehensive protection" claim is made.
- The product name keeps "Model-Free Public Beta".
- No claim of Microsoft policy approval is made.
- Placeholders for support URL, privacy policy URL and publisher details remain.

## 2. Revised listing copy

### Product name

PornGuard AI - Model-Free Public Beta

### Short description (max 132 characters)

Blocks listed adult domains and URL keywords. AI image and video detection are not included.

### Single purpose

PornGuard AI blocks listed adult websites and URL keywords in the browser. It does one job: it stops requests to known adult domains and addresses that contain adult words. All blocking runs through declarativeNetRequest rules on the device. No data leaves the device.

### Detailed description

PornGuard AI is a content blocker for adult websites and adult words in addresses.

What it does:

1. Blocks 501,245 adult domains from packaged lists, including their subdomains. The browser does the blocking through declarativeNetRequest rules; no script intercepts the request.
2. Blocks a page when its address contains a standalone adult word, for example `reddit.com/r/porn`. A word must stand on its own, so `essex.gov.uk` and `reddit.com/r/pornfree` still open.
3. Lets you add your own sites to block and sites to allow.
4. Adds safe search on Google, Bing and DuckDuckGo.
5. Hides Shorts and Reels feeds on supported sites: YouTube, Instagram and Facebook. Verification on those sites is partial (synthetic DOM fixtures only; live page structure is not tested).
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
- This is not complete protection. It cannot find adult images on a site that is not on a list and has no adult word in its address.
- Lists are packaged and update only with a new extension version.
- Shorts and Reels hiding is limited to supported sites and is verified partially.
- Chrome is not tested. Verified in Microsoft Edge 159 on Windows 11.

## Category

Productivity.

## Language

English.

## Permission justifications

| Permission | Why PornGuard AI needs it |
| --- | --- |
| `storage` | Keep your settings, your own lists, the timer and the long-sentence lock state on your computer. |
| `declarativeNetRequest` | Block adult sites, add safe search and send a blocked page to the block screen. The browser does the blocking, not a script. |
| `alarms` | Run the timer lock in the background, so a lock cannot be skipped by closing a tab. |
| Host permission, all sites (`<all_urls>`) | A picture can be on any site. The block list must work on any adult site, the safe search rule must work on every Google domain, and the content script must look at the pictures and links on the page you open. PornGuard AI does not read page text, forms, passwords or messages. |

## Data use

- Does PornGuard AI collect personal data? No.
- Does it sell or transfer data? No.
- Does it use data for credit or advertising? No.
- Does it send pictures anywhere? No. No AI runs in this build.
- Are pictures stored? No.
- No telemetry, analytics or ads. Nothing is sent to a server.

## Privacy policy

See release/edge-addons/privacy-policy.md and store/privacy.html. Placeholders for support email and contact remain.

## 3. Branding note

The product name "PornGuard AI - Model-Free Public Beta" is retained. The "- Model-Free Public Beta" suffix states that AI image and video detection are unavailable. The name is honest only if the AI-unavailable statements stay prominent in the listing, screenshots, onboarding and store metadata, which they do in the copy above. The owner must decide whether the name remains acceptable for a model-free public beta.

## 4. Placeholders still required from the owner

- Support URL
- Privacy policy URL (public page)
- Publisher name
- Contact email
- Website

## 5. Owner decision required

- Approve or reject the revised wording above.
- Decide whether to add more neutral screenshots (currently 2; up to 6 allowed).
- Provide the missing support URL, privacy policy URL and publisher details.
- Decide whether the "PornGuard AI" name remains acceptable for a model-free public beta.