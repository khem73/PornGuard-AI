# PornGuard AI

An AI content blocker for a Windows computer. It blocks listed porn sites and
blurs flagged explicit or suggestive images and video frames in supported
browsers. It is not universal or complete content protection.

All detection runs on your own computer. No image is sent to the internet.

## Verification status

- **Microsoft Edge 159.0.4402.55 on Windows 11 is the only browser verified.**
- **Chrome is NOT TESTED.**
- **AI precision and recall are NOT MEASURED.** No accuracy claim is made.
- **Blur on real social feeds and real video playback are NOT TESTED.**
- No content blocker finds all adult content. This is not universal or complete
  protection.

## Cost and licence status

The PornGuard AI source code is licensed under AGPL-3.0. See `LICENSE`.
The NudeNet 320n model is a separate artifact. Its exact weight licence and
training-data rights remain **UNRESOLVED**. Public redistribution of any
package containing that model is blocked until written, artifact-specific
permission and qualified legal review are documented.

Do not infer the model's licence from the repository licence, Python package
metadata, or a third-party mirror. The licensing status and frozen model hash
are recorded in `MODEL_PROVENANCE_AND_LICENSING.md`.

| Package profile | Intended use | Redistribution status |
| --- | --- | --- |
| Model-free review candidate | Evaluate site/domain and URL-keyword filtering | Candidate only; remaining data/code licences and release gates still require review |
| Model-backed private test | Owner-controlled testing | Not cleared for redistribution |
| Full-AI public build | Only after exact model approval is documented | Blocked while NudeNet is unresolved |

A model-free package still contains project code, blocklist data and Public
Suffix List material. Excluding NudeNet does not automatically clear every
other component for public distribution. Check the packaged notices and
release-gate reports before sharing it.

See `ARCHITECTURE.md` for the full design: parts, data flows, AI rules and the
tool list. See `RELEASE_CHECKLIST.md` for the steps to publish in the Chrome
Web Store and the Edge Add-ons store. See `EXTENSION_AI_PLAN.md` for version
1.0, which runs the AI inside the extension with no Python.

## Build profiles and release safety

The default `build.bat` creates a **model-free review candidate** and does
not download or package NudeNet.

Run:

```bat
python build.py model-free-candidate
```

This candidate has website/domain and URL-keyword filtering. AI image detection
and video-frame analysis are unavailable. It is not automatically approved
for public distribution or store submission: the remaining component licences,
browser tests, privacy/security reviews and store requirements still apply.

For owner-controlled AI testing only:

```bat
python build.py deps
python build.py check
python build.py private-ai-zip
```

The resulting archive is labelled private-testing-only and must not be shared.

The public full-AI command `python build.py zip` fails closed unless both the
licensing policy and a separate artifact-specific approval record establish
permission for redistribution of the exact model SHA-256. Do not edit the
status to "cleared" without written rights-holder evidence and qualified legal
review.

The version stays below `1.0.0` until a real page blurs in the browser with no
Python running. Set `1.0.0` after that check.

## Run a model-free review candidate

1. Run `python build.py model-free-candidate`.
2. Open `chrome://extensions` or `edge://extensions`. Turn on **Developer
   mode**, click **Load unpacked**, and choose
   `dist/staging/model-free-candidate/extension`.
3. Site/domain and URL-keyword filtering are available. AI image detection and
   video-frame analysis are off. This candidate is for review and testing; it
   is not a public-release approval.

To use the full AI model locally, follow the private-testing commands above.
Do not upload or redistribute the model-backed archive while its licence is
unresolved.

**Memory:** when the AI flags a picture or a video, it keeps the address on
disk. Close the tab, open the same page again, and the item is blocked at once
with no scan. The memory survives a browser restart. The popup shows how many
items it holds, and **Clear media memory** empties it.

**If the browser refuses a rule:** the worker sets plain block rules, so sites
are still blocked. They show a browser error page, not the PornGuard AI page. The
settings page then shows a banner with the browser error and a **Try again**
button. The banner is hidden while the rules work.

**Adult words:** a page is also blocked when its address holds an adult word,
for example `reddit.com/r/porn` or `example.com/nude-pics`. A word must stand
alone, so `essex.gov.uk` and `reddit.com/r/pornfree` still open. Put a site on
the whitelist to let it through.

**Soft porn on Instagram, Reddit and X:** a feed uses one image element for
many pictures. PornGuard AI reads the new address of the element and scans again,
so a picture is not missed after a scroll. It also scans video posters and the
background pictures that X and Reddit use, so a video card is blurred before it
plays.

