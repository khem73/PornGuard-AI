# PHASE 3B.2A SECURITY SCAN REPORT

Date: 2026-12-23

## Scope
- Scanned `extension/` and `tools/`.
- Excluded build artifacts under `dist/` and dependencies under `node_modules/` where present.
- No findings were suppressed with `# nosec` or equivalent.

## Tool versions
- Semgrep 1.190.0
- Gitleaks 8.30.1
- Bandit 1.9.4
- pip-audit 2.10.1
- CycloneDX Python library 11.14.0

## Results
### Semgrep
- Command: `semgrep --config auto --quiet extension tools`
- Result: 2 findings in development tooling only (`tools/v030_demo.py`, `tools/v030_demo_real.py`), dynamic `urllib` use. Not shipped in the extension ZIP.

### Gitleaks
- Command: `gitleaks detect --source . --no-git`
- Result: 0 leaks.

### Bandit
- Command: `bandit -r extension tools`
- Result: 6 medium findings, all in development tooling:
  - `tools/acquire_notsosafety_model.py:66` B310 urllib.urlopen
  - `tools/browser_smoke.py:164` B310 urllib.urlopen
  - `tools/make_big_list.py:73` B104 bind all interfaces
  - `tools/model_research/fetch_models.py:47` B310 urllib.urlopen
  - `tools/v030_demo.py:79` B310 urllib.urlopen
  - `tools/v030_demo_real.py:75` B310 urllib.urlopen
- 464 low findings (mostly hardcoded strings and try/except/pass in test tooling).

### Dependency audit
- Command: `pip-audit -r requirements.txt`
- Result: 1 known vulnerability:
  - Pillow 13.0.0, CVE-2026-137940.
- No fix version available at scan time.
- Pillow is not included in the extension ZIP; the ZIP contains no Python files.

### CycloneDX validation
- SBOM regenerated and validated as CycloneDX 1.5.
- SBOM PURL tests: 7/7 passed.

## Shipped runtime risk
- The extension ZIP contains no Python runtime or Pillow.
- Bandit and Semgrep findings are confined to development tooling.
- The Pillow CVE affects development tooling only and is not resolved because no fixed release exists.