# Sprint 17 — Privacy and Network Audit

Outbound network traffic:
- background.js fetches extension-local resources (blocklist.txt, categories.json, blocklist-meta.json) via chrome.runtime.getURL (no external host).
- classifyUrl fetches the image URL being classified with credentials omit (required for AI; disabled in model-free build).
- Remote blocklist updates DISABLED (REMOTE_UPDATES_ENABLED=false); no fetch to remote.
- No telemetry, no analytics, no external scripts.

Images/video frames are processed locally in the offscreen document; in model-free build no AI fetch occurs.
