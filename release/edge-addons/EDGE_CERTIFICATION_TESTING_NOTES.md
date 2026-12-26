# Edge certification testing notes — 0.15.0 model-free beta

**Test procedure and automated result.** CI run #89 loaded the exact ZIP with SHA-256 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972 in stable Edge and Chrome; 25/25 automated checks passed in each. The test harness adds declarativeNetRequestFeedback only to the temporary extracted copy for browser testMatchOutcome calls. That test-only permission is not present in the ZIP. Manual user-experience tests for optional title/visible-text keyword rules remain.

## Candidate identity

- Version: 0.15.0 Model-Free Public Beta
- Candidate ZIP SHA-256: 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972
- AI image and video detection are unavailable in this build.

## Install and activate

1. Load the exact candidate ZIP's extension contents as an unpacked extension or install the exact ZIP from a controlled test package.
2. Open edge://extensions and confirm PornGuard AI is enabled.
3. Click the extension icon. Confirm the popup says AI is unavailable in this beta, not AI ready.

## Verify domain blocking

1. With protection on, open a known adult domain from the packaged list.
2. Confirm the PornGuard AI block page appears.
3. Open a harmless site such as https://example.com/. Confirm it opens normally.

## Verify URL-keyword blocking

1. Open a URL containing a standalone configured adult keyword.
2. Confirm the block page appears.
3. Open a URL where the same letters occur only inside a harmless word.
4. Confirm the harmless URL is not blocked by that keyword.

## Verify optional title and visible-text keyword rules

1. In settings, add a custom keyword scoped to page title only. Open a page whose title matches; confirm the overlay appears.
2. Remove or disable that rule and confirm the title overlay clears.
3. Add a custom keyword scoped to visible text only. Open a controlled test page with a matching visible text node; confirm the matching content is hidden.
4. Confirm form controls and editable content are excluded.
5. Remove or disable the rule and confirm the content is restored.

## Verify custom site rules

1. Add a site to the custom block list. Confirm it shows the block page.
2. Add a site to the custom allow list. Confirm it opens even if it is on a packaged list.
3. Remove the entries and confirm packaged blocking returns.

## Verify model-free media behavior

1. Open a page with images and videos.
2. Confirm the UI states that AI image/video checks are unavailable.
3. Confirm no image or video is blurred or marked safe by an AI verdict.
4. Confirm the extension does not fetch media bytes for classification.
5. Confirm the unchecked media status is not presented as a safe result.

## Verify disable and enable recovery

1. Turn protection off in the popup. Confirm site and keyword blocking stop.
2. Turn protection back on. Confirm packaged rules are re-applied.
3. Restart the browser and confirm settings and protection state recover as documented.

## Privacy and network checks

- Confirm no page content, page URL, keyword match, settings or activity record is sent to a PornGuard-operated service.
- Confirm remote block-list updates remain disabled.
- Confirm ordinary requests to websites being visited still work.
- Confirm no telemetry or analytics SDK is loaded.

## What this build does not do

- It does not include AI image detection or video-frame analysis.
- It does not upload images or videos for moderation.
- It does not mark unchecked media as safe.
- It does not claim complete protection.
