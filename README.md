# PornGuard AI 0.15.0 - Model-Free Public Beta

This release blocks adult websites and adult words in web addresses.

It does **not** scan pictures, videos, or social media feeds. AI image detection
and AI video analysis are unavailable in this build. No AI model is included.

## Supported features

- Site and domain blocking from a packaged list of adult domains.
- URL keyword blocking.
- Custom block and allow lists.
- Safe search enforcement on supported search engines.
- Protection enable and disable.
- Blocked page with the site name.

## Not supported

- AI image detection.
- AI video analysis.
- Soft-porn or suggestive image detection.
- Social media feed scanning.
- Complete or guaranteed protection.

## Installation

1. Download the release ZIP.
2. Open `chrome://extensions` or `edge://extensions`.
3. Turn on Developer mode.
4. Click Load unpacked and choose the extracted folder.
5. The extension starts in protection mode.

## Privacy

All filtering runs locally in the browser. No images, pages, or personal data
are uploaded. See PRIVACY.md.

## Licence

Source code is licensed under AGPL-3.0. See LICENSE.

## Known limitations

- Protection is incomplete. It cannot find all adult content.
- Only the listed domains and keywords are blocked.
- Historical repository commits still contain the NudeNet model. This release
  does not.
