# Phase 3B.2 Security and SBOM Report

Date: 23 December 2026
Commit: 2779caf1ca512dc97fa8e09993a4519ec371897c

## Semgrep
- 0 findings on extension/.

## Gitleaks
- 0 leaks.

## Bandit
- Six medium findings, all tooling-only (urllib.urlopen audits and local bind). Not shipped. No suppression without evidence.

## Pillow CVE-2026-137940
- Tooling-only dependency. No untrusted image input in production. No fixed release. Not claimed fixed.

## SBOM
- Generated via tools/generate_sbom.py (CycloneDX JSON, 22 components).
- Validated against CycloneDX 1.5 schema using cyclonedx-python-lib 11.14.0. No validation errors.