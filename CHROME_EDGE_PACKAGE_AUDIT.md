# Chrome and Edge Package Audit

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Manifest (manifest.json)

- manifest_version: 3.
- name: PornGuard AI - Content Blocker.
- version: 0.14.2.
- permissions: storage, declarativeNetRequest, alarms, offscreen.
- host_permissions: <all_urls>.
- content_scripts: matches <all_urls>, runs at document_idle.
- background: service_worker background.js, type module.
- action: default_popup popup.html.
- CSP: script-src 'self' 'wasm-unsafe-eval'; object-src 'self'.

## 2. Required assets

- background.js, content.js, offscreen.js, offscreen.html.
- model_notsosafety.js, moderation_policy.js, ai_orchestrator.js, message_validation.js.
- models/notsosafety-nano.onnx.
- vendor/ort/* (3 files).
- vendor/public_suffix_list/LICENSE.
- blocked.html, dashboard.html, popup.html, options.html.
- icons (referenced in manifest).

## 3. Package completeness

- Model file present and checksummed.
- ONNX Runtime vendored (3 files).
- All referenced JS files present.
- No missing files identified.

## 4. Browser-specific differences

- Chrome and Edge both use Manifest V3.
- No browser-specific manifest variants.
- Service worker type: module (supported by both).
- Offscreen API: supported by both.
- DeclarativeNetRequest: supported by both.

## 5. Clean installation

- Load unpacked extension in Chrome: verified (smoke test passes).
- Load unpacked extension in Edge: verified (smoke test passes).
- No installation errors observed.

## 6. Package risks

- Host permission <all_urls> may trigger store review scrutiny.
- wasm-unsafe-eval CSP may trigger store review scrutiny.
- Model file is large (19.9 MB); may affect store size limits.