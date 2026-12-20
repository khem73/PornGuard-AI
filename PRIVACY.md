# Privacy Policy - PornGuard AI Model-Free Public Beta

## Data collection

This extension does not collect, transmit, or sell personal data.

## Network requests

- No image, video, or page content is uploaded.
- The extension loads only its own packaged files.
- Remote domain list updates are disabled in this build.
- The packaged block list is read from local files.

## Local storage

The extension stores settings, rule counts, and activity counts in
`chrome.storage.local`. This data stays on the device.

## Page access

The extension injects a content script on all URLs to apply settings and to
redirect blocked pages. It does not read page content for scanning in this build.

## Permissions

- storage: save settings and counts.
- declarativeNetRequest: block domains and keywords.
- alarms: schedule local tasks.
- host_permissions <all_urls>: required to block any site and inject the
  content script.

## Unavailable AI

AI image and video detection are unavailable. No AI inference runs and no image
is processed.

## Contact

Report issues through the project GitHub repository.
