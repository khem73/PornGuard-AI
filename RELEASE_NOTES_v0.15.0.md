# Release Notes - PornGuard AI 0.15.0 Model-Free Public Beta

## Summary

This is a model-free public beta. It provides website and URL keyword blocking
only. AI image and video detection are unavailable.

## What works

- Adult domain blocking from a packaged list.
- URL keyword blocking.
- Custom block and allow lists.
- Safe search enforcement.
- Protection enable and disable.

## What does not work

- AI image detection.
- AI video analysis.
- Soft-porn detection.

## Package

- Name: PornGuard AI - Model-Free Public Beta
- Version: 0.15.0
- ZIP SHA-256: 73a69cff197ae1db03fc3be795786b66b7875248835541e04acac724cadc5218

## Known limitations

- Protection is incomplete.
- Historical commits still contain the NudeNet model. This release does not.

## Tests

- Edge exact ZIP: 25/25 pass.
- Chrome exact ZIP: 25/25 pass.
- Automated package inspection: pass.
