# PornGuard AI – store text

Copy these lines into the Chrome Web Store and the Edge Add-ons dashboard.

## Name

PornGuard AI – AI Content Blocker

## Short description (max 132 characters)

Blurs porn and soft porn in your browser. The AI model runs on your device, not in the cloud.

## Single purpose

PornGuard AI keeps adult pictures, adult videos and adult websites away from the user. It
does one job: it finds sexual content and it blocks it.

## Detailed description

PornGuard AI is a content blocker for adult material. Two parts do the work.

**1. A list of adult sites.** PornGuard AI blocks more than 500,000 known adult sites, with
all their subdomains. It also blocks a page when the address holds an adult word, for example
`reddit.com/r/porn`. A word must stand alone, so `essex.gov.uk` and
`reddit.com/r/pornfree` still open. You can add your own sites, and you can allow a site
that you trust.

**2. An AI model that reads pictures and video frames.** The model is NudeNet, a small
detection model. It runs inside the extension with WebAssembly. Your pictures never leave
your computer. The browser sends a picture to the model, the model gives a score, and the
extension blurs the picture. Three levels of strictness: low, medium and high.

**What is verified and what is not:** PornGuard AI is verified in Microsoft Edge 159
on Windows 11. Chrome is NOT TESTED. AI precision and recall are NOT MEASURED.
Blur on real social feeds and real video playback are NOT TESTED. PornGuard AI does
not block or blur every adult picture, video or site. It is not universal or complete
content protection.

Soft porn on feeds: Instagram, Reddit and X reuse one picture element for many pictures.
PornGuard AI reads the new address each time, and it also reads video posters and background
pictures, so a new picture is found after a scroll.

Memory: when the model flags a picture or a video, PornGuard AI keeps the address on your
disk. Open the page again and the item is blocked at once, with no scan and no flash.

More tools:

- Safe search on Google, Bing and DuckDuckGo.
- Hide Shorts and Reels feeds.
- Block categories: social media, gaming, gambling, dating.
- Your own message and your own quote on the block screen.
- Timer lock: 15 minutes to 4 hours.
- Long sentence lock: type a sentence before protection can go off.

PornGuard AI sends nothing to a server. It has no account, no analytics and no ads.

## Category

Productivity (or "Wellbeing" if the dashboard offers it).

## Language

English.

## Permission justifications

| Permission | Why PornGuard AI needs it |
| --- | --- |
| `storage` | Keep your settings, your own lists, the timer and the memory of flagged media on your computer. |
| `declarativeNetRequest` | Block adult sites, add safe search and send a blocked page to the block screen. The browser does the blocking, not a script. |
| `alarms` | Run the timer lock in the background, so a lock cannot be skipped by closing a tab. |
| `offscreen` | Run the AI model in a page that stays alive. A service worker is stopped after 30 seconds and cannot hold a model. |
| Host permission, all sites (`<all_urls>`) | A picture can be on any site. The block list must work on any adult site, the safe search rule must work on every Google domain, and the content script must look at the pictures on the page the user opens. PornGuard AI does not read page text, forms, passwords or messages. |

## Data use

- Does PornGuard AI collect personal data? No.
- Does it sell or transfer data? No.
- Does it use data for credit or advertising? No.
- Does it send pictures anywhere? No. All pictures are read on the device.
- Are pictures stored? No. Only the address of a flagged picture is kept, on the device, and only a score. The user can clear it from the popup.

## Privacy policy (for the store field and a public page)

PornGuard AI – privacy

PornGuard AI is a content blocker that runs on your computer.

What PornGuard AI keeps on your computer:

- Your settings and your own lists of sites.
- The timer lock time.
- The addresses of pictures and videos that the model flagged, with a score. This is the
  memory, so the same picture is blocked again without a scan. It never leaves your
  computer. The popup has a **Clear media memory** button.

What PornGuard AI sends to a server: nothing. PornGuard AI has no server. It has no account, no
analytics and no advertising.

Pictures and video frames are read by the AI model inside the extension. They are not
uploaded, stored or copied.

Contact: add your support email before you publish. A ready page is in
`store/privacy.html`; `DEPLOY_FREE.md` shows how to put it on the web for free.
