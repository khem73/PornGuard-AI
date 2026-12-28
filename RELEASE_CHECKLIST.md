# PornGuard AI — release checklist for Chrome and Edge

Strategy: sell PornGuard AI as a browser extension first. This checklist gets the
extension into the Chrome Web Store and the Microsoft Edge Add-ons store.

**Decision (11 December 2026): Microsoft Edge only for 1.0.0.** The Edge store
takes no fee. The Chrome store costs 5 USD once, so it comes later with the same
zip. The Edge steps are in `store/EDGE_LAUNCH.md`.

Tick a box only when you saw the result yourself.

Sources: Chrome Web Store program policies and publishing docs, Microsoft
Partner Center Edge publishing docs (checked December 2026).

---

## Phase 0 — Decide one thing first (this blocks the rest)

Our extension today needs `server.py` on the same computer. A store reviewer
must see a product that works after one click. An extension that does nothing
without a separate Python service is a common reason for rejection
("not fully functional", Edge policy 1.1.3).

Pick one model:

**Model A — AI inside the extension (recommended for this strategy)**
- Move the model into the extension with ONNX Runtime Web (`onnxruntime-web`,
  WebAssembly). The 10 MB model file goes into the package.
- Needs `"content_security_policy": { "extension_pages": "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'" }`
  because Manifest V3 blocks `unsafe-eval` but allows WebAssembly.
- Result: true one-click install, no Python, no local port, no helper app.
- Cost: 2 to 3 weeks of work. Slower per image (about 150–400 ms) and more RAM.

**Model B — Extension plus a small helper app (fast to ship, risky review)**
- Package the detector as a signed `.exe` (PyInstaller plus Inno Setup).
- The listing must say "works together with the PornGuard AI desktop app".
- The extension must still block listed domains and work alone, or the
  reviewer may reject it.
- Cost: days, not weeks. Review risk: medium.

- [ ] Model chosen: A / B
- [ ] If A: model runs in the extension on a PC with no Python installed
- [ ] If B: extension blocks domains and shows a clear "helper not running"
      message on a PC with no helper

---

## Phase 1 — Product work before submission

- [ ] Icons in the package: 16, 32, 48 and 128 px, PNG. Add the `icons` key to
      `manifest.json` (it is missing today).
- [ ] First-run page (`onboarding.html`): what it does, what it blocks, how to
      turn it on in Incognito, and the privacy promise.
- [ ] Incognito note in the first-run page: Chrome and Edge turn extensions off
      in Incognito until the user allows it. Without this step, private windows
      are not protected.
- [ ] Options page or popup: on/off, sensitivity, block style, site count,
      detector state. The popup already does most of this.
- [ ] Version set to `1.0.0` in `manifest.json`.
- [ ] `minimum_chrome_version` set, for example `"120"`.
- [ ] Blocklist updates without the local server: fetch a JSON file from your
      own HTTPS site every 12 hours, fall back to the list inside the package.
      Remote data is allowed. Remote code is not.
- [ ] Clear error states: detector off, offline, one image too large, page
      capped at 400 scans. No silent failures.
- [ ] No console errors on a normal page and on a page with 200 images.
- [ ] Remove anything that is not needed by the store build: `server.py`,
      `detector.py`, `proxy.py`, `logs/`, `demo/` stay out of the zip. The zip
      holds `extension/` only.

---

## Phase 2 — Store assets

- [ ] Store icon 128 x 128 px, PNG. Must read well on light and dark.
- [ ] 3 to 5 screenshots, 1280 x 800 px (Chrome) and one 640 x 480 px set
      (Edge accepts 640 x 480). Show: blur on a feed, the popup, the settings.
- [ ] Screenshots show no nudity. Use our blurred demo images, not real feeds.
      Also hide names and faces of real people.
- [ ] Small promo tile 440 x 280 px (optional, but listings with one rank
      better).
- [ ] Marquee / large tile 1400 x 560 px (optional, needed for store featuring).
- [ ] Short description, maximum 132 characters.
- [ ] Long description: 250 to 10,000 characters for Edge. No keyword stuffing.
      7 search terms maximum for Edge, 30 characters each.
- [ ] One clear sentence in the first line: "Blurs porn and soft porn on the
      pages you already use. All detection runs on your device."
- [ ] Optional YouTube demo video under 30 seconds.

---

## Mandatory licensing gate — before any public build or store submission

The NudeNet 320n model is currently **UNRESOLVED / NOT CLEARED FOR PUBLIC
REDISTRIBUTION**. Do not upload or share any package containing that model.

- [ ] Confirm which build profile is being submitted.
- [ ] For a model-free candidate, inspect the extracted ZIP and confirm the
      model, ONNX Runtime and model-specific runtime assets are absent.
- [ ] Verify that the packaged project licence and every applicable
      third-party/data licence notice are present.
- [ ] Complete the remaining privacy, security, browser-compatibility and
      accuracy gates for the exact candidate.
- [ ] For a full-AI build, obtain written permission covering the exact
      `nudenet-320n.onnx` artifact and public redistribution.
- [ ] Verify the exact model SHA-256 against the permission.
- [ ] Obtain qualified review addressing the model licence and training-data
      rights; preserve the evidence and hashes in the repository.
- [ ] Confirm `licensing_policy.json` and
      `MODEL_REDISTRIBUTION_APPROVAL.json` satisfy the build gate.
- [ ] Run `python build.py zip` and retain the successful gate output.

