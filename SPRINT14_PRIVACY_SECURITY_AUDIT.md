# Sprint 14 — Privacy and Security Audit

Date: 20 December 2026

## Source-level findings

- The extension licence is AGPL-3.0 and third-party notices are shipped.
- Model-free builds do not bundle model weights.
- Experimental model code is isolated and not in the public provider allowlist.
- No vendor API key is embedded in the extension source reviewed.
- Permissions are declared in `manifest.json`; browser smoke verified installation and rule installation.
- The provider pipeline test used only local synthetic images and no external network.

## Network behaviour

- Browser smoke used `--host-resolver-rules=MAP * 127.0.0.1`, so no request could leave the test machine.
- No undisclosed telemetry was observed in the tested flows.
- Full production network audit beyond the tested smoke and provider pipeline remains NOT TESTED.

## Status

- Local processing in tested flows: PASS.
- No image upload in tested flows: PASS.
- No remote executable code found in reviewed source: PASS.
- Full network audit: NOT TESTED.
- Complete privacy claim: NOT APPLICABLE without further evidence.