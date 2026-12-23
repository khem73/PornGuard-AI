# PHASE_RELEASE_18_REPRODUCIBLE_BUILD_REPORT

## Candidate
- ZIP: `dist/pornguard-ai-0.14.2-model-backed.zip`
- SHA-256: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`
- Size: 27,438,442 bytes
- Entries: 90
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`

## Source identity
- Source commit: `57af3093634d61dd867e140d264cf8a797792fc8`
- Implementation commit: `2779caf1ca512dc97fa8e09993a4519ec371897c`
- Build-input commit: `57af3093634d61dd867e140d264cf8a797792fc8`

## Tests and scans
- Unit/regression tests passed (onboarding 6/6, consent_integrity 7/7, consent_lifecycle 10/10).
- Browser acceptance: Chrome 9/9 image, 13/13 video, 67/67 diagnostics; Edge 9/9 image, 13/13 video, 67/67 diagnostics.
- Security: Semgrep 2 tooling-only, Gitleaks 0, Bandit 6 medium tooling-only, pip-audit Pillow CVE (no fix, not shipped).

## SBOM
- CycloneDX 1.5
- SBOM SHA-256: `1955efde8849a75d610eec432de48d370c0925d0791fc09e51dbaf0f55dcf0dc`
- PURL tests: 7/7 passed

## Corresponding source
- Not built as a separate archive in this instruction.
- Source available at build-input commit.

## Reproducibility
- Build inputs and inventory recorded.
- Candidate frozen; no rebuild performed.

## Conclusion
Reproducible build candidate documented. No publication or submission performed.