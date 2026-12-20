# Model-Free Public Source and Package Plan

## Validated package (V040.1)

- ZIP: dist/pornguard-ai-0.14.1-model-free-v040.1.zip
- SHA-256: 4270d4f7cb24c3fa85bd745c98d4a89939e88faf654c5ccc7691c827b09fc78a
- Files: 47
- Inspection: 29/29 pass (tools/model_free_package_inspection.json)
- Edge smoke test: 20/20 pass
- Chrome smoke test: 20/20 pass

## Goal

Publish the PornGuard AI source and a model-free package without bundling NudeNet weights. Preserve all existing development work.

## Plan

1. Keep the current source code and extension features (URL filtering, keyword filtering, UI, diagnostics).
2. Remove only the bundled model file from the public package.
3. Mark the build as model-free in manifest and UI.
4. Keep AI status reporting unavailable for image/video scanning.
5. Preserve the existing model-backed dev build for owner use only.
6. Do not delete or rewrite Git history without owner approval.
7. Record affected refs and ZIP artifacts in release notes.

## Package identity

- Name: PornGuard AI - Content Blocker (model-free)
- Version: 0.15.0-beta-model-free
- AI status: unavailable (model not bundled)

## What remains functional

- Website and URL filtering.
- Adult keyword and page-text filtering.
- User controls and settings.
- Activity tracking for non-AI features.

## What is unavailable

- Local AI image scanning.
- Local AI video-frame scanning.

## Disclosure

The model-free package must not be advertised as AI-powered.
