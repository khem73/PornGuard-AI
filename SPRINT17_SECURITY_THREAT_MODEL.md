# Sprint 17 — Security Threat Model

Threats tied to code:
- Malicious page content → content.js validates verdicts and never executes page data.
- Untrusted messages → background.js/onMessage validates sender and schema.
- Malformed evidence → validateEvidence rejects; never safe.
- Model replacement → SHA-256 and size checks in model_notsosafety.js.
- Storage corruption → settings merge defaults; invalid values rejected.
- Remote list abuse → remote updates disabled (REMOTE_UPDATES_ENABLED=false).
- Dependency exposure → vendored ort/psl; no package manager.
- Historical model weights → removed from index; .gitignore covers *.onnx.
