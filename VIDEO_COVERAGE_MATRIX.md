# Video Coverage Matrix

Date: 21 December 2026

## Implemented and testable

- Video poster URL scanning through the normal image classification path.
- Frame capture from same-origin video elements where the browser permits canvas access.
- Frame sampling during playback.
- Changed-frame handling over time.
- Pause, resume, navigation and element removal cleanup.

## Not proven or not supported

- Cross-origin video frame capture where canvas access is blocked.
- Universal social-feed coverage.
- All video formats and streaming protocols.
- Guaranteed real-time frame processing under queue pressure.
- Any platform-specific DOM integration beyond the existing content script.

## Capability reporting

`ai_status.js` no longer reports video capabilities as available only because image inference is ready. Video capability flags require explicit runtime evidence.
