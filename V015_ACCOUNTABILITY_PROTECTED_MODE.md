# v0.15 Future Feature Proposal: Accountability and Protected Mode

Date: 16 December 2026
Status: **feasibility proposal only. NOT STARTED. NOT TESTED. No code, setting,
permission or UI change is added in v0.15.**

---

## 1. Purpose and honest limits

Accountability features add friction and social support for a user who wants to
keep protection on. They are **not** a security boundary. A user with Windows
administrator rights, or with access to another browser or profile, can bypass
or remove an extension. The product must say this clearly and must never claim
tamper-proof protection.

---

## 2. Component design

### A. Accountability Center

One place in the options page showing:

- Protection status (on/off, AI ready, rule status, last update time).
- Trusted-person arrangement (configured or not, no contact details shown to
  anyone else).
- Managed settings (which changes need approval or a waiting period).
- Pending change approvals with expiry countdown.
- Recovery information (how to cancel a change, how to reset if the trusted
  person is unavailable).

All data stays on the local device in `chrome.storage.local`. Audit records are
minimal: time, event type ("sensitivity change requested"), outcome. No URLs,
page content, images or detection scores go into audit records.

### B. Trusted-person approval

Goal: a user can ask a trusted adult to approve an important protection change.

Design that works fully offline:

1. The user enables the option and sets a shared phrase or pairing code on the
   device.
2. For a change, the extension asks for a one-time approval code. The trusted
   person approves in person on the same device by entering the code or by
   confirming the request.
3. The approval is one-time and expires (for example 10 minutes). The request
   shows a clear ID, what will change, and a cancel button.
4. Recovery: the user can create a new pairing with the same trusted person, or
   disable the feature if recovery is allowed by the chosen policy (with a
   cooldown and a clear warning).

Remote approval needs a server or relay and a verified identity channel.
The extension cannot reliably verify who typed a code from another device.
Do not build remote approval without an approved service design and privacy
review. **Never collect or transmit the trusted person's permanent password.**
A one-time code is not a password and must be short-lived and single-use.

Feasibility: **feasible offline as accountability friction**; **not secure
against a determined user or administrator**.

### C. Long confirmation and cooldown

- The product already has a timer lock (15 minutes to 4 hours) and a typed
  long-sentence lock. Future work can add a cooldown after a lock ends: for
  example, protection stays on for 10 minutes after the timer expires before a
  change is allowed.
- Wording must explain: "This adds steps before a change. It is not a password,
  authentication or administrator security."

### D. Delayed change requests

Opt-in workflow for important changes (turning protection off, changing
sensitivity, clearing media memory, removing a trusted-person arrangement):

1. User requests the change.
2. Request becomes pending for a waiting period (for example 24 hours).
3. Trusted person approval where configured (one-time expiring approval).
4. Request expires after a fixed window (for example 72 hours) and can be
   cancelled at any time before approval.
5. Recovery and exceptions: an emergency "protection pause" is separate from
   changing settings and always expires; a documented recovery path prevents
   indefinite lockouts. Windows/Edge administrator policies are outside this
   mechanism.

Storage: one pending request object with type, requested time, expiry, state.
No background network calls.

### E. Administrator-managed Edge and Windows controls

Supported mechanisms that require the user or a Windows administrator to set up
policies (not the extension itself):

| Control | Mechanism | What it can do | Limits |
| --- | --- | --- | --- |
| Force-installed extension | Edge policy `ExtensionInstallForcelist` | Installs without user action; user cannot uninstall or turn off | On Windows not joined to Active Directory, forced install is limited to extensions listed on the Edge Add-ons site |
| Extension settings | Edge policy `ExtensionSettings` (`installation_mode: force_installed`, `update_url`) | Controls install and blocks removal | Needs the Edge Add-ons update URL or a managed update source |
| InPrivate restriction | Edge policy `InPrivateModeAvailability` | `1` disables InPrivate, `2` forces it | Browser-level; admin can change it |
| Guest mode restriction | Edge policy `BrowserGuestModeEnabled` (0) | Disables guest profile | Separate from InPrivate |
| Require extension for InPrivate | Edge policy `MandatoryExtensionsForInPrivateNavigation` | InPrivate navigation blocked unless listed extensions are allowed | Windows 11/Edge 139+; user must allow the extension in InPrivate |
| Standard Windows account | Windows user management | Separates daily user from administrator account | Outside the extension; admin can still change it |

