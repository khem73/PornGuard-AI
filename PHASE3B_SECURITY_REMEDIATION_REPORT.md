# Phase 3B Security Remediation Report

Date: 23 December 2026
Branch: work/sprint32-product-remediation-20261222
Starting HEAD: 56ac8d94411134193e6aab2861fa53e8467d6724
New candidate SHA-256: ae52f6b2ace0e210c78c869cce9428ccc4aeaa07450a787046f309bfafbd8c7f

## Scans run

- Semgrep (p/javascript, p/security-audit, auto) on extension/: 0 findings.
- Gitleaks (source, no-git): 0 leaks.
- OSV Scanner on requirements.txt: 1 medium finding (Pillow 13.0.0, CVE-2026-137940, GHSA-rr9w-vmjp-9cg9). No fix version available. Tooling-only dependency (image processing), not shipped in extension.
- pip-audit on requirements.txt: same 1 finding.
- Bandit on tools/: 466 findings (460 LOW, 6 MEDIUM). All in Python build/test tooling, not shipped extension code. Medium items: urllib.urlopen audit (5 files) and bind to all interfaces (make_big_list.py). These are build-time scripts.

## CycloneDX SBOM
CycloneDX CLI not installed; cyclonedx-python-lib 11.14.0 present. SBOM generation not run. Existing SBOM files in repo remain unchanged. This is a tooling gap, not a code defect.

## Manual review summary
- DOM injection: only `innerHTML = ""` clearing in dashboard.js. No user-controlled HTML injection.
- Content-script isolation: content.js runs in page context with message validation at background boundary.
- Extension message validation: message_validation.js allow-lists types and validates sender. Added resetPrivacyDisclosure and getPrivacyConsent types.
- URL validation: settings save validates aiSiteExitMode and customKeywords; domains normalized.
- Redirect handling: fetch follows redirects with credentials omitted; no redirect to extension pages from remote.
- Network request behavior: original-host fetch only; credentials omitted; Referer now suppressed; cache no-store.
- Storage and IndexedDB integrity: model checksum (SHA-256 + size) enforced in model_notsosafety.js.
- Model checksum enforcement: verified, unchanged model hash.
- Signed update logic: disabled by default (SIGNED_UPDATES_ENABLED=false).
- CSP: extension_pages script-src 'self' 'wasm-unsafe-eval'; object-src 'self'. No remote code.
- Sensitive-data logging: no logging of image bytes/URLs in production paths.
- Queue limits: MEMORY_LIMIT 5000; AI_SITE_EXIT_MAX_TRACKED_TABS 500.
- Browser lifecycle: onInstalled/onStartup handlers; alarms for rules.

## Confirmed vulnerabilities / remediations
1. Referer exposure to original image hosts (privacy). Remediated: referrerPolicy no-referrer + cache no-store. Regression: fetch options in background.js.
2. Protection could run before privacy consent. Remediated: consent gate in classifyUrl, classifyDataUrl, applyRules. Regression: isPrivacyConsentGranted.

## Informational / false positives
- Bandit urllib.urlopen and bind-all-interfaces findings are in build/test tooling, not shipped.
- OSV Pillow finding is tooling-only with no fix version.
- Semgrep zero findings.

## No independent security certification claimed.
public_distribution_authorized remains false.