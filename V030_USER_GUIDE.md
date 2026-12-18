# PornGuard AI V030 - User Guide

## 1. Download the files

Two files are in the project panel:

- `pornguard-ai-v030.zip` - the extension you install.
- `v030-demo.mp4` - a screen recording that shows the extension running.

Open the panel and click each file to download it.

Verify the files after download:

- ZIP SHA-256: `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda`
- MP4 SHA-256: `b47ae66a29477c0c0b2489a064411b0dd4bf5eef1891732be35a6a04b5d2e4bd`

To check a hash on Windows, open PowerShell and run:

```
Get-FileHash -Algorithm SHA256 .\pornguard-ai-v030.zip
```

Do the same for the MP4.

## 2. Install in Microsoft Edge

Step 1. Extract the ZIP.
- Right-click `pornguard-ai-v030.zip`.
- Choose "Extract All".
- Pick a folder you will keep, for example `C:\Users\YourName\pornguard-ai-v030`.
- Do not delete this folder. The browser reads the extension from it.

Step 2. Open Edge extensions.
- Open Microsoft Edge.
- Type `edge://extensions` in the address bar.
- Press Enter.

Step 3. Turn on Developer mode.
- Find the "Developer mode" switch at the bottom left.
- Turn it on.

Step 4. Load the extension.
- Click "Load unpacked".
- Select the folder you extracted in Step 1.
- The extension "PornGuard AI - Content Blocker" appears in the list.

Step 5. Pin it to the toolbar.
- Click the puzzle piece icon in the toolbar.
- Find "PornGuard AI - Content Blocker".
- Click the pin icon next to it.
- The PornGuard icon now stays in the toolbar.

Step 6. Open settings.
- Click the PornGuard icon in the toolbar.
- Click "Options" or "Settings".
- The settings page opens in a new tab.

Step 7. Check the AI model.
- In settings, look for the status line.
- "Ready" means the model loaded and image scanning works.
- "Weak" means the model failed to load. Site and keyword blocking still work.
- "Off" means protection is turned off.

Step 8. Recognize errors.
- A red status means the AI is unavailable.
- A chip on the page says "AI did not start" when scanning fails.
- Images that could not be scanned stay unmarked. They are not treated as safe.

## 3. Safe user acceptance test

Use only harmless pages. Do not use explicit material.

Test A - Installation and startup.
- The extension appears in `edge://extensions`.
- The toolbar icon is visible.
- The popup opens when you click the icon.
- The popup shows a status (ready, weak, or off).

Test B - Domain rule matching.
- Open a harmless page such as `https://example.com/`.
- The page opens normally. No block page.
- The extension does not block normal sites.

Test C - Keyword rule matching.
- Open a page that contains a blocked keyword in its text.
- The extension hides the matching content or marks it.
- A page with no blocked keywords shows nothing extra.

Test D - Image scan status and result reporting.
- Open a page with a harmless image.
- The popup shows the scan count going up.
- No false block appears on a clean image.

Test E - Video feature.
- Open a page with a video that has a poster image.
- The poster is scanned once.
- Frames are sampled every 2.5 seconds, up to 20 frames per video.
- Sampling stops when a flagged poster or frame is found.
- Cross-origin videos may not be scanned. The canvas capture can fail silently. In that case no frame is sampled and no warning is shown for that video. This is a known limitation.

Test F - Settings and toggles.
- Open settings.
- Turn protection off.
- The chip on the page disappears. No new scans happen.
- Turn protection back on.
- Scanning starts again.

Test G - Browser restart and recovery.
- Close Edge completely.
- Open Edge again.
- The extension loads again. The toolbar icon is there.
- The status returns to ready or weak within a few seconds.

Test H - AI unavailable.
- If the model is missing, the popup shows weak or off.
- The chip says site and keyword blocking still work.
- Images stay unmarked. They are not treated as safe.

Note: these tests check that the product works. They do not measure how accurate the AI is. Accuracy needs a licensed test set, which is not included.

## What happens when image scanning fails

- The image stays visible and unmarked.
- It is not recorded as a clean result.
- A retry may happen (up to 3 tries).
- The user may receive an AI-unavailable warning.
- This is not guaranteed blocking. The image is not hidden.

## Optional stricter protection mode (recommendation only)

The current policy does not block images that fail to scan. If you want stricter
protection, a future mode could hide images that could not be verified. This is
not implemented. It would need your approval because it changes the policy.
No thresholds or existing behaviour are changed in this build.

## 4. Troubleshooting

The extension does not appear.
- Check that Developer mode is on.
- Check that you selected the extracted folder, not the ZIP.
- Restart Edge and check `edge://extensions` again.

The AI model does not load.
- Check that the `models` folder exists inside the extracted folder.
- The file `nudenet-320n.onnx` must be there.
- If it is missing, re-extract the ZIP.

The popup shows weak or unavailable.
- Wait 10 seconds. The model may still be loading.
- If it stays weak, site and keyword blocking still work.
- Image and video scanning will not run.

Images remain unverified.
- This is expected when the AI is unavailable.
- It is also expected for images that fail to scan.
- They are never treated as safe. They are retried.

The extension causes browsing delays.
- The queue holds 8 requests at a time.
- Large pages may scan slowly. Wait or refresh.
- Turn off protection in settings if needed.

## 5. What not to do

- Do not delete the extracted folder. The browser reads the extension from it.
- Do not edit files inside the extracted folder.
- Do not upload the extension to a public store.
- Do not change thresholds or model files.

## 6. Files in this delivery

- `pornguard-ai-v030.zip` - extension (17,122,661 bytes)
- `v030-demo.mp4` - screen recording (1,262,645 bytes)
- `V030_FINAL_HANDOVER.md` - technical handover
- `V030_USER_GUIDE.md` - this guide

Source repository: branch `v030-final-product-acceptance`, commit `284537d307176145527ba1926d34579c74d594c0`.