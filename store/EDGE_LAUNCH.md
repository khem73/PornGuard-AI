# PornGuard AI — current Edge submission status

This file replaces the obsolete launch checklist. Use only the model-free public beta materials on the release candidate branch.

## Canonical submission materials

- Store listing: `release/edge-addons/listing.md`
- Privacy policy: `release/edge-addons/privacy-policy.md`
- Support URL: https://github.com/khem73/PornGuard-AI/issues
- Privacy policy URL: https://github.com/khem73/PornGuard-AI/blob/release/v037-edge-production-candidate/release/edge-addons/privacy-policy.md

## Current product scope

The public beta provides packaged site rules, URL/title keyword rules, user-configured rules, and selected feed-hiding behaviour. It does not include an image or video analysis model. Do not use legacy listing text, screenshots, or test instructions that claim otherwise.

## Technical verification

Run the repository's Public Beta CI workflow and use its generated artifact and manifest. For browser smoke testing, use synthetic test fixtures and safe, owner-controlled test pages. Do not use real restricted-content destinations as test instructions.

## Remaining external and owner gates

1. Microsoft policy clarification is still required; internal review cannot guarantee store acceptance.
2. The previous website-acceptance run was blocked by the environment's corporate proxy configuration. It needs a clean supported test environment.
3. Publisher/developer identity and contact details must be copied from the actual Partner Center publisher account.
4. The project owner must review the exact generated ZIP and listing before submitting.

No store submission is authorized by this document. A passing CI run is not store approval.
