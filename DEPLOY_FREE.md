# PornGuard AI — free hosting

All of this costs nothing. You need one free account and one free web page.

Two files must be on the web:

1. `privacy.html` — the privacy policy. The Chrome and Edge stores ask for a
   public address.
2. `blocklist.json` — the block list that the extension reads every 12 hours.

You can put both on one free site.

---

## Option A — GitHub Pages (free, no card)

1. Make a free account on https://github.com.
2. Make a new **public** repository, for example `pornguard-site`.
3. Upload the two files:
   - `store/privacy.html` → rename it to `privacy.html`
   - `dist/blocklist.json` → keep the name
   To make the JSON, run `python tools/make_blocklist_json.py` first.
4. Open **Settings > Pages**. Set **Source** to `Deploy from a branch`, branch
   `main`, folder `/ (root)`. Click **Save**.
5. Wait about one minute. Your addresses are then:
   - `https://<your-name>.github.io/pornguard-site/privacy.html`
   - `https://<your-name>.github.io/pornguard-site/blocklist.json`
6. Open both addresses in a browser. The first must show the policy page. The
   second must show JSON text that starts with `{ "name": "PornGuard AI..."`.

GitHub Pages is free for public repositories. Do not put the extension source or
any private file in that repository.

## Option B — Cloudflare Pages (free)

1. Make a free account on https://pages.cloudflare.com.
2. Choose **Upload assets**, make a project, and upload the same two files.
3. Cloudflare gives you an address like
   `https://pornguard.pages.dev/privacy.html`.

## Option C — Netlify Drop (free, fastest, no account at first)

1. Open https://app.netlify.com/drop.
2. Drag a folder that holds the two files onto the page.
3. Netlify gives you a temporary address at once. Make a free account to keep it.

---

## Turn on the remote block list

After `blocklist.json` is online, do one edit:

1. Open `extension/background.js`.
2. Find this line near the top:

   ```js
   const REMOTE_BLOCKLIST_URL = "";
   ```

3. Put your address between the quotes:

   ```js
   const REMOTE_BLOCKLIST_URL = "https://<your-name>.github.io/pornguard-site/blocklist.json";
   ```

4. Run `python build.py check` and `python build.py zip`.
5. Load the extension again. Open the settings page and click **Try again** on the
   rules banner, or wait for the 12-hour alarm.

Safety rules already in the code:

- The file is data only. The extension never runs code from the web.
- A bad line is dropped. The shape of every domain is checked.
- A download that fails, or a list under 50 domains, keeps the old list.
- The list inside the package always works. No internet changes nothing.

## Is the list safe to publish?

Yes. A block list of adult site names is not private and holds no user data.

## What is still needed from you

- The support email. It replaces `REPLACE_WITH_SUPPORT_EMAIL` in
  `store/privacy.html` in two places.
- The final address of the privacy page. Put it in the Chrome and Edge store
  forms, and in `store/listing.md`.
