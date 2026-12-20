# Public Repository Model Exposure Report

## Reproducible inventory

Affected commit: 8e3b933 ("v0.13.0 reconstructed baseline: extension from release ZIP").
Affected blob: 68eedc3934ac160fce68e2bd4336cfe17eef140b (extension/models/nudenet-320n.onnx).
Affected tag: v0.14.1.
Affected branches: all local and remote branches contain commit 8e3b933, including master and the default branch (origin/HEAD -> feature/v031-acceptance-hardening).
Affected downloadable ZIPs: listed below.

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

## Removing from a new ZIP vs removing from Git history

Removing the model from a new ZIP means the new package does not contain the file. It does not remove the model from public Git history or old release artifacts. Anyone can still find the model in old commits, tags, and ZIPs. Removing from Git history requires rewriting commits, which changes all downstream refs and can break clones. This requires owner approval.

## Safe remediation plan (owner approval required)

1. Stop shipping the model in future builds if not cleared.
2. Remove the model from source in a future commit.
3. Do not rewrite history or delete tags without owner approval.
4. Record affected refs in release notes.
5. Keep historical release integrity.

No force-push or history rewrite was performed.
