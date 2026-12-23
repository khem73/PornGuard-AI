# PHASE 3B.2A SBOM AND SECURITY REPORT

## SBOM
- Generated fresh CycloneDX 1.5 SBOM: `tools/sbom_model_backed.cdx.json` and `tools/sbom_model_backed.json`.
- Source commit: `57af3093634d61dd867e140d264cf8a797792fc8`.
- Package SHA-256 recorded: `6e9c5872046b181a9ffdf1e2adc436139ae04dd4f44b3bd7b3d528ff05281bcd`.
- SBOM PURL tests: 7/7 passed.

## Security scans
- Semgrep: 0 findings (217 rules, 77 files).
- Gitleaks: 0 leaks.
- Bandit: 6 medium findings, tooling-only (`tools/v030_demo_real.py` and related), documented and not suppressed.
- Pillow advisory CVE-2026-137940: no fix release available; tooling-only.