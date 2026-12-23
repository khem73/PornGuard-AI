# PHASE 3B.2A PACKAGE IDENTITY REPORT

## Candidate
- ZIP filename: `dist/pornguard-ai-0.14.2-model-backed.zip`
- ZIP SHA-256: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`
- Byte size: 27,438,442
- Entry count: 90
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Model size: 19,870,256 bytes

## Source identity
- Source commit: `57af3093634d61dd867e140d264cf8a797792fc8`
- Implementation commit: `2779caf1ca512dc97fa8e09993a4519ec371897c`
- Build-input commit: `57af3093634d61dd867e140d264cf8a797792fc8`

## SBOM
- SBOM file: `tools/sbom_model_backed.json` / `tools/sbom_model_backed.cdx.json`
- SBOM SHA-256: `1955efde8849a75d610eec432de48d370c0925d0791fc09e51dbaf0f55dcf0dc`
- Format: CycloneDX 1.5

## Verification
- Clean worktree before build (only untracked browser logs removed).
- All required unit and regression tests passed before build.
- Manifest permissions: storage, declarativeNetRequest, alarms, offscreen.
- Host permissions: `<all_urls>`.
- Consent defaults to false; adult rules disabled by default (`enabled: false`, `blockAdult: false`).
- Model and license files present.
- No Python files or secrets in ZIP.

## Build environment
- OS: Windows (Git Bash)
- Python 3.12.10
- zip created with Python zipfile (ZIP_DEFLATED).