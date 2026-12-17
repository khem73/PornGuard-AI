# PornGuard AI v0.15 internal demo guide

Date: 17 December 2026

This guide helps a beginner developer install and test the model-free
development build of PornGuard AI in Microsoft Edge. It uses harmless
synthetic fixtures only. Do not visit adult websites or view explicit
material during testing.

## 0. What this build is

- Branch: `v015-model-independent`
- Code HEAD: `bad04e06a8680391c1a52da175a4d6434391fafa`
- Build type: unpacked model-free development copy
- AI image detection: unavailable
- AI video detection: unavailable
- Site blocking and URL keyword blocking: available
- Remote blocklist updates: disabled
- Use: internal testing only. Not a store package.

## A. Prerequisites

### Required software

- Microsoft Edge 159.0.4402.55 on Windows 11 (the only browser verified).
- Python 3.12.10.
- Bun 1.4.2 (only needed for the optional test commands).
- Git (optional, for checking repository state).

### Repository location

`C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian`

### Commands to generate the model-free build

Open a terminal in the repository folder and run:

```
cd C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian
python build.py dev
```

The build writes its output to:

`dev/model-free/`

The extension files are in:

`dev/model-free/extension/`

A short readme is also created at:

`dev/model-free/README_DEV.md`

Optional verification commands:

```
python tools/model_free_build_test.py
python build.py check
```

`python build.py check` checks the full production package, not the model-free
copy. Do not run `python build.py zip` or `python build.py all` for this demo.

## B. Microsoft Edge installation

1. Generate the build if you have not done so:

   ```
   python build.py dev
   ```

2. Open Microsoft Edge.

3. Type `edge://extensions` in the address bar and press Enter.

4. Turn on **Developer mode**. The toggle is on the left side of the page.

5. Click **Load unpacked**.

6. Choose this folder:

   `C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian/dev/model-free/extension`

7. Check that the extension list shows `PornGuard AI - Model-Free Dev`,
   version `0.14.1`.

8. Click the extensions icon in the toolbar and pin `PornGuard AI - Model-Free Dev`
   if you want quick access to the popup.

9. Open the popup once. It should show a red status dot and say that AI image
   detection is unavailable.

To remove the extension later, click **Remove** on the extension card in
`edge://extensions`. This does not change the repository.

## C. Testing checklist

Use harmless synthetic fixtures only. The tests below do not need adult
websites or explicit images.

### 1. Extension installation

- Action: Load the unpacked folder as described in section B.
- Expected: The extension appears with the name `PornGuard AI - Model-Free Dev`
  and version `0.14.1`. No error badge appears on its card.
- Success: The card shows no errors and the popup opens.
- Failure: A "Manifest file is missing or unreadable" message, a red error
  badge, or a failed load.

### 2. Domain blocking with a controlled test domain

- Action: Open the extension options page. On the **Blocklist** tab, type
  `example.com` in the input and click **Block More +**. Open a new tab at
  `https://example.com`.
- Expected: The browser redirects to the PornGuard block page. The page names
  the site.
- Success: You see the block screen instead of the example.com page.
- Failure: `example.com` loads normally, or an unrelated browser error page
  appears without the PornGuard block screen.

Cleanup: on the **Blocklist** tab, click the trash icon next to `example.com`.

### 3. Domain allowlisting

- Action: On the **Blocklist** tab, type `example.com` and click **Block More +**.
  Then switch to the **Whitelist** tab, type `example.com` and click **Allow More +**.
  Open a new tab at `https://example.com`.
- Expected: The allow rule has higher priority, so the site is not blocked.
  The page loads (or shows a normal network result), but not the PornGuard
  block screen.
- Success: No PornGuard block screen appears.
- Failure: The PornGuard block screen appears even though the domain is in the Whitelist.

Cleanup: remove `example.com` from both the Blocklist and Whitelist tabs (click
  the trash icon).

### 4. Keyword matching in a URL

- Action: With no custom lists set, open a new tab at
  `https://example.com/porn/`.
- Expected: The address contains the whole word `porn`, so the page is blocked
  and the block screen appears.
- Success: You see the PornGuard block screen.
- Failure: The page loads normally.

Control test: open `https://example.com/page/`. Expected: no block screen.

Case test: open `https://example.com/PORN/`. Expected: blocked, because
matching is case-insensitive.

