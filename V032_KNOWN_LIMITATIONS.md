# PornGuard AI V032 — Known Limitations

Date: 19 December 2026

1. NudeNet model weight licence unresolved. Model-backed package is personal-testing only. Public distribution of model-backed package blocked.
2. AI accuracy (precision/recall/FPR/FNR) not measured. No labelled dataset available.
3. Shorts/Reels live-service compatibility unverified (PARTIAL status).
4. Chrome validation: some suites had timing-related failures/crashes under load (lifecycle 10/1, content 13/3, shorts/website crashed).
5. Remote blocklist updates disabled (no signed updates implemented).
6. Credentialed fetch sends cookies to image origin (documented accepted risk).
7. <all_urls> host permission required (documented accepted risk).
8. blocked.html web-accessible (documented minor).
9. ORT supply-chain hash not independently verified (documented theoretical).
10. Model-free build has no AI image detection.
EOF
echo done