The extension can read managed policy state only where the browser exposes it
(for example `chrome.storage.managed` when configured) and can show a status
line such as "Managed by your organisation: on". It **cannot** set these policies
itself. Policy names are from Microsoft Edge documentation checked on
16 December 2026; availability depends on Edge version and Windows edition.

### F. Prevent uninstall

Use only the supported policies above:

- A Windows administrator (or an organisation) can force-install and lock the
  extension through Edge policy.
- No secret anti-removal code, no hiding of extension functions, no
  unauthorised registry edits, no interference with other browsers or apps.
- A legitimate administrator must always be able to recover or remove it.
- The UI must state when protection is not locked by policy: "This protection
  can be turned off. An administrator-managed setup is not active."

### G. Unsupported browsers

An Edge extension cannot control Firefox, Safari, Chrome or another Edge profile
that does not have it installed. In the options/popup status area, show a clear
warning when protection is outside its supported environment:

- Show which browser is verified (Microsoft Edge on Windows, per README).
- Show a caution when the extension runs in an unsupported browser or when the
  protection state cannot be confirmed.
- Never claim to block or manage another browser unless a separately approved
  system integration exists.
- Detect as far as permitted (user agent / browser API availability), but state
  that the extension cannot know what other browsers the user opens.

---

## 3. Feasibility summary

| Component | Feasibility | Main dependency | Main risk |
| --- | --- | --- | --- |
| Accountability Center UI | High, local only | None | Confusing controls |
| Offline trusted-person code | Medium (friction, not security) | Local storage and UI | False sense of protection; code sharing |
| Remote trusted-person approval | Low without a service | Approved server/identity design | Privacy, cost, account data |
| Long confirmation and cooldown | High | Existing timer/lock code | Lockout annoyance |
| Delayed change requests | High, local only | Local scheduler/state | Pending state lost on browser reset |
| Managed Edge/Windows policies | High but external | Windows administrator / organisation | User may not control device |
| Prevent uninstall | Only through admin policy | Edge policy `ExtensionInstallForcelist` | Cannot be done by extension alone |
| Unsupported-browser warning | Medium | Browser detection limits | Cannot see other browsers |

No paid service is required for the offline parts. A remote trusted-person flow
would need a server, which needs separate approval, cost review and privacy
review.

---

## 4. Security, privacy and usability notes

- **Privacy:** keep everything local; no contact details sent anywhere; no
  permanent passwords; minimal audit records with a clear retention/clear action.
- **Recovery:** every lock or pending request needs a documented exit, or a
  legitimate user could be locked out for good. No indefinite lockouts.
- **Usability:** explain each step in plain words; show pending status and
  expiry; allow cancel; keep protection working during a pending change.
- **Accessibility:** keyboard reachable, no time pressure in dialogs, screen
  reader labels.
- **Threat model:** extension-level friction deters casual impulses, not a
  determined administrator. Documentation must say this.

---

## 5. Open decisions (before any implementation)

1. Offline trusted-person code only, or a future remote approval service?
2. Waiting period length and expiry defaults.
3. Which changes require approval (sensitivity, off switch, clearing memory)?
4. Recovery policy: who can reset a trusted-person arrangement?
5. Is the Accountability Center visible to all users or opt-in?
6. How to word the "not a security boundary" notice in the UI and store listing?

Until the user approves a separate plan, none of these features are built.
