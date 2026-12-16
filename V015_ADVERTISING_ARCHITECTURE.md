# v0.15 Advertising Architecture and Compliance Proposal

Date: 16 December 2026
Status: **design proposal only. No advertising code, SDK, provider or payment
account is added in v0.15. Nothing is integrated or purchased.**
Product model: **completely free and advertisement-supported.** No subscriptions,
no premium tiers, no payment gates, no paid protection features, no separate
paid AI engine, no mandatory AI API payment.

---

## 1. Principles

1. Protection is free and complete for every user. No feature is gated by ads.
2. Ads never change how blocking, blurring or AI detection work.
3. Ads appear only in the extension's own interface (options/about area,
   onboarding completion, optional popup footer) and on the official website.
4. No ads inside third-party websites the user visits.
5. No ads on blocking pages or protection-warning pages.
6. No behavioural advertising. Ads are contextual only.
7. Never send browsing history, visited URLs, scanned content, image data or AI
   detection results to an advertising provider.
8. If an ad fails, stalls or is blocked, protection continues normally.

---

## 2. Placement rules

| Place | Allowed? | Notes |
| --- | --- | --- |
| Options page, clearly marked "Support PornGuard AI" or "Sponsored" card | Yes | Below protection controls, never beside an on/off switch or a warning |
| About / accountability area | Yes | Labelled, static content |
| Onboarding last step after setup is complete | Yes, optional | Never before protection is on |
| Popup footer | Optional | Small text link or static card; never push a switch |
| Blocked screen or protection warning | **No** | Never distract from protection |
| Content script inside third-party pages | **No** | No DOM changes on visited sites |
| Inside a consent dialog or settings switch | **No** | Never mix ads with choices |
| Official product website | Yes | With a cookie/privacy notice if any tracking is used |

---

## 3. Technical design (future, not built)

- **Separate module.** One small module renders a sponsor slot. Protection code
  must not import it. A bug in the ad module cannot stop the worker, content
  script or offscreen document.
- **Packaged static sponsors first.** A direct sponsor card is a small image and
  link shipped in the package or fetched as data from our own site (same
  fail-safe rule as the block list). This keeps the Manifest V3 content security
  policy (`script-src 'self'`) and needs no remote script and no new permission.
- **Ad network option is harder.** A third-party ad iframe can need a wider
  `frame-src` policy, new host permission and privacy disclosure. Any such change
  needs separate approval and a store review. Remote scripts stay forbidden.
- **Failure isolation.** Use a timeout (for example 2 seconds). On timeout,
  empty answer or error, hide the slot and keep the rest of the page working.
  No retry storms and no blocking of settings controls.
- **Contextual only.** The request carries the placement name and page language.
  No user ID, no browsing category from visited sites, no cookies from browsing,
  no device fingerprint.
- **No ad in the AI path.** Ads cannot read model scores or media memory.
- **Frequency cap.** At most one ad unit per page view and no interstitials.

---

## 4. Microsoft Edge Add-ons requirements

From the Microsoft Edge Add-ons developer policies and publishing docs
(checked 16 December 2026):

| Requirement | Source | How this design meets it |
| --- | --- | --- |
| Collect personal information only when necessary and disclose data handling at install | Developer policies 1.5.1, 1.5.2 | No personal data collected for ads; contextual-only slot |
| Sharing user data with a third party needs opt-in consent | 1.5.3 | No user data shared with ad providers |
| Primary purpose must not be to get users to click ads; do not reduce visibility/quality of displayed ads | 1.10.3 | Protection is the single purpose; ads are small labelled cards |
| Interest-based advertising requires notice and an opt-out | 1.10.5 | Not used: no interest-based ads, no behavioural targeting |
| Privacy policy must be current and describe third-party services | 1.5.2, publish docs | Must be updated before any ad ships; today it says "no advertising" |
| Avoid disruptive ads, pop-ups and misleading prompts | Best practices | No pop-ups, no auto-play, no fake buttons |
| Request only necessary permissions | 1.6 / best practices | Static sponsor card needs no new permission |

