# PornGuard AI v0.17 — Distribution and Store Policy Assessment

Date: 17 December 2026
Status: **RESEARCH ONLY. No submission was made.**

## 1. Extension content assessment

- The extension interface is neutral. It does not display adult images or links.
- The bundled `rules/adult.json` contains domain strings only.
- Domain strings are not displayed to users as links to blocked destinations.
- The blocked page (`blocked.html`) contains neutral text.
- No external content provider is contacted at runtime except the original image host for local analysis.
- The model-free build returns `ai-unavailable` and performs no image fetch.

## 2. Microsoft Edge Add-ons policy

Source: Microsoft Learn, "Developer policies for the Microsoft Edge Add-ons website" (published 2026-07-24), section 2.7 Adult content:

"Your extension and associated data must not contain or display content that a reasonable person would consider pornographic or sexually explicit. For example, content is not allowed that contains nudity, graphic sex acts, or sexually explicit material, or that drives traffic to a pornography site."

Interpretation (ours, not Microsoft's):
- A blocker that stores domain strings and shows neutral block pages does not display pornographic content.
- The risk is whether the domain list or metadata is interpreted as "driving traffic" to pornography sites. Our reading is that blocking requests is the opposite, but this is untested with reviewers.
- Non-production builds are also prohibited. The current build must be stable and tested before submission.

Eligibility: **REQUIRES CLARIFICATION**.

## 3. Chrome Web Store policy

Source: Chrome Web Store Program Policies, "Mature & Sexually Explicit Material":

"We don't allow content that contains nudity, graphic sex acts, sexually explicit material, or content that drives traffic to commercial pornography sites."

Interpretation (ours):
- A content-blocking extension with neutral UI and no adult content is closer to permitted than a distributor.
- The same "drives traffic" wording creates review risk if a reviewer misreads the domain list.

Eligibility: **POLICY RISK / REQUIRES CLARIFICATION**.

## 4. Mozilla Add-ons

Mozilla's policy also restricts sexually explicit content and malware. A neutral blocker is generally closer to permitted, but each store applies its own review. Status: **POSSIBLE, with review risk**.

## 5. Alternative distribution

- Enterprise or managed deployment may be possible for organisations that want a content blocker. This avoids public store review but requires customer-managed installation.
- Sideloading is possible for development and testing only. It is not a public distribution route.
- No bypass of store restrictions is proposed.

## 6. Draft clarification request to Microsoft (not sent)

Subject: Clarification request for a content-blocking extension

Body (draft):
PornGuard AI is a browser extension intended to block access to unwanted adult websites and reduce exposure to unwanted images. It does not host, distribute, or provide access to adult content. It uses domain rules to block requests rather than to link users to destinations. Image analysis, where enabled, runs locally in the browser. It does not collect browsing history for advertising. A model-free development build exists for internal testing and is not intended for public listing.

Question: Can a properly tested content-blocking extension with a bundled domain-only blocklist qualify under the current Microsoft Edge Add-ons developer policy, provided it contains no adult imagery, no links to blocked destinations, and neutral block pages?

This draft is not sent.

## 7. Eligibility summary

- Microsoft Edge Add-ons: REQUIRES CLARIFICATION.
- Chrome Web Store: POLICY RISK / REQUIRES CLARIFICATION.
- Mozilla Add-ons: POSSIBLE, with review risk.
- Enterprise/managed: POSSIBLE.

No store has approved the product. No submission is made.