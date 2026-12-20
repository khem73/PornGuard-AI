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

## Cost and licence

Everything here is free to build and free to run.

| Item | Cost |
| --- | --- |
| The AI model (NudeNet) | Free. It runs on your computer. |
| The code | Free under the AGPL-3.0 licence. See `LICENSE`. |
| The block list | Free. It ships in the package. |
| A web page for the privacy policy | Free. See `DEPLOY_FREE.md`. |
| Microsoft Edge store | Free. |
| Google Chrome store | **5 USD once.** This is the only cost. Google sets the fee. |

The AGPL-3.0 licence means this: you may use, change and share the code. If you
share the extension, you must also share its source code, under the same
licence. This is the free and safe choice for the NudeNet model, which is also
AGPL-3.0. You can publish in the Edge store with no fee at all.

See `ARCHITECTURE.md` for the full design: parts, data flows, AI rules and the
tool list. See `RELEASE_CHECKLIST.md` for the steps to publish in the Chrome
Web Store and the Edge Add-ons store. See `EXTENSION_AI_PLAN.md` for version
1.0, which runs the AI inside the extension with no Python.

## Build for the stores

1. Run `python tools/parity_test.py`. The browser engine must give the same
   verdict as `detector.py` before anything is uploaded.
2. Run `build.bat`. It draws the icons, downloads ONNX Runtime Web, copies the
   model, checks the package and writes `dist/pornguard-ai-<version>.zip`.
3. Upload that zip in the Chrome and Edge developer dashboards.

The version stays below `1.0.0` until a real page blurs in the browser with no
Python running. Set `1.0.0` after that check.

## Run it without Python (version 0.9)

1. Run `build.bat` once. It puts the model and the blocklist in `extension/`.
2. Open `chrome://extensions` or `edge://extensions`. Turn on **Developer
   mode**. Click **Load unpacked**. Choose the `guardian/extension` folder.
   A welcome page opens once, with three facts: it is on, how to allow it in
   private windows, and the privacy promise.
3. Open any page. The extension blocks listed sites and blurs flagged pictures
   and video frames. The AI runs inside the extension. No Python, no server.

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

- **Protection on**: turn blocking on or off.
- **Sensitivity**: `Low` blocks only clear nudity. `High` also blocks swimwear
  and lingerie. `Medium` is the default.
- **Block style**: `Blur` or `Hide`. Hide applies to explicit items only.
  Suggestive items always blur, so you can click to reveal them.
- **Click to reveal soft content**: a blurred suggestive image opens on click.

## How much it blocks

No list can hold every adult site. New sites appear every day. So PornGuard AI
uses four layers, and each layer covers the gaps of the others:

| Layer | Size | Catches |
| --- | --- | --- |
| `blocklist.txt` | 150 curated sites | The big names. These get the block page with the site name. |
| `rules/adult.json` | 501,245 sites | The long tail, from two free lists (StevenBlack and oisd). |
| Adult words | 12 words | A new site with a word in its address, for example `reddit.com/r/porn`. |
| The AI model | every picture and video frame | Soft porn on a site that is not on any list. |

Layer 2 is a **static ruleset**: the rules sit in the package and the browser
compiles them at load. 501,245 domains become 502 rules, so they cost no
runtime work. Chrome allows only 1000 rules with a regex, and only 5000
dynamic rules, so a static ruleset is the only way to carry this many sites.

The adult switch in the popup turns this ruleset on and off too.

To refresh the big list: run `python tools/make_big_list.py`, then
`python build.py check` and `python build.py zip`.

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

## Model licensing

The distributable AI model is NotSoSafety vision nano v0.10-preview, Apache-2.0,
pinned to immutable revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
NudeNet is excluded from all distributable builds. The project remains AGPL-3.0.