**A model-free candidate is not automatically store-approved.** Excluding
NudeNet does not automatically clear the remaining code, blocklist data or
third-party materials. Public release remains NO-GO until all applicable
conditions and the V031 release gates are satisfied.

## Phase 3 — Legal, privacy and policy fields

- [ ] Public privacy policy page on your own domain. It must state: what is
      read (page images, video frames, site addresses), that everything stays
      on the device, that nothing is sold or shared, that no analytics run, and
      how to contact you.
- [ ] Chrome "Privacy practices" tab:
  - [ ] Single purpose: "Block adult content in the browser." One sentence.
  - [ ] Permission justification for each item: `storage` (settings and the
        blocklist cache), `declarativeNetRequest` (block listed domains),
        `alarms` (refresh the list every 12 hours), `host_permissions`
        `<all_urls>` (find and blur images and videos on any page).
  - [ ] Data disclosure: web history and website content are processed on the
        device. No data is sent off the device.
  - [ ] Remote code: no.
  - [ ] Certification of limited use: ticked and true.
- [ ] Trader / non-trader declaration (EU rules). A trader shows name and
      address in the listing. Choose before you publish, it is hard to change.
- [ ] Terms of use or EULA, simple version.
- [ ] Support email and a support page that answers "why is nothing blocked".
- [ ] Check the listing rules for adult content: the product must not show or
      link porn.

---

## Phase 4 — QA before you submit

Test on Chrome stable and Edge stable, on Windows, with a normal user account.

- [ ] Instagram home feed: faces, swimwear, a normal photo album.
- [ ] Reddit: image posts, gallery, NSFW subreddit page.
- [ ] X/Twitter: timeline images, video player.
- [ ] YouTube: a normal video plays with no false block.
- [ ] Image search: 100+ results, page stays usable, memory under 500 MB.
- [ ] A blocked domain gives the block page, not a blank tab.
- [ ] Incognito on: protection works after the user allows it.
- [ ] No internet: the extension still blocks the saved list and still scans
      local images if Model A.
- [ ] Uninstall: no leftover rules, no errors, settings gone.
- [ ] False-positive run: 50 normal photos (family, beach, sport, babies).
      Record how many blur at Medium. Target under 5%.
- [ ] False-negative run: 50 soft-porn style images from social feeds. Record
      how many stay clear at High. Target under 20%.
- [ ] Time to first blur on a feed under 2 seconds.

---

## Phase 5 — Submit

Chrome Web Store:
- [ ] Google account with 2-Step Verification.
- [ ] Developer registration, one-time 5 USD fee. Use an email you will keep;
      it cannot be changed later.
- [ ] Publisher name and contact email set.
- [ ] Zip uploaded in the Developer Dashboard. `manifest.json` at the root,
      no `node_modules`, no source maps, no test files.
- [ ] Store listing, privacy and distribution tabs filled.
- [ ] Distribution: public, all regions. Partial rollout needs 10,000 weekly
      users, so it is not available to us yet.
- [ ] Submitted. Review usually takes days, sometimes weeks. Contact support
      after 3 weeks.

Microsoft Edge Add-ons:
- [ ] Microsoft account (Outlook, Live or Hotmail). Work and school accounts
      are not accepted.
- [ ] Partner Center enrollment in the Edge program. No fee.
- [ ] Account type Individual or Company chosen. Cannot change later.
- [ ] Country set. Cannot change later.
- [ ] Zip uploaded, listing filled, up to 7 search terms.
- [ ] Submitted. Review up to 7 business days.

- [ ] Same zip and same version number used for both stores, so the code is
      identical and support is simple.

---

## Phase 6 — Launch and market

- [ ] Landing page with one clear line, a 20-second demo, and both store
      buttons.
- [ ] Price decided. Chrome removed its own payment system, so a paid version
      needs your own licence server. Start free.
- [ ] Reply to every review in the first month. Reviews drive ranking more than
      anything else.
- [ ] Ask happy users for a rating inside the popup after 7 days of use, once.
- [ ] Publish the "what it cannot block" page. Honest limits reduce one-star
      reviews.
- [ ] Track: installs, weekly active users, uninstall rate, review score
      (store dashboards only, no analytics in the extension).

---

## Phase 7 — After launch

- [ ] Every release goes through review again. Keep changes small and weekly.
- [ ] Watch for Chrome and Edge changes to Manifest V3 rules and re-test.
- [ ] Keep the blocklist fresh (weekly).
- [ ] Add features that the reviews ask for first.
- [ ] Keep the desktop service as an optional "stronger mode" for Windows
      later: full-device blocking, admin lock, Incognito-proof.

---

## Top rejection risks and the fix

| Risk | Why the store says no | Fix |
| --- | --- | --- |
| Does nothing without a helper app | "Not fully functional" | Model A, or make the extension work alone |
| Broad `<all_urls>` with no reason | Excessive permissions | Clear justification text, one sentence per permission |
| No privacy policy | Policy violation | Public policy page, linked in the dashboard |
| Data use not declared | Limited Use policy | Declare web history and site content as on-device only |
| Screenshots with nudity | Adult content rule | Use blurred demo images only |
| Keyword-stuffed description | Spam policy | One sentence of purpose, then features |
| Two purposes in one item | Single purpose rule | Keep blocking as the only purpose. No VPN, no ad block |
| Remote code | MV3 rule | Ship all code in the package. Remote JSON data only |

---

## What "ready to sell" means

All boxes in phases 0 to 5 are ticked, and both stores show the extension as
public with version 1.0.0. Phases 6 and 7 continue after that.
