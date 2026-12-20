# Public Repository Model Exposure Report

## Findings

- The model blob (68eedc3934ac160fce68e2bd4336cfe17eef140b) exists in commit 8e3b933, tagged v0.14.1.
- That commit is contained in almost all local and remote branches.
- The default branch (master) contains the model.
- The model is present in these ZIP artifacts:
  - dist/pornguard-ai-0.12.0.zip
  - dist/pornguard-ai-0.13.0.zip
  - dist/pornguard-ai-0.14.0.zip
  - dist/pornguard-ai-0.14.1.zip
  - dist/pornguard-ai-v030.zip
  - dist/pornguard-ai-v031-dev.zip
  - dist/pornguard-ai-v031-hardened.zip
- Model-free preview and public-beta ZIPs do not contain the model.

## Safe remediation plan (owner approval required)

1. Stop shipping the model in future builds if not cleared.
2. Remove the model from source in a future commit.
3. Do not rewrite history or delete tags without owner approval.
4. Record affected refs in release notes.
5. Keep historical release integrity.

No force-push or history rewrite was performed.
