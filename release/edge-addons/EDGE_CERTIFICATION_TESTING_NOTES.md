# Edge certification testing notes

## Install and activate

1. Load the extension as an unpacked extension or install from the store.
2. Open `edge://extensions` and confirm PornGuard AI is enabled.
3. Click the extension icon to open the popup. The status shows protection is on.

## Access settings and dashboard

- Click "Open settings" in the popup, or right-click the icon and choose Options.
- The options page shows protection status, rules status and settings.
- The dashboard opens from the options page.

## Verify domain blocking

1. With protection on, open a known adult domain from the packaged list.
2. The browser shows the PornGuard AI block page instead of the site.
3. Open a harmless site such as `https://example.com/`. It opens normally.

## Verify URL-keyword blocking

1. Open an address that contains a standalone adult word, for example a path
   with an adult word.
2. The block page shows.
3. An address where the word is part of another word, such as a place name,
   still opens.

## Verify custom rules

1. In settings, add a site to the custom block list. That site then shows the
   block page.
2. Add a site to the custom allow list. That site then opens even if it is on a
   packaged list.
3. Remove the entries. Blocking returns to the packaged state.

## Verify disable and enable recovery

1. Turn protection off in the popup. Adult sites from the packaged list still
   open and the status shows protection is off.
2. Turn protection back on. The packaged rules are re-applied and the adult site
   shows the block page again.
3. Restart the browser. Protection comes back on and rules are restored.

## AI image and video detection

AI image detection and AI video analysis are unavailable in this build. No model
is bundled or downloaded. Pictures and video frames are not checked, blurred or
marked safe. The popup and settings page state that AI image detection is
unavailable.

## What the extension does not do

- It does not upload, store or copy pictures.
- It does not collect personal data or browsing history.
- It does not use remote code.
- It does not update blocklists over the network.
- It does not claim complete protection.