**Important before launch:** `store/listing.md` and `store/privacy.html` today
state "no ads" and "no advertising". Both must be edited, and the Partner Center
data-use answers reviewed, in the release that first adds ads. Until then the
existing wording must stay true.

---

## 5. Privacy and legal requirements

Applicable rules depend on the provider and the countries served. A prudent
baseline:

- **GDPR / UK GDPR / ePrivacy:** contextual ads that use no personal data still
  need a clear notice. If a provider logs IP addresses or sets cookies, a
  consent banner and data processing agreement may be needed. Prefer a provider
  that does not set cookies in the extension context.
- **CCPA/CPRA:** a "Do Not Sell or Share" mechanism is not needed if no personal
  information is sold or shared; confirm with the provider contract.
- **Advertising standards:** label every paid placement clearly ("Sponsored" /
  "Ad"). No misleading claims, no adult content, no gambling or alcohol ads in
  a product used by minors. No fake download buttons.
- **Children and minors:** PornGuard AI may be used by minors. Keep sponsor
  content suitable and age-neutral.
- **Contract:** sponsorship agreement must state the payment, disclosure and
  content rules; record invoices and taxes.

This is not legal advice. Review is needed before the first paid placement.

---

## 6. Provider suitability checklist

| Criterion | Required answer |
| --- | --- |
| Contextual or non-personalised ads only | Yes |
| No cross-site tracking, no cookies or device IDs | Yes (preferred) |
| Can run as static creative or strict-CSP-safe card | Yes |
| No adult, gambling, alcohol or misleading creative | Yes |
| Data processing agreement and clear privacy terms | Yes |
| Payment terms, minimum payout and tax handling | Documented before approval |
| Failure does not affect extension function | Verified by design |

No provider is chosen or contacted in v0.15. Any choice needs user approval and
a legal/privacy review.

---

## 7. Revenue scenarios (illustrative only, not a forecast)

These numbers show the arithmetic. They are not market facts and no revenue is
guaranteed. Real fill rates and eCPM (earning per 1,000 impressions) must come
from provider quotes.

Assumptions for the table: one sponsor slot shown on the options page, seen
about twice per monthly active user (2 impressions per user per month); fill
rate 50%; click-through not counted. Operating cost ignored except the optional
domain (about 15 USD/year).

| Monthly active users | Impressions/month | Served at 50% fill | At 1 USD eCPM | At 3 USD eCPM | At 5 USD eCPM |
|---:|---:|---:|---:|---:|---:|
| 1,000 | 2,000 | 1,000 | 1 USD | 3 USD | 5 USD |
| 10,000 | 20,000 | 10,000 | 10 USD | 30 USD | 50 USD |
| 50,000 | 100,000 | 50,000 | 50 USD | 150 USD | 250 USD |
| 200,000 | 400,000 | 200,000 | 200 USD | 600 USD | 1,000 USD |

Direct sponsorship can add a fixed amount per month (illustrative example:
50 to 200 USD per sponsor per month for a clearly labelled card), but it needs
an audience first. Website display ads may earn more because users read pages,
but they need the same privacy and consent review.

Conclusion: with a small audience, advertising revenue is small. The project must
stay functional on free infrastructure and must not depend on ad income to keep
protection available.

---

## 8. Compliance checklist before any ad ships

1. User approves the advertising plan and the provider.
2. Privacy policy, store listing and Partner Center data-use answers updated.
3. Proof that no browsing data, URLs, images or AI results reach the ad provider.
4. Protection and blocking tests run with the ad module removed or failing.
5. Store listing sentence "no ads" replaced only in the release that adds ads.
6. Accessibility check: ad can be dismissed or ignored; layout does not break.
7. Legal/privacy review complete.
8. No ad on block pages, warning pages or third-party sites.

---

## 9. Out of scope for v0.15

- No ad code, widget, SDK, iframe, tracker or provider account.
- No change to permissions, CSP, privacy page or store listing.
- No revenue claim from this document.