**New adult sites without a new release:** the worker reads a JSON block list
from a web address every 12 hours and adds it to the packaged list. A failed
download keeps the old list. The address is empty today, so the packaged list
is used alone. `DEPLOY_FREE.md` shows how to publish the file for free and where
to set `REMOTE_BLOCKLIST_URL` in `background.js`.

### Check it in the browser

0. To see the detector with no install, run `python tools/serve_demo.py` and open
   `http://127.0.0.1:8771/demo/live.html`. The page loads the real model and the real
   `rules.js`. Use this server, not `python -m http.server`: on Windows that one sends
   `.mjs` files as plain text, and the browser then refuses them.

1. Click the PornGuard AI icon, then **Open settings**. Every card must show. The
dot must turn green in a few seconds. No red banner must show.
2. Open `https://pornhub.com`. You must see the PornGuard AI block page with the
   site name.
3. Open `https://www.google.com/search?q=test`. The address must change to
   `...&safe=active`.
4. Open a page with a known explicit picture. The picture must blur.
5. Open the same picture in a new tab. It must blur at once, with no scan.
6. Open YouTube Shorts. The Shorts shelf must be hidden.
7. Lock protection for 15 minutes. Try to turn off **Adult content detection**.
   It must stay on.
8. Open `https://www.reddit.com/r/nsfw`. You must see the PornGuard AI block page.
9. Open `https://www.essex.gov.uk/`. It must open. No adult word match.
10. Scroll Instagram or X for 20 seconds. New pictures must blur as they come.

## Settings

Click the PornGuard AI icon, then **Open settings**. The settings page has these
cards:

| Card | What it does |
| --- | --- |
| Adult content detection | Blur or hide nudity and soft porn with the local AI. |
| How strict it is | Sensitivity, block style and click to reveal. |
| Block Shorts / Reels | Hide short video feeds on YouTube, Instagram and Facebook. |
| Adult Website Blocking | Block known adult sites and check the pictures on a new site. |
| Safe Search Enforcement | Add the safe search parameter on Google, Bing and DuckDuckGo. |
| Incognito Mode Support | Shows if the browser allows PornGuard AI in private windows. |
| Custom Redirect URL | Send a blocked page to your own link. |
| Custom Block Message | Put your own words on the block page. |
| Motivational Quotes | Show a quote on the block page. |
| Timer Based Protection | Lock all settings for 15 minutes to 4 hours. |
| Long Sentence Protection | Ask for a typed sentence before protection goes off. |
| Block categories | Social media, gaming, gambling and dating. |
| Blocklist & whitelist | Your own blocked and allowed sites. |

Uninstall Notification, Email Partner Protection and the Extended Features
block need a partner account on a server or the desktop app. This build does
not have them, and the page says so.

Blocked pages open `blocked.html` inside the extension. It shows the site, your
message and a quote. A custom redirect URL replaces it when you set one.

`server.py`, `supervise.py` and `proxy.py` are the older desktop mode. The
extension no longer needs them.

## What works today (version 0.1)

| Part | What it does |
| --- | --- |
| `server.py` | Local AI detector. Reads an image or video frame and returns `explicit`, `suggestive` or `safe`. |
| `supervise.py` | Watchdog. Starts the detector and restarts it if it stops. |
| `install.bat` | Makes the watchdog start at every Windows logon. `uninstall.bat` removes it. |
| `extension/` | Chrome / Edge extension. Blocks listed sites and blurs flagged images and videos on any page, including Instagram, Reddit and X. |
| `blocklist.txt` | 150 curated porn domains. These get the block page with the site name. Add your own lines. |
| `rules/adult.json` | About 500,000 more adult domains, from two free lists, as a static network ruleset. Made by `tools/make_big_list.py`. |
| `proxy.py` | Optional. Blocks the same domains for every app that uses the Windows proxy. |

## Start the desktop mode (optional)

The extension does not need this. Use it only for the demo page or for the
whole-device blocking that comes later.

1. Install Python 3.10 or newer.
2. Double-click `run.bat`. The first run installs packages and downloads the
   model (about 10 MB). Wait for `listening : http://127.0.0.1:8765`.
3. Open Chrome or Edge. Go to `chrome://extensions` (or `edge://extensions`).
4. Turn on **Developer mode**. Click **Load unpacked**. Choose the
   `guardian/extension` folder.
5. Open `http://127.0.0.1:8765/demo/`. The right image must blur.

