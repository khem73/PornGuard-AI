# PornGuard AI — current release checklist

**This document supersedes the older model-backed release checklist.** The current candidate is 0.15.0 Model-Free Public Beta, not the earlier NudeNet/ONNX build.

## Current engineering candidate

- Version: 0.15.0
- Exact PR candidate ZIP SHA-256: 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972
- ZIP file count: 47
- Exact PR CI run #76: all steps passed.
- Package inspection: 39/39.
- Negative artifact tests: 16/16.
- Background tests: 33/33.
- Signed-update tests: 24/24.
- Public-profile required-file tests: 83/83.
- Model-free build tests: 56/56.
- SHA-256 verification: passed.

## Product claims allowed for this candidate

- Packaged adult-domain blocking and URL-keyword blocking.
- Custom website block/allow rules.
- User-configured URL, page-title and visible-text keyword rules.
- AI image and video detection are unavailable.
- Unchecked images and videos are not safe verdicts.
- Remote block-list updates are disabled.

Do not reuse the old AI/NudeNet listing, screenshots, permissions or privacy promises.

## Remaining release conditions

- [x] Automated exact-ZIP acceptance in stable Edge and Chrome: 25/25 checks passed in each browser for the exact SHA-256 above. Manual user-experience testing of optional title/visible-text keyword flows remains.
- [ ] Final privacy-policy URL hosted and verified.
- [ ] Eligible release operator supplies accurate publisher identity, postal address, support contact and dedicated privacy-request contact.
- [ ] Eligible release operator personally reviews and completes Partner Center declarations, including data use, permissions, publisher type and trader/non-trader status.
- [ ] Review exact-package third-party notices, contributor attribution and source-provenance conditions; retain all historical attribution and Git history.
- [ ] Resolve rights to any historical model/training data before including an AI model in a future package. This model-free ZIP contains no model weights or training data.
- [ ] Eligible adult release operator reviews the final ZIP, listing and privacy policy and personally authorizes any store submission.

## Decision

**Engineering validation: PASS for the exact PR candidate ZIP. Public distribution: NOT AUTHORIZED by this checklist.**

A CI pass does not establish legal clearance, store approval, real-world AI accuracy or interactive browser acceptance.