Percent-encoding test: open `https://example.com/%70orn/`. Expected: not
blocked by the keyword rule, because the browser rule does not decode percent
encoding. (The JavaScript `urlSignal` helper does decode, but the browser
rule does not.)

### 5. Harmless text that should not trigger blocking

- Action: Open `https://example.com/essex/`, `https://example.com/sussex/`,
  `https://example.com/pornfree/`, and `https://example.com/pornography/`.
- Expected: None of these addresses is blocked. The words `essex`, `sussex`,
  `pornfree` and `pornography` do not contain `porn` as a whole token.
- Success: All four pages load normally.
- Failure: Any of them shows the PornGuard block screen.

### 6. Protection enable and disable

- Action: Open the popup. Turn protection off. Open `https://example.com/porn/`.
  Then turn protection on again and reopen the same address.
- Expected: While off, no block screen appears and the popup says protection is
  off. While on, the block screen appears again.
- Success: The status and the blocking behaviour change with the toggle.
- Failure: The toggle does not change the status, or blocking stays the same.

### 7. Popup status

- Action: Open the popup on any normal page.
- Expected: A red status dot and text that says AI image detection is
  unavailable in this build, and that site and keyword filtering still work.
- Success: The red dot and the unavailable message are visible.
- Failure: A green dot, a "protected" message that claims pictures are checked,
  or an error.

### 8. Options page

- Action: Open the options page from the popup or from `edge://extensions`.
- Expected: The page shows that AI image detection is unavailable in this
  build, and that site and keyword filtering still work. The adult detection
  card does not claim that pictures are checked.
- Success: The unavailable message is visible and clear.
- Failure: The page claims AI image detection works, or shows an error.

### 9. Model-free warning

- Action: Open the onboarding page directly at
  `chrome-extension://<extension-id>/onboarding.html`. Replace
  `<extension-id>` with the ID shown on the extension card.
- Expected: The page says this is a development build with site blocking only.
  It says AI image detection and video analysis are unavailable. It does not
  claim that pictures are checked or marked safe.
- Success: The development-build wording is visible.
- Failure: The page claims pictures are checked on your computer.

### 10. AI-unavailable status

- Action: Open the service worker console (see section F) and run:

  ```
  chrome.runtime.sendMessage({ type: "engineStatus" }, console.log);
  ```

- Expected: The result shows `modelFree: true`, `provider: "none"`,
  `ready: false`, and `unavailable: "model-not-bundled"`.
- Success: All four fields match.
- Failure: `ready` is true, or a verdict or model name is returned.

Also run:

```
chrome.runtime.sendMessage({ type: "warmUp" }, console.log);
chrome.runtime.sendMessage({ type: "classify", url: "https://example.test/a.jpg" }, console.log);
```

Expected: both return an `ai-unavailable` error and `modelFree: true`. Neither
returns a `verdict`.

### 11. Extension restart and recovery

- Action: In `edge://extensions`, turn the extension off, then on again.
  Reload a test page such as `https://example.com/porn/`.
- Expected: After re-enabling, protection works again. The popup shows the
  unavailable AI message and a working toggle.
- Success: Blocking returns and the popup status is correct.
- Failure: The extension stays off, the popup is blank, or blocking does not
  return.

Browser restart test: close Edge fully, reopen it, and check that the
extension is still loaded and the popup status is correct.

## D. Expected behaviour summary

For every test above:

- Action: the step you perform.
- Expected: the behaviour described.
- Success: the result that confirms the feature works.
- Failure: the result that shows a problem.

If a test fails, do not change code to hide the failure. Record the error and
follow section F.

## E. Known limitations

- AI image detection is unavailable in this build. No picture is checked,
  blurred or hidden.
- Video AI detection is unavailable. Video frames are not analysed.
- This build is not equal to the full AI product. It cannot find adult
  images on an unlisted site that has no adult domain or URL keyword.
- Real-world detection accuracy has not been established. No accuracy,
  precision or recall measurement exists.
- Remote blocklist updates remain disabled. Stored update URLs are ignored.
- The build is for internal testing only. It must not be called an approved
  store package and must not be uploaded.
- Browser testing was done in Edge only. Chrome and Firefox were not tested.
- The pinned Public Suffix List is a snapshot and can become stale.
- NudeNet model rights remain unresolved. No model weights are included.