The desktop detector answers the demo page on `127.0.0.1:8765`. Keep `run.bat`
open while you use it, or use the next section to make it run always.

## Make the desktop mode run always

To start the desktop detector at every Windows logon:

1. Double-click `install.bat` once.
2. Wait for `Detector is ready`. No window stays open, because the watchdog
   runs in the background.
3. Log out and log in again to prove it starts by itself.

The watchdog restarts the detector when it crashes. It writes to
`logs/guardian.log`. This needs no administrator rights.

To stop it and remove the auto-start, double-click `uninstall.bat`.

## Settings

Click the PornGuard AI icon in the toolbar:

- **Protection on**: turn website and URL-keyword filtering on or off.
- **Sensitivity**, **Block style** and **Click to reveal**: these are AI-media
  controls. They apply only when a model-backed AI build is available; they do
  not add image or video detection to the model-free candidate.

## How the filtering layers work

PornGuard AI uses website/domain rules and URL-keyword rules in the model-free
review candidate. A separate model-backed testing profile also has an AI media
pipeline, but that model is not cleared for public redistribution.

| Layer | Reported contents | Scope |
| --- | --- | --- |
| Curated block list | `blocklist.txt` | Explicitly listed domains |
| Adult-domain rules | `rules/adult.json` | Domains from the recorded upstream lists |
| URL keywords | Browser rule set | Supported address patterns |
| AI media detection | Full-AI testing profile only | Not included in the model-free candidate; accuracy is NOT MEASURED |

The packaged domain rules are a **static ruleset**: the browser compiles them
at load. The current inventory records 501,245 domains represented by 502
rules. Browser rule limits and behaviour must be tested on each target browser.

Do not interpret the AI row as a promise to scan every image or every video
frame. The current model evaluation does not establish precision or recall,
and Shorts/Reels support remains partial. The model-free candidate does not
perform AI image or video analysis.

The website/domain filtering switch in the popup controls the packaged rules.

To refresh the big list: run `python tools/make_big_list.py`, then
run the relevant profile's tests. `python build.py check` validates the
model-backed local testing tree only; it is not redistribution approval.

## Add sites to the blocklist

Open `blocklist.txt`, add one domain per line. This file gives the block page
with the site name, so put your own sites here. Then reload the extension. A
domain also blocks all its subdomains.

## Block every app, not only the browser (optional)

1. Double-click `proxy.bat`.
2. Open Windows **Settings > Network & internet > Proxy**.
3. Set the manual proxy to `127.0.0.1`, port `8080`.

Now apps that use the Windows proxy cannot open blocked domains. The proxy
reads only the site name, not the page content, so it cannot scan images.
Turn the proxy off in Windows Settings when you stop `proxy.bat`.

## How the detection works

- The model is NudeNet (ONNX, 320 px). It finds body parts and labels them
  exposed or covered.
- `explicit` means an exposed class is above the threshold.
- `suggestive` means covered breast and covered genitalia together, or a large
  area of bare skin. This catches swimwear, lingerie and soft porn.
- A video is checked every 2.5 seconds. The first explicit frame pauses and
  blurs the video.
- Results are cached, so a repeated image costs no CPU.

## Limits you must know

- **Only Microsoft Edge 159 on Windows 11 is verified.** Chrome is NOT TESTED.
  Firefox and Safari need a port of the extension.
- **AI precision and recall are NOT MEASURED.** Real social-feed blur and real
  video playback are NOT TESTED. This is not universal or complete protection.
- **The detector must run.** If the detector is stopped, images are not
  scanned. Site blocking still works from the last saved list. The watchdog
  from `install.bat` restarts a stopped detector within about one minute.
- **The auto-start is for this Windows user only.** It runs after logon. It
  does not cover the lock screen, other users, or a phone.
- **Cross-origin video frames** cannot be read from some sites. Those videos
  fall back to site blocking only.
- **No account, no cloud, no phone app yet.** This is a desktop prototype.
- **A determined user can disable it.** The extension can be turned off and the
  proxy can be bypassed. Real enforcement needs an admin lock and a service
  that the user cannot stop.

## Next steps

1. Build one `.exe` file with PyInstaller, so the user does not install Python.
2. Install the detector as a Windows service that starts at boot, before any
   logon. This needs administrator rights.
3. Add a password lock on the extension settings.
4. Add a DNS filter, so phones and other devices on the same Wi-Fi are covered.
5. Train or fine-tune a model on social media images. NudeNet misses some
   suggestive poses and drawn content.
