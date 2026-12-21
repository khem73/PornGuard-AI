> **RELEASE STATUS — NOT APPROVED FOR SUBMISSION (21 December 2026).**
> This launch note is retained for historical planning only. Older test
> references in this document are not evidence that the current NotSoSafety
> model-backed package has passed end-to-end browser testing. The latest
> Sprint 34 handover reports Edge and Chrome browser journeys as NOT RUN.
> Do not submit a package until RELEASE_CHECKLIST.md and
> RELEASE_READINESS_REGISTER.md show all required evidence and approvals.
>
> ---
>
# PornGuard AI — launch on Microsoft Edge

Decision: **Edge only for version 1.0.0.** The Edge Add-ons store takes no fee.
The Chrome store costs 5 USD once, so it comes later with the same zip.

Tick a line only when you saw the result yourself.

---

## 1. What is ready now

| Item | File | Size or limit |
| --- | --- | --- |
| Package to upload | `dist/pornguard-ai-0.14.1.zip` | 30 files, 16.2 MB. `manifest.json` is at the root. |
| Block lists | `extension/blocklist.txt` + `extension/rules/adult.json` | 150 curated sites, plus 501,245 more from two free lists. |
| Store logo | `store/edge-logo-300.png` | 300 x 300, PNG. Edge asks for this size. |
| Small promo tile | `store/promo-440x280.png` | 440 x 280, PNG. Optional, but listings with one rank better. |
| Screenshot 1 | `store/screenshots/01-block-page.png` | 1280 x 800. The block screen with "pornhub.com". |
| Screenshot 2 | `store/screenshots/02-welcome.png` | 1280 x 800. The first-run page. |
| Store text | `store/listing.md` | Name, short and long description, permission table. |
| Privacy page | `store/privacy.html` | Ready to host for free. See `DEPLOY_FREE.md`. |
| Free host steps | `DEPLOY_FREE.md` | GitHub Pages, Cloudflare Pages, Netlify Drop. |
| Remote block list | `dist/blocklist.json` | 150 domains. Optional. Works only after you set the address. |

## 2. What is missing before you click Submit

1. **Your browser test.** Load `guardian/extension` in Edge with **Load unpacked**
   and do the checks in `README.md`. The store reviewer will click the same
   things. No upload before this passes. No laptop? Read section 2b.
2. **A support email.** It replaces `REPLACE_WITH_SUPPORT_EMAIL` in
   `store/privacy.html` (two places) and goes in the dashboard.
3. **A public address for the privacy page.** Any free host from
   `DEPLOY_FREE.md`. The dashboard wants a link, not a file.
4. **One more screenshot.** Edge wants at least one; three to five is better.
   I need the extension loaded in your Edge to make these:
   - the popup with the switch and the AI state,
   - the settings page with the cards,
   - a blurred picture on a feed.
   You can send me the screenshots, or tell me and I will guide the capture.
5. **The version number.** The package is `0.14.1`, and the automated browser
   tests passed in Edge 159 (see `V0141_RELEASE_AUDIT.md`). Chrome, AI precision
   and recall, real social-feed blur and real video playback are not verified.
   Your four checks below are the last gate. After they pass, the version becomes
   `1.0.0`, and `python build.py zip` gives you the zip for the store.

## 2b. No laptop of your own? Two ways to test

The extension needs **no hosting**. It runs inside Edge, on any Windows PC. The
model and the block list are inside the package. Only the privacy page needs a
web address.

### Way A — any Windows PC, 2 minutes (best)

1. Copy the folder `guardian/extension` to a USB stick.
2. On the PC, open `edge://extensions`, turn on **Developer mode**, click
   **Load unpacked**, and choose that folder.
3. Do the four checks below. Then click **Remove** to leave the PC clean.

Four checks are enough before a store upload:

| # | Do this | You must see |
| --- | --- | --- |
| 1 | The welcome page opens by itself after the load | The page in `02-welcome.png`, with the button **Open settings** |
| 2 | Open `https://pornhub.com` | The block page, and the words "pornhub.com is on the block list" |
| 2b | Open `https://anysex.com` | The block page with the words "This address is on the block list." This site is only in the big list. |
| 3 | Open a page with a clear picture | The picture blurs in under 2 seconds |
| 4 | Click the PornGuard AI icon, then **Open settings** | The cards show and no red banner shows |

### Way B — publish hidden, then test from the store

Use this only if you cannot touch a Windows PC.

1. Send the zip with **Visibility: Hidden** (Edge calls it a hidden listing).
   Only a person with the link can open it.
2. Wait for the review. It takes up to 7 business days.
3. Open the link, install the extension, and do the four checks above.
4. Good? Change **Visibility** to **Public**. Bad? Fix, send an update, and the
   review repeats.

Risk of Way B: a reviewer checks the product before you do. If a check fails,
the fix costs one more review. Way A has no such risk.

## 3. Fill the dashboard with these values

| Field | Value |
| --- | --- |
| Name | `PornGuard AI – AI Content Blocker` |
| Short description | `Blurs porn and soft porn in your browser. The AI model runs on your device, not in the cloud.` (93 characters, limit 132) |
| Category | Productivity. Choose Wellbeing or Lifestyle if Edge offers it. |
| Language | English |
| Long description | Copy the "Detailed description" part of `store/listing.md`. The limit is 250 to 10,000 characters. |
| Privacy policy link | Your free host address, ending in `/privacy.html` |
| Support contact | Your support email |
| Store logo | `store/edge-logo-300.png` |
| Small promo tile | `store/promo-440x280.png` |
| Screenshots | The PNG files in `store/screenshots/` |

**Search terms** (Edge takes 7, each 30 characters at most):

```
porn blocker
nudity blocker
adult content filter
porn blocker extension
safe browsing
content filter
privacy first blocker
```

**Permission answers** (the dashboard asks why each one is needed): copy the
table in `store/listing.md`, section "Permission justifications".

**Data collection:** answer **no** to every data type. The extension sends
nothing to a server. Pictures are read on the device.

## 4. Submit in Partner Center

1. Sign in at https://partner.microsoft.com/dashboard/microsoftedge with a
   personal Microsoft account (Outlook, Live or Hotmail). A work or school
   account is not accepted.
2. Enroll in the Edge program. No fee.
3. Account type: **Individual** or **Company**. You cannot change it later.
   Country: set it now, it is also permanent.
4. Click **New extension**, upload `dist/pornguard-ai-0.14.1.zip`.
5. Fill the listing with the values from section 3.
6. Set **Visibility: Public** and the markets to all.
7. Submit. Review takes up to 7 business days. You get an email at each step.

## 5. After the extension is live

- [ ] Install it from the store on a clean Edge profile, as a normal user.
- [ ] Open an adult site. The block page must show the site name.
- [ ] Open a page with a known picture. It must blur in under 2 seconds.
- [ ] Open the popup and the settings page. No red banner.
- [ ] Turn on **Allow in InPrivate** and repeat one check.
- [ ] Uninstall. No error and no leftover tab.
- [ ] Ask 3 people to install and report anything odd.

## 6. First week

- [ ] Answer every review.
- [ ] Watch the extension errors in the Partner Center dashboard.
- [ ] Send a small update (for example a block list change) to prove the update
      path works before you need it.

## 7. Two risks for Edge review

| Risk | Why | Our answer |
| --- | --- | --- |
| "Not fully functional" | An extension that needs a helper app is rejected. | The AI runs inside the package. The Python service is not in the zip. |
| Broad site access | `<all_urls>` looks wide. | One sentence per permission, already written in `store/listing.md`. Pictures are read on the device and nothing is sent. |