## F. Troubleshooting

### Reload the extension

1. Open `edge://extensions`.
2. Find `PornGuard AI - Model-Free Dev`.
3. Click the reload icon (circular arrow) on its card.
4. Test again.

If reload does not help, remove the extension and load the unpacked folder
again.

### Inspect extension errors

1. Open `edge://extensions`.
2. Turn on Developer mode.
3. On the extension card, click **Errors** if it is shown.
4. Read the message and note the file name and line number.

### Inspect the service worker console

1. Open `edge://extensions`.
2. Turn on Developer mode.
3. On the extension card, click **service worker**.
4. A DevTools window opens. Use the Console tab.
5. Run diagnostic commands such as:

   ```
   chrome.storage.local.get(null, (data) => console.log(JSON.stringify(data, null, 2)));
   ```

   This prints settings and rule counts. It may include your settings, so
   review it before sharing.

### Inspect browser console errors

1. Open the page where the problem happens.
2. Press F12 to open DevTools.
3. Open the Console tab.
4. Look for red error messages that mention `content.js`, `background.js`,
   or the extension ID.

### Locate relevant logs

This extension does not write log files to disk. Diagnostics come from:

- The service worker console.
- The browser DevTools console.
- The Errors list on the extension card.
- The popup and options page status text.
- The block page URL, which includes the blocked address as `?u=`.

### Collect useful diagnostics without sharing private browsing information

Share these items when reporting a problem:

- Extension name and version: `PornGuard AI - Model-Free Dev`, `0.14.1`.
- Browser name and version (from `edge://version`).
- Operating system version.
- The exact test URL you used (use synthetic URLs such as
  `https://example.com/porn/`, not real browsing history).
- The error message and the file and line number.
- The rule count and rule mode from storage, if relevant.
- Whether protection was on or off at the time.

Do not share:

- Your real browsing history or personal site lists.
- Screenshots that show private addresses.
- The full output of `chrome.storage.local.get(null, ...)` without reviewing
  it first.

## Privacy verification

### What the model-free extension processes locally

- Settings, allow list, custom block list, and protection toggle in
  `chrome.storage.local`.
- Packaged files such as `blocklist.txt`, `blocklist-meta.json`,
  `categories.json`, `rules/adult.json`, `psl_data.js`, and `keywords.js`.
- Domain normalization and matching in `extension/domains.js`.
- URL keyword matching by the browser's declarative net request engine.
- Page content script state such as scan marks and counters, kept in memory
  on the page. No page content is sent anywhere.

### Network requests

The model-free build makes no network request for its own features:

- AI image classification returns `ai-unavailable` before any image fetch.
- Remote blocklist updates are disabled. A stored update URL is ignored and
  stale success status is cleared.
- No analytics, telemetry, external scripts, WebSocket, EventSource, or
  sendBeacon usage was found in the code.
- Packaged resources are loaded from the extension package, not from a server.

The browser still loads the web pages you visit in the normal way. Those
requests are made by the browser and the website, not by PornGuard AI's own
code. If you store a remote blocklist URL, it is ignored and no fetch is made.

This statement applies to the model-free development build. The full product
fetches an image from its original host for on-device AI analysis. That does
not happen in this build.

## Final handover

### Exact build command

```
python build.py dev
```

Run from the repository root. Default output folder: `dev/model-free`.

### Exact generated directory

`C:/Users/atnkh/.config/freebuff-desktop/local-projects/2fd8040e-954e-490d-9e28-c12da5c22d97/guardian/dev/model-free`

Load this subfolder in Edge:

`dev/model-free/extension`

### Edge installation instructions

See section B.

### Internal testing checklist

See section C.

### Known limitations

See section E.

### Troubleshooting steps

See section F.

### Final Git state

- Branch: `v015-model-independent`
- HEAD: `bad04e06a8680391c1a52da175a4d6434391fafa`
- Working tree: clean before this guide was added.

### Confirmation that v0.14.1 is unchanged

- Annotated tag `v0.14.1`: `cfe914774cfd17101e5109cf197cbb86f7da92d6`
- Frozen model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Frozen ZIP SHA-256: `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`

No model weights, thresholds, or release archives were changed.
`, "instructions": "Create internal demo guide for beginner developer."}