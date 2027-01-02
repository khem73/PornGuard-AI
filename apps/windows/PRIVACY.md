# PornGuard AI for Windows — Privacy Notice

**Development-preview notice.** This describes the current Windows build. It is not a substitute for a final public policy URL and Store review.

## Current data handling

- Website rules, keyword rules, preferences and recent activity entries are stored locally in the current Windows user's application data folder.
- Activity entries record settings events only. They do not include tested addresses, page text, image paths or media content.
- When the user explicitly starts an image check, the selected image is decoded and classified locally with ONNX Runtime. Pixel data is held in memory for that operation only; no image bytes, file path, or image preview are saved to the app's activity history or transmitted by the app.
- The user may import the exact hash-pinned ONNX model file. It is copied into the current Windows user's local app-data folder after file-size and SHA-256 checks. The app does not download or bundle the model.
- No PornGuard account, cloud moderation, analytics, advertising, telemetry or remote blocklist service is included.
- When the user explicitly exports browser rules, the app creates a local JSON file containing only the user's website rules and keyword rules. It does not transmit that file. The user chooses whether to import it into the separately installed browser extension.
- Single-image AI scoring is available only after importing the pinned local model. Video, browser-tab and Windows-wide scanning are not implemented in this preview.

## User controls

Users can remove activity history or reset all locally saved rules and preferences from Settings. The in-app reset control is the recommended way to clear saved data.

## Important limitations

The app stores and tests rules but does not enforce them against Windows network traffic or browser traffic. The AI image check is a manual, single-image local evaluation and does not automatically blur or block content. It must not be described as system-wide protection until a separate, approved and tested integration exists.

## Contact

The Store-ready policy must be published at a stable public URL and include the publisher's verified support contact before submission.
