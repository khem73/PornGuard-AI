# Release Notes — PornGuard AI 0.15.0 Model-Free Public Beta

## Summary

This is a model-free beta for website blocking and keyword filtering. AI image and video detection are unavailable.

## What works

- Adult-domain blocking from packaged lists.
- Packaged URL-keyword blocking.
- Custom website block and allow lists.
- Safe-search enforcement.
- User-configured URL, page-title and visible-text keyword rules.
- Protection enable/disable and local settings.

## What does not work

- AI image detection.
- AI video analysis.
- Soft-porn image detection.
- Remote block-list updates.

## Exact PR candidate package

- Name: PornGuard AI - Model-Free Public Beta
- Version: 0.15.0
- Files in ZIP: 47
- ZIP SHA-256: 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972
- Source commit: e48298de1b5db098c73a27c3f0e1e9fd98b9dac4
- GitHub Actions exact-ZIP run #89: https://github.com/khem73/PornGuard-AI/actions/runs/51898294822

## Automated validation on the exact PR ZIP

- ZIP/package inspection: 39/39 PASS.
- Negative artifact validation: 16/16 PASS.
- Model-free background tests: 33/33 PASS.
- Signed-update tests: 24/24 PASS.
- Public-profile required-file tests: 83/83 PASS.
- Model-free build tests: 56/56 PASS.
- SHA-256 verification: PASS.
- Exact-ZIP Microsoft Edge browser acceptance: 25/25 PASS.
- Exact-ZIP Google Chrome browser acceptance: 25/25 PASS.
- Browser report artifact upload: PASS.

The exact ZIP was loaded in isolated stable Edge and Chrome browser profiles. The automated checks cover extension startup, packaged domain/URL rules, AI-unavailable behavior, no AI verdict, enable/disable state, and restart recovery. They do not cover every manual user-experience scenario, including all optional title/visible-text keyword flows. Independent privacy review, store review and legal rights clearance remain separate.

## Known limitations and publication status

- The package contains no model weights or inference runtime.
- Images and videos are not checked by AI; unchecked media must not be treated as safe.
- Public distribution and store submission are not authorized by this engineering validation.
- The release operator must supply verified identity and contact details and complete store declarations.
- Historical source/contributor and third-party provenance review remains separate from this model-free package build.
