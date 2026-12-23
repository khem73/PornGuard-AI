# ChatGPT Output Rights Report

Date: 22 December 2026
Sprint: 39
Status: Evidence preparation only. Not legal advice. No ownership clearance claimed.

## 1. Scope and evidence basis

This report covers ChatGPT (OpenAI) assistance in the PornGuard AI project. Evidence sources:

- OpenAI individual Terms of Use (effective 2026-01-01; previous 2024-12-11).
- OpenAI Usage Policies (effective 2026-11-20).
- OpenAI Sharing and Publication Policy.
- OpenAI image generation terms (Visual Capabilities).
- Project owner's self-reported use of ChatGPT.
- Git history (no commit explicitly attributes ChatGPT; assistance is owner-reported only).

No ChatGPT account records have been provided. Account plan, dates, training opt-out, and image-generation history are MISSING.

## 2. Terms applicable to code generation

| Topic | Term (as recorded in AI_TOOL_TERMS_FINAL_REPORT.md) | Status |
|---|---|---|
| Output ownership | User owns the Output; OpenAI assigns all its right, title, and interest, if any, to the extent permitted by applicable law. Non-exclusive; other users may receive similar output. | Terms-recorded (publisher terms) |
| Codex carve-out | Output "may be subject to third party licenses, including open source licenses." | Terms-recorded |
| Restrictions | No selling/distributing the Service itself; no programmatic extraction; no representing Output as human-generated; no using Output to develop competing models; no high-stakes decisions about persons. | Terms-recorded |
| Usage Policies | No harming others; no likenesses without consent; no training competing models; no intermediary platform without approval. | Terms-recorded |
| Sharing and Publication Policy | Attribution and AI disclosure required for social media, livestreaming, demonstrations, and API co-authored works. | Terms-recorded |

## 3. What can be proven

- No commit in the Git history explicitly attributes ChatGPT, OpenAI, Copilot, Claude, or GPT in its subject or trailers. (VERIFIED by search of commit messages.)
- ChatGPT assistance is owner-reported only. No Git metadata corroborates or contradicts it.
- No per-file or per-block origin tracking exists. Exact origin of each generated code block is not recorded.
- The OpenAI Codex terms warn that Output "may be subject to third party licenses, including open source licenses." Whether any AI-generated code reproduces third-party copyrighted or open-source code is NOT VERIFIED.

## 4. What is owner-reported (unverified)

- The owner reports ChatGPT assisted with logo and icon creation (see AI_GENERATED_ASSET_REGISTER.md / AI_GENERATED_ASSET_REGISTER.json).
- The owner reports ChatGPT assistance with code (no Git corroboration).
- No prompt logs, generation timestamps, or tool records are stored in the repository.

## 5. What remains unknown

- Whether ChatGPT was used at all, and if so, for which files or blocks.
- Whether any generated code reproduces third-party copyrighted or open-source code.
- Whether image-generation outputs (logos, icons) contain third-party trademarks, copyrighted works, or likenesses.
- Whether the Sharing and Publication Policy disclosure obligations apply to this project's use of ChatGPT output.
- Whether the owner meets any applicable age requirement (see Section 7).

## 6. Image-generation terms (Visual Capabilities)

OpenAI's image terms (as recorded) provide that the user may not use Visual Capabilities to identify people, infer private information, or reproduce the likeness of any person without express consent and all necessary rights.

Whether the project's icons and logos comply with these restrictions: NOT VERIFIED (no creation records).

## 7. Account eligibility (18+)

- OpenAI's individual Terms set a minimum age (13 with parental consent in some jurisdictions; 18 for certain features). The project repository documents describe the owner as a minor.
- This is an unresolved eligibility issue. It must be handled confidentially with the appropriate parent/guardian and a qualified legal reviewer.
- No legal conclusion is made here. Account age must not be misrepresented and records must not be forged.
- India (the owner's jurisdiction per repository documents) may impose a higher effective minimum age under the Digital Personal Data Protection Act, 2023. REQUIRES INDEPENDENT LEGAL REVIEW.

## 8. Asset inventory

See AI_GENERATED_ASSET_REGISTER.json (Sprint 39 deliverable 6) for the machine-readable inventory of 8 visual assets (icon16/32/48/128.png, icon512.png, icon-crops.png, icon-preview.png, logo.png) with SHA-256s and sizes. All asset provenance is owner-reported and unverified.

## 9. Conclusion

ChatGPT output ownership under the tool's terms is recorded but not independently verified. The Codex third-party-licence warning creates an unresolved risk. No per-file or per-block origin tracking exists. No clearance is claimed. Legal flags unchanged. Public distribution remains NO-GO.

---

## Closure-phase update (23 December 2026)

Re-verified Git metadata at starting remote HEAD `ebf39911...` (372 commits): no commit subject or trailer names ChatGPT/OpenAI/Copilot/Claude/GPT. ChatGPT use remains owner-reported only; no account records or prompt logs. OpenAI Terms output assignment ("if any") is a contractual term, not a copyright ownership conclusion. Codex third-party licence warning remains unresolved (LB-15). Sharing/Publication policy applicability remains unresolved (LB-17).
