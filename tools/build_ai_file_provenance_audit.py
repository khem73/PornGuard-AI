#!/usr/bin/env python3
"""Conservative per-file provenance inventory for active and all fetched refs.

Git metadata can identify marked commits and email-address metadata, but cannot
reconstruct line-level authorship, prove a human's identity, or establish
copyright ownership. Assistant attribution is separately scoped to the
documented remediation branch and must not be generalized to other refs.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMEDIATION_BASE_COMMIT = "5075e9010ceecd4d924664d651b47e02c1b268f5"

ASSISTANT_GENERATED_PATHS = {
    ".github/workflows/today-blocker-remediation.yml",
    "tools/build_curated_only_public.py",
    "tools/curated_only_candidate_test.py",
    "tools/build_ai_file_provenance_audit.py",
    "legal-review/LB12_GITHUB_REPOSITORY_LICENSE_ANALYSIS.md",
    "FINAL_MASTER_BLOCKER_REGISTER.json",
    "FINAL_PUBLIC_DISTRIBUTION_GO_NO_GO.md",
    "TODAY_REMEDIATION_STATUS.md",
}

ASSISTANT_COMMITS = {
    "c71d17497f77fdd2d4c80ce7fe68e6a5869a43fe": "initial curated-only candidate builder",
    "21f7f084160a1925e826120244e55f1d57dcf1fa": "candidate builder correction",
    "66f6cdc771c448f5b416caa8db2a6c904a063fa5": "model-status exclusion and profile correction",
    "57ac2b355e029839ae3410d28c163b160226c8b2": "exact-package test harness",
    "46af49cde67cdeccc599985b1b31f2ceef8ee6f7": "test import-path correction",
    "6ba4ec3966bc85404b2269d08dc22556bc8d4412": "initial remediation CI workflow",
    "78ee5d2fd8423b3ce647dcbfa319b4c45e7da65d": "notices-template syntax correction",
    "6a2c4b97714c5e27c36d9878355d181fc58e8b7b": "Git-history provenance audit script",
    "46291df97c4f109ec13f7afa167f4b2973d404f8": "assistant provenance annotations",
    "82794fb49054d9a6431cd3e027831d1d056526ca": "provenance CI integration",
    "11f0f8868c4b77ab3588dbca7c7c5a471f0c0b62": "CI compile-command and workflow note correction",
    "07a8ca896edc1661205aab5ca8d76ab31a507e7d": "model settings section removal correction",
    "74c9cd25a19fcc3518695957fded20b511dc4ed4": "packaged blocklist source exclusion attestation",
    "581a3f89dcc9b016dba00dd127e9c61dc09766b7": "raw-byte curated source provenance hashing",
    "90f8c702066f65baa106db63a74b9f801edbc4c5": "exact-byte package test correction",
    "5e6088110296f3c36f60a0be26a14fb9f2222625": "candidate modification notice correction",
}

AI_PATTERNS = [
    ("codebuff_coauthor", re.compile(r"co-authored-by:\s*codebuff\b", re.I)),
    ("freebuff_coauthor", re.compile(r"co-authored-by:\s*freebuff\b", re.I)),
    ("buffy_coauthor", re.compile(r"co-authored-by:\s*buffy\b", re.I)),
    ("generated_with_codebuff", re.compile(r"generated with\s+codebuff\b", re.I)),
    ("generated_with_freebuff", re.compile(r"generated with\s+freebuff\b", re.I)),
    ("generated_with_buffy", re.compile(r"generated with\s+buffy\b", re.I)),
    ("chatgpt_marker", re.compile(r"\bchatgpt\b|\bopenai\b", re.I)),
    ("codex_marker", re.compile(r"\bcodex\b", re.I)),
    ("claude_marker", re.compile(r"\bclaude\b", re.I)),
]

ROOT_BASELINE_HINTS = ("reconstructed baseline", "baseline: extension from release zip")
SOURCE_EXTENSIONS = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".py", ".html", ".css", ".json"}
TEST_HINTS = ("test", "spec", "acceptance")
DOC_EXTENSIONS = {".md", ".rst", ".txt", ".adoc"}
ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico", ".woff", ".woff2"}


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.stdout


def classify_path(path: str) -> str:
    p = Path(path)
    lower = path.lower()
    if p.suffix.lower() in DOC_EXTENSIONS:
        return "documentation"
    if p.suffix.lower() in ASSET_EXTENSIONS or lower.startswith(("assets/", "icons/")):
        return "asset"
    if any(hint in lower for hint in TEST_HINTS) or (lower.startswith(("test/", "tests/", "tools/")) and "test" in lower):
        return "test_or_tooling"
    if p.suffix.lower() in SOURCE_EXTENSIONS:
        return "source_or_configuration"
    return "other"


def commit_paths(sha: str) -> list[str]:
    return [
        item.strip()
        for item in git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root", sha).splitlines()
        if item.strip()
    ]


def analyze_scope(
    commit_shas: list[str],
    root_shas: set[str],
    scope_name: str,
    active_commit_index: dict[str, int],
    remediation_base_index: int | None,
) -> dict:
    by_file: dict[str, list[dict]] = defaultdict(list)
    ai_commit_set: set[str] = set()
    freebuff_commit_set: set[str] = set()
    assistant_entries: list[dict] = []
    explicit_assistant_count = 0
    path_assistant_count = 0

    for sha in commit_shas:
        raw = git("show", "-s", "--format=%H%x1f%ae%x1f%cI%x1f%s%n%b", sha)
        lines = raw.splitlines()
        if not lines:
            continue
        header = lines[0].split("\x1f", 3)
        if len(header) != 4:
            raise RuntimeError(f"Unexpected Git metadata header for {sha}")
        commit_sha, author_email, committer_date, subject = header
        body = "\n".join(lines[1:])
        combined = subject + "\n" + body
        email_lower = author_email.strip().lower()

        markers = [name for name, pattern in AI_PATTERNS if pattern.search(combined)]
        is_freebuff_account = email_lower == "dev@freebuff.com"
        if markers:
            ai_commit_set.add(commit_sha)
        if is_freebuff_account:
            freebuff_commit_set.add(commit_sha)

        paths = commit_paths(commit_sha)
        explicitly_annotated = commit_sha in ASSISTANT_COMMITS

        # Path-based assistant attribution only applies to commits in the
        # active remediation branch after its documented base. The all-refs
        # report uses the same active-branch index, never stale-branch matches.
        active_index = active_commit_index.get(commit_sha)
        path_match = (
            remediation_base_index is not None
            and active_index is not None
            and active_index > remediation_base_index
            and bool(ASSISTANT_GENERATED_PATHS.intersection(paths))
        )
        assistant_generated = explicitly_annotated or path_match
        if explicitly_annotated:
            explicit_assistant_count += 1
        elif path_match:
            path_assistant_count += 1

        if assistant_generated:
            assistant_entries.append({
                "commit": commit_sha,
                "tool": "ChatGPT/OpenAI assistant",
                "scope": ASSISTANT_COMMITS.get(
                    commit_sha,
                    "branch-scoped path attribution: " + ", ".join(sorted(ASSISTANT_GENERATED_PATHS.intersection(paths))),
                ),
                "attribution_method": (
                    "explicit commit annotation" if explicitly_annotated
                    else "isolated remediation-branch file attribution"
                ),
                "author_metadata_note": "Git author metadata does not identify the assistant tool; attribution is based on explicit work records and the scoped remediation branch.",
            })

        entry = {
            "commit": commit_sha,
            "commit_date": committer_date,
            "subject": subject,
            "author_class": "freebuff_dev_account" if is_freebuff_account else "other_git_account",
            "ai_tool_markers": markers,
            "ai_marked_commit": bool(markers),
            "assistant_generated_commit": assistant_generated,
            "reconstructed_root_commit": commit_sha in root_shas,
        }
        for path in paths:
            by_file[path].append(entry)

    files = []
    for path, history in sorted(by_file.items()):
        first = history[0]
        if first["reconstructed_root_commit"] and any(h in first["subject"].lower() for h in ROOT_BASELINE_HINTS):
            introduction = "RECONSTRUCTED_BASELINE_ORIGIN_UNKNOWN"
        elif first["author_class"] == "freebuff_dev_account":
            introduction = "FREEBUFF_DEV_ACCOUNT_AUTHORED; identity and separate terms still require review"
        elif first["assistant_generated_commit"]:
            introduction = "CHATGPT_ASSISTANT_GENERATED_IN_REMEDIATION_BRANCH; owner requested the patch; line-level granularity unknown"
        elif first["ai_marked_commit"]:
            introduction = "AI_TOOL_MARKED_INTRODUCTION_COMMIT; exact generated lines unknown"
        else:
            introduction = "ORIGIN_NOT_ESTABLISHED_BY_GIT_METADATA"

        ai_touches = [x for x in history if x["ai_marked_commit"]]
        freebuff_touches = [x for x in history if x["author_class"] == "freebuff_dev_account"]
        assistant_touches = [x for x in history if x["assistant_generated_commit"]]
        files.append({
            "path": path,
            "category": classify_path(path),
            "first_seen_commit": first["commit"],
            "first_seen_date": first["commit_date"],
            "introduction_assessment": introduction,
            "ai_marked_commit_touch_count": len(ai_touches),
            "freebuff_account_touch_count": len(freebuff_touches),
            "chatgpt_assistant_touch_count": len(assistant_touches),
            "touching_commit_count": len(history),
            "ai_marked_commits": [x["commit"] for x in ai_touches],
            "freebuff_account_commits": [x["commit"] for x in freebuff_touches],
            "chatgpt_assistant_commits": [x["commit"] for x in assistant_touches],
            "line_level_origin": "NOT_RECOVERABLE_FROM_GIT_COMMIT_METADATA",
        })

    return {
        "scope": scope_name,
        "commit_count": len(commit_shas),
        "file_count": len(files),
        "ai_marked_commit_count": len(ai_commit_set),
        "freebuff_dev_account_commit_count": len(freebuff_commit_set),
        "files_touched_by_ai_marked_commits": sum(1 for item in files if item["ai_marked_commit_touch_count"]),
        "files_touched_by_freebuff_dev_account": sum(1 for item in files if item["freebuff_account_touch_count"]),
        "files_touched_by_chatgpt_assistant": sum(1 for item in files if item["chatgpt_assistant_touch_count"]),
        "reconstructed_baseline_files": sum(1 for item in files if item["introduction_assessment"] == "RECONSTRUCTED_BASELINE_ORIGIN_UNKNOWN"),
        "assistant_generated_commit_count": len(assistant_entries),
        "assistant_explicit_commit_annotation_count": explicit_assistant_count,
        "assistant_branch_path_attribution_count": path_assistant_count,
        "known_assistant_generated_commits": assistant_entries,
        "files": files,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="dist/ai-file-provenance-audit.json")
    args = parser.parse_args()

    active_commits = [x.strip() for x in git("rev-list", "--reverse", "HEAD").splitlines() if x.strip()]
    all_refs_commits = [
        x.strip() for x in git("rev-list", "--all", "--reverse", "--date-order").splitlines() if x.strip()
    ]
    if not active_commits or not all_refs_commits:
        raise RuntimeError("Git history is unavailable; refusing to create an empty provenance report.")
    if REMEDIATION_BASE_COMMIT not in active_commits:
        raise RuntimeError("Remediation base commit is not in the checked-out branch ancestry.")

    active_roots = set(x.strip() for x in git("rev-list", "--max-parents=0", "HEAD").splitlines() if x.strip())
    all_refs_roots = set(x.strip() for x in git("rev-list", "--max-parents=0", "--all").splitlines() if x.strip())
    active_index = {sha: index for index, sha in enumerate(active_commits)}
    remediation_base_index = active_index[REMEDIATION_BASE_COMMIT]

    active = analyze_scope(
        active_commits,
        active_roots,
        "active_remediation_branch_ancestry",
        active_index,
        remediation_base_index,
    )
    all_refs = analyze_scope(
        all_refs_commits,
        all_refs_roots,
        "all_commits_reachable_from_fetched_refs",
        active_index,
        remediation_base_index,
    )

    output = {
        "schema_version": 2,
        "status": "ENGINEERING_PROVENANCE_EVIDENCE_ONLY",
        "repository": "khem73/PornGuard-AI",
        "head_commit": git("rev-parse", "HEAD").strip(),
        "fetched_ref_names": git("for-each-ref", "--format=%(refname)").splitlines(),
        "history_scopes": {
            "active_remediation_branch": active,
            "all_fetched_refs": all_refs,
        },
        "identity_limits": [
            "The all-fetched-refs scope includes commits reachable from refs actually present in this CI checkout; missing or deleted remote refs cannot be reconstructed.",
            "The active-branch scope is the ancestry of the checked-out remediation branch HEAD.",
            "Git author and committer fields are metadata and do not prove which person or service pushed a commit.",
            "A Freebuff developer-account author field does not identify the human or agent controlling the account.",
            "AI co-author/generated-with markers indicate tool attribution at commit level, not the exact lines generated.",
            "A file touched by an AI-marked commit is not thereby proven to be wholly AI-generated.",
            "Reconstructed baseline files have unknown pre-reconstruction origin.",
            "This report does not establish copyright ownership, licence permission, or human review.",
            "Assistant path attribution is restricted to documented assistant-created files on the isolated remediation branch after its base commit.",
            "Line-level source origin cannot be reconstructed from commit metadata alone.",
        ],
    }

    output_path = ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    summary = {
        "head_commit": output["head_commit"],
        "active_branch": {k: v for k, v in active.items() if k not in {"files", "known_assistant_generated_commits"}},
        "all_fetched_refs": {k: v for k, v in all_refs.items() if k not in {"files", "known_assistant_generated_commits"}},
        "fetched_ref_count": len(output["fetched_ref_names"]),
        "output": str(output_path.relative_to(ROOT)),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
