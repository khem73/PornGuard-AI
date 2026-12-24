# GitHub Terms of Service D.6 — Freebuff contribution licence evidence

**Date checked:** 24 December 2026  
**Repository:** `khem73/PornGuard-AI`  
**Affected contribution window:** 20 December 2026  
**Review status:** Potential licence basis identified; qualified legal review required.  
**This memo does not close LB-12 or authorize distribution.**

## 1. Primary GitHub terms

GitHub's current Terms of Service state an effective date of **27 April 2026**.

Section D.6, "Contributions Under Repository License", states:

> Whenever you add Content to a repository containing notice of a license, you license that Content under the same terms, and you agree that you have the right to license that Content under those terms. If you have a separate agreement to license that Content under different terms, such as a contributor license agreement, that agreement will supersede.

Official source: https://docs.github.com/en/site-policy/github-terms/github-terms-of-service

Relevant page sections:
- Effective date: 27 April 2026.
- D.3, ownership and licence grants.
- D.5, public repository content.
- D.6, contributions under repository licence.

## 2. Repository facts verified

The eight audited commit snapshots have GitHub author and committer login `Freebuff`, with author/committer email `dev@freebuff.com`. The API records the affected commits on **20 December 2026**, after the current GitHub Terms effective date.

| Commit | Author/committer timestamp (UTC) |
|---|---|
| `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` | 2026-12-20 15:24:09 |
| `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d` | 2026-12-20 15:24:27 / 15:24:51 |
| `76764360d6692665f5b742b5e3a20ef249a61036` | 2026-12-20 16:11:13 |
| `ad6225a976bc53a4212e66ed57885b3eb0505a87` | 2026-12-20 15:27:54 |
| `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` | 2026-12-20 16:02:07 |
| `c3f337b622309ff516c0bf6e67e90d2adcd398d7` | 2026-12-20 15:29:56 |
| `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85` | 2026-12-20 16:02:18 |
| `fd1956bf553bc37dce17b557af4f2e467f7e0583` | 2026-12-20 15:25:05 |

The parent of the earliest audited commit is `f777aa24197a56f9b31db592962e944c85189dd7`. At that parent commit:
- Root `LICENSE` exists and is GNU AGPL-3.0.
- `extension/LICENSE` exists and is the same blob.
- Both files have Git blob SHA `be3f7b28e564e7dd05eaf59d64adba1a4065ac0e`.

This is direct repository evidence that a licence notice was present before the first audited Freebuff contribution was added.

## 3. Potential implication

On its face, Section D.6 may supply a contributor-side licence under the repository's AGPL-3.0 terms for content Freebuff added to this repository, without needing a separate signed assignment document.

That could provide a route to distribute the affected contributions under AGPL-3.0 if the Terms apply to the relevant account/user and no superseding agreement applies. A copyright assignment is not the only way to obtain distribution permission; a valid licence may be sufficient for the licensed use, subject to its conditions.

Freebuff's statement that it cannot produce a separate signed assignment or permission letter does **not by itself answer** whether the D.6 licence was already granted when the commits were added.

## 4. Questions a qualified reviewer must decide

Do not mark LB-12 closed until a qualified reviewer evaluates all of these:

1. Whether the GitHub Terms effective 27 April 2026 apply to the account/user that added each audited contribution on 20 December 2026.
2. Whether the GitHub identity `Freebuff` and the `dev@freebuff.com` account represent the relevant individual or legal entity, and whether the account was used as permitted by GitHub's account terms.
3. Whether the relevant content was added by that "User" to this repository while it contained the AGPL-3.0 licence notice.
4. Whether Freebuff had the rights or authority it represented it had under D.6 to license each contribution.
5. Whether a separate agreement, contractor arrangement, platform term, CLA, employment arrangement, or other superseding agreement exists.
6. Whether any part of the contribution was created by another person or tool/provider whose terms or ownership rules affect the ability to grant the licence.
7. Whether the AGPL-3.0 licence is sufficient for the intended distribution and whether the candidate's corresponding-source, notices, modification notices, and other licence conditions are met.

GitHub's Terms also state that users are responsible for content posted through their accounts and that a separate agreement may supersede D.6. Therefore, D.6 is not proof that every underlying creator or rights holder authorized the contribution if that representation was untrue or the account/user lacked authority.

## 5. AGPL distribution conditions remain separate

Even if D.6 is confirmed as a valid licence basis, the project must still satisfy the licence conditions applicable to conveying the covered work. Relevant AGPL-3.0 sections include:
- Section 4: verbatim copies and notices.
- Section 5: modified source versions, prominent modification/licence notices, and licensing the covered work as a whole.
- Section 6: conveying non-source forms and corresponding-source obligations.

Official licence text: https://opensource.org/license/agpl-3-0

The existing source archive and package mapping are technical evidence; they do not replace a qualified assessment of legal sufficiency.

## 6. Conclusion and decision

**Status: CONDITIONAL — QUALIFIED REVIEW REQUIRED.**

The repository and current GitHub Terms provide a materially stronger possible permission route than the earlier "no signed assignment found" analysis acknowledged. The project should obtain a focused review of Section D.6 before paying for or beginning a clean-room rewrite.

If the reviewer confirms that D.6 applies, that no superseding agreement exists, and that Freebuff had the authority represented by the Terms, record the precise scope of the AGPL-3.0 licence and assess the candidate's compliance. That may resolve the Freebuff code-distribution issue without a clean-room replacement.

If the reviewer cannot confirm the legal basis, keep LB-12 open and proceed with genuinely independent replacement or exclude the affected code.

No code was removed or changed by this memo. No release flag is changed. Public distribution remains unauthorized.
