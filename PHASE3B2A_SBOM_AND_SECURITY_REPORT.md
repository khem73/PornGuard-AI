# PHASE 3B.2A SBOM AND SECURITY REPORT

## SBOM
- Generated fresh CycloneDX 1.5 SBOM: `tools/sbom_model_backed.cdx.json` and `tools/sbom_model_backed.json`.
- Source commit: `57af3093634d61dd867e140d264cf8a797792fc8`.
- Package SHA-256 recorded: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`.
- SBOM PURL tests: 7/7 passed.

## Security scans
- Semgrep: 0 findings (217 rules, 77 files).
- Gitleaks: 0 leaks.
- Bandit: 6 medium findings, tooling-only (`tools/v030_demo_real.py` and related), documented and not suppressed.
- Pillow advisory CVE-2026-137940: no fix release available; tooling-only.