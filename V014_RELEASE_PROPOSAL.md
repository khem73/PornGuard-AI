# v0.14 Release Version Proposal

Date: 15 December 2026
State: approved and implemented as release `0.14.1` on 15 December 2026.
This file is kept as the proposal record. See `V0141_PARITY_INVESTIGATION.md`
and `V0141_RELEASE_AUDIT.md` for the implemented result. Existing ZIPs are
preserved.

---

## 1. Recommendation

**Propose version `0.14.1` for the next package.**

Reason: `dist/pornguard-ai-0.14.0.zip` is a preserved existing release. It
contains the policy split and the earlier rules fixes, but it does **not** contain
commits 4 to 6:

- invalid-score and corrupted-memory hardening;
- popup and options protection-status corrections;
- hidden-banner and keyboard-accessibility UI fixes;
- new browser evidence and tests.

Use a patch release, not `0.15.0`, because there is no new model, category,
platform or feature. The roadmap keeps `0.15.0` for measured AI quality.

## 2. Version values and files after approval

| Item | Current | Proposed for 0.14.1 |
| --- | --- | --- |
| `extension/manifest.json` `version` | `0.14.0` | `0.14.1` |
| Package file | `dist/pornguard-ai-0.14.0.zip` (keep) | New `dist/pornguard-ai-0.14.1.zip` |
| Package file count | 30 | Expected 30; check with `build.py check` and `build.py zip` |
| Model file | `nudenet-320n.onnx`, SHA-256 `c15d8273...11f0f` | Same file and hash |
| Permissions | `storage`, `declarativeNetRequest`, `alarms`, `offscreen` | Same; no change |
| Model, categories, platforms | Unchanged | Unchanged |

Do **not** overwrite `dist/pornguard-ai-0.14.0.zip` or any earlier ZIP. Do not
rename them. Record the new ZIP SHA-256 after the build.

## 3. Changelog implications

The existing `CHANGELOG.md` section `0.14.0` stays as the record of the 0.14.0
package. Commit 6 adds a top section `0.14.1 (proposed, not packaged)` with the
changes from commits 4, 5 and 6, the reason for each change and its test evidence.
When the release is approved:

1. Change `extension/manifest.json` version to `0.14.1`.
2. Change the changelog heading from `0.14.1 (proposed, not packaged)` to
   `0.14.1 - <release date>`.
3. Run `python build.py check`, `python build.py zip`.
4. Rerun the Edge smoke test on the 0.14.1 package or unpacked copy.
5. Record the new ZIP SHA-256 and file count.
6. Commit the version bump and final changelog separately from this audit commit.

## 4. Release conditions before upload

Required before a 0.14.1 package is called ready:

- User reviews this audit and the screenshots.
- User approves the version bump and ZIP build.
- No new ZIP exists until that approval.

Known limits that remain after 0.14.1:

- Chrome is NOT TESTED. Only Edge 159.0.4402.55 is verified.
- AI precision and recall are NOT MEASURED. No accuracy claim is allowed.
- Known parity border case `suggestive-tall.jpg [low]` remains.
- Real social feed blur and real store install/update are NOT TESTED.
- Rules-unavailable screenshot uses a synthetic storage state. The real rule
  refusal path is verified separately.

## 5. Why not other versions

| Option | Reason not chosen |
| --- | --- |
| Reuse or overwrite `0.14.0` | The preserved 0.14.0 ZIP is an existing release. Replacing it would make two different packages share one version and hash record |
| `0.14.0` with a second ZIP name | Confusing for stores and users. Same version should mean same package bytes |
| `0.15.0` | Signals new measured AI quality per the roadmap. No quality measurement was done and no new feature was added |
| `1.0.0` | Store release gate is not met: Chrome not tested, quality not measured, real feed not seen |
