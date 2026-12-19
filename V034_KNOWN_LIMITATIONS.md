# PornGuard AI V034 — Known Limitations

Branch: feature/v034-release-gate-closure
V034 HEAD: V034_HEAD_SHA

- Chrome extension reload via chrome.runtime.reload() does not recover under Chrome 159 with CDP-loaded unpacked extension (harness/environment limitation).
- Website acceptance suite has 4 pre-existing failures (port mapping).
- NudeNet redistribution unresolved; model-backed distribution blocked.
- AI accuracy not measured.
- Shorts/Reels live compatibility partial.
- Signed remote updates disabled pending provisioning.
- `<all_urls>` permission retained.
- ORT supply-chain hash not automated in build.

Status: Documented.