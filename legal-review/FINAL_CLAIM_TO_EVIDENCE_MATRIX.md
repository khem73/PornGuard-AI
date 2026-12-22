# Final Claim-to-Evidence Matrix

Date: 22 December 2026
Sprint: 43
Status: Draft. No marketing claims authorized.

## 1. Claims and evidence

| Claim | Evidence | Status |
|---|---|---|
| "Blurs porn and soft porn in your browser" (manifest description) | Content script + AI inference + blocklist | Supported (with limitations) |
| "The AI model runs on your device, not in the cloud" | offscreen.js WASM inference; no remote inference call | Supported |
| "No telemetry" | No telemetry service in source; counters local | Supported |
| Detection accuracy percentage | None | NOT CLAIMED (no evidence) |
| Complete adult-content protection | None | NOT CLAIMED (not possible) |
| Complete video protection | None | NOT CLAIMED (video handling limited) |
| Independent security certification | None | NOT CLAIMED |
| No external network requests | False (image fetch exists) | NOT CLAIMED (correctly disclosed) |
| Absolute privacy / zero data processing | None | NOT CLAIMED (correctly disclosed) |

## 2. Limitations to disclose

- Unsuccessful scans are not equivalent to successful clean results.
- Model may not detect all adult content.
- Video protection is limited to image detection on pages.
- Model-free builds perform no AI classification; only domain blocklist applies.
- Model rights and training-data provenance are unresolved.

## 3. Conclusion

No unverified claims are authorized. All user-facing claims must be limited to evidence-backed statements.
EOF
echo done