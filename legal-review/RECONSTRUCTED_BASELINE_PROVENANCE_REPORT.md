# Reconstructed Baseline Provenance Report

Date: 22 December 2026
Sprint: 39
Status: Evidence preparation only. Not legal advice. No ownership clearance claimed.

## 1. The reconstructed baseline commit

- SHA: 8e3b93315b2acc835de25b8ab791b7709a610150
- Date: 2026-12-15 09:10:11 +0530
- Author and committer: khem73 <atnkhem73@gmail.com>
- Subject: "v0.13.0 reconstructed baseline: extension from release ZIP"

## 2. Nature of the commit

This commit reconstructs a prior state of the extension from a release ZIP. It is the first commit in the repository history. All files present at this commit entered the repository through this reconstruction, not through individual commits with their own authorship and review history.

## 3. What this means for provenance

- The commit does not prove the identity of the original author of every file in the baseline.
- It does not establish when each file was originally written, or by whom.
- It does not record review or acceptance of the reconstructed code.
- Files in the baseline carry no per-file origin markers, no AI co-author trailers, and no contribution metadata.
- Subsequent commits (including the eight Freebuff commits and the 75 AI-marked commits) modify files that already existed in this baseline. The boundary between baseline code and later contributions is not recorded at line level.

## 4. Scope of the baseline

The baseline contains the extension source, tests, tools, and reports as they existed in the release ZIP. Subsequent commits added and modified these files. The current repository state is a layered result of: (a) the reconstructed baseline, (b) khem73-authored commits, (c) eight Freebuff-authored commits, and (d) 75 AI-marked commits.

## 5. Provenance categories

| Category | Definition | Status |
|---|---|---|
| Human-authored source | Code written by khem73 in commits after the baseline | Attributed by Git author metadata only; copyright ownership not established |
| AI-assisted source | Commits carrying AI co-author trailers (75) | Commit-level attribution only; no line-level provenance |
| Documentation | Report and markdown files | Mixed authorship; not individually tracked |
| Test code | Test files in tools/ | Mixed authorship; not individually tracked |
| Generated assets | Icons and logos | Owner-reported origin (ChatGPT); unverified |
| Unknown-origin reconstructed baseline material | All files present at commit 8e3b933 | Provenance unknown; cannot be attributed to a specific author or date |

## 6. Limitations

- No original authorship evidence exists for the baseline files beyond the reconstruction commit itself.
- No contractor, employee, or contributor records link the baseline code to a specific person.
- The reconstructed baseline may contain code written by third parties, AI tools, or the project owner at an earlier date, without attribution.
- Whether the baseline code reproduces third-party copyrighted or open-source code is NOT VERIFIED.

## 7. Implications for distribution

- The unknown-origin baseline material cannot be cleared for public distribution without further investigation.
- A clean-room replacement of the entire extension would remove this uncertainty but is a substantial engineering effort.
- At minimum, the baseline files that are still present and unmodified should be identified and reviewed before any distribution.

## 8. Conclusion

The reconstructed baseline commit is a single commit that introduced the entire prior state of the extension without per-file provenance. All files in it are of unknown individual origin. This is a standing provenance gap. Legal flags unchanged. Public distribution remains NO-GO.
