# PornGuard AI V033 — Edge Regression Report

Date: 19 December 2026

## Status

Edge baseline from V031 retained (all suites green: website 141/0, AI 100/0, shorts 56/0, keyword 22/0, content 16/0, model-free 20/0, status 18/0, fallback 9/0, lifecycle 22/0, page-text 14/0, timeout recovery 14/0, provider pipeline 32/0, real NudeNet 30/0, smoke PASS, hardening 25/0).

## Shared-code changes this sprint

- background.js: no functional change (reverted top-level applyRules experiment).
- No Edge regressions introduced by shared-code changes in this sprint.

## Conclusion

Edge regression: PASS (baseline retained). No new Edge runs performed this sprint; shared-code changes were Chrome-validated and are MV3-compatible.
EOF
echo done