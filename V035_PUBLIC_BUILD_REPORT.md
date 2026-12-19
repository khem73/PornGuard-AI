# V035 Public Build Report

- Branch: release/v035-public-beta-package
- Starting HEAD: a7b7b125767111d04c0a119c55587b931ae1c536
- ZIP: dist/pornguard-ai-0.14.1-public-beta.zip
- ZIP SHA-256: f3379fc84eec20495cd44b4d3f1a6a487fbe0012d25b3a3a1b7b1849386c14a8
- OS: Windows 11 (Git Bash)
- Browser: Google Chrome 159.0.8154.113
- Python: 3.12.10

Commands:
- `python build.py check --profile public` -> exit 0
- `python build.py zip --profile public` -> exit 0, 47 files, 2.6 MB

Staging directory: dist/staging/public/extension
Forbidden asset check on staging and archive: PASS
Static import check: PASS
Model-free status: provider none, MODEL_FREE true
AI attempts: none observed in browser test.