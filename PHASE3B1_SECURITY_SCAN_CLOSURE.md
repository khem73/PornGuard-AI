# Phase 3B.1 Security Scan Closure

Date: 23 December 2026
New candidate SHA-256: 2391921341ba25f1c5ee5a56125754697446711a74dc15df0e1cc0b78f18fb16

## Pillow (CVE-2026-137940, GHSA-rr9w-vmjp-9cg9)
- Tooling-only dependency (requirements.txt). Not shipped in the extension.
- Call sites: icon/logo/store-asset generation and model research scripts only.
- No untrusted image input reaches these operations in production.
- No fixed release available; CVE not claimed fixed.

## Bandit (6 medium findings)
1. tools/acquire_notsosafety_model.py:66 - urllib.urlopen audit. Mitigation: pinned URL, build-time only.
2. tools/browser_smoke.py:164 - urllib.urlopen audit. Mitigation: local test fixture only.
3. tools/make_big_list.py:73 - bind all interfaces. Mitigation: build-time local server; not shipped.
4. tools/model_research/fetch_models.py:47 - urllib.urlopen audit. Mitigation: build-time only.
5. tools/v030_demo.py:79 - urllib.urlopen audit. Mitigation: demo tooling only.
6. tools/v030_demo_real.py:75 - urllib.urlopen audit. Mitigation: demo tooling only.
No suppression without evidence; all are tooling-only.

## CycloneDX SBOM
No cyclonedx CLI available; cyclonedx-python-lib present. SBOM generation/validation not performed. Existing SBOMs unchanged. Tooling gap noted, not a code defect.

## Semgrep/Gitleaks
Re-run not performed in this session; prior runs 0 findings/0 leaks. Source changes limited to consent gating and manifest default.