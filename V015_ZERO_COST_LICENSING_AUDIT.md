# v0.15 Zero-Cost Architecture and Licensing Audit

Date: 16 December 2026
Base release: v0.14.1 (`dist/pornguard-ai-0.14.1.zip`, SHA-256
`e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`)
Status: **audit only. No dependency, model, threshold or package file was changed.**
This is an engineering audit, not legal advice. Items marked **PROFESSIONAL REVIEW**
need a qualified person before a paid or wider public launch.

---

## 1. What was inspected

| Source | What it showed |
| --- | --- |
| `LICENSE` | GNU AGPL-3.0 for the project |
| `NOTICE.md` | Current third-party credits and claimed licences |
| `extension/manifest.json` | 4 permissions, `<all_urls>`, no remote code, CSP `wasm-unsafe-eval` |
| `extension/vendor/ort/` | ONNX Runtime Web 1.31.1 files (pinned in `build.py`) |
| `extension/models/nudenet-320n.onnx` | Model SHA-256 `c15d8273…` |
| `extension/rules/adult.json`, `blocklist-meta.json` | 501,245 domains in 502 rules from two free lists |
| `extension/blocklist.txt`, `blocklist.txt` | 150 curated domains, written for this project |
| `requirements.txt` and the Python imports | nudenet, flask, pillow, requests, numpy; tools also use cv2, onnxruntime, websockets |
| `build.py`, `DEPLOY_FREE.md`, `store/listing.md` | Build downloads, free hosting plan, store text |
| Upstream web sources | NudeNet repository licence and issue #198; PyPI metadata; Microsoft Edge Add-ons policies |

No paid service key, paid API, analytics SDK or remote script was found in the
extension. `background.js` `REMOTE_BLOCKLIST_URL` is empty in v0.14.1.

---

## 2. Shipped package inventory (the 30 files in the ZIP)

| Item | Licence found | Duty / finding | Status |
| --- | --- | --- | --- |
| PornGuard AI code and icons | AGPL-3.0 (project) | Source must stay available under AGPL-3.0 to anyone who receives the extension. | VERIFIED |
| `models/nudenet-320n.onnx` | NudeNet GitHub repository is **AGPL-3.0**. PyPI package metadata says **MIT**. The model is based on Ultralytics YOLOv8n (Ultralytics licence is AGPL-3.0). GitHub issue #198 (July 2026, open) asks for exact clarification of the bundled `320n.onnx` licence. | Keeping the extension AGPL-3.0 is the safe choice. The PyPI/MIT statement does not clearly cover the weights. Distribution with advertising revenue must be reviewed before launch. Do not silently replace the model. | **PARTIALLY VERIFIED / PROFESSIONAL REVIEW** |
| ONNX Runtime Web 1.31.1 (`vendor/ort/*`) | MIT (upstream microsoft/onnxruntime; stated in `NOTICE.md`) | MIT requires the copyright and licence notice to travel with copies. The ZIP does **not** contain `LICENSE` or `NOTICE.md`. | **FINDING: add licence notices to the package in an approved future release** |
| `rules/adult.json` (501,245 domains) | StevenBlack/hosts porn-only (**MIT**, with upstream list credits) + oisd nsfw (**GPL-3.0**) | Attribution and source availability are needed. `NOTICE.md` has the credits in the repo, but the credits are not inside the ZIP. GPL-3.0 data joins an AGPL-3.0 work, so the combined work stays AGPL-3.0. No fee is due. | **PARTIALLY VERIFIED: keep credits with the distributed package** |
| `blocklist.txt` (150 domains) | Written for this project, AGPL-3.0 | Domain facts, no third-party creative work found. | VERIFIED |
| Fonts | None shipped; system fonts are used | No font licence inside the package. | VERIFIED |
| Other JS libraries | None in the package (own modules only) | No npm dependency ships. | VERIFIED |

**Key finding:** v0.14.1 is not changed by this audit. A future release should
include a short `THIRD_PARTY_NOTICES` file in the package (or a link to it from
the store listing) so the MIT and attribution notices travel with the ZIP. This
is a documentation/packaging item for an approved release, not a threshold or
model change.

---

## 3. Development-only dependencies (not in the shipped ZIP)

| Package | Used by | Licence (as published) | Ships? | Note |
| --- | --- | --- | --- | --- |
| `nudenet` (>=3.4) | `detector.py`, parity tools | PyPI metadata MIT; GitHub repo AGPL-3.0 | No | Licence conflict noted above. The extension does not use this package; it runs the ONNX file directly. |
| `numpy` | detector, tools, eval | BSD-3-Clause | No | Permissive. |
| `pillow` | detector, tests | HPND (permissive) | No | Permissive. |
| `flask` / `werkzeug` | desktop `server.py` only | BSD-3-Clause | No | Not used by extension. |
| `requests` | `server.py`, `supervise.py` | Apache-2.0 | No | Not used by extension. |
| `onnxruntime` | tests and eval tools | MIT | No | Test-only Python package. |
| `opencv-python` (`cv2`) | parity tests, eval tools | Apache-2.0 (OpenCV); wrapper is MIT | No | Test-only. Not listed in `requirements.txt` today. |
| `websockets` | browser test tools | BSD-3-Clause | No | Test-only. Not listed in `requirements.txt` today. |
| Bun | test runner and JS tests | MIT | No | Test-only. |

**Finding:** `requirements.txt` covers the old desktop mode, but the test tools
also need `onnxruntime`, `opencv-python` and `websockets`. This does not affect
the extension package. A future approved docs change can update the setup notes.

---

## 4. AGPL-3.0 obligations

1. **Distribution.** The extension ships the NudeNet model and GPL-3.0 domain
   data. Keeping the whole extension under AGPL-3.0 is consistent with both.
   When the ZIP is distributed, the corresponding source (this repository) must
   be available to recipients. The store listing should link to the source.
2. **Modified versions.** Anyone who shares a changed extension must also share
   its source under AGPL-3.0.
3. **Network use (AGPL section 13).** If a modified version is offered as a
   network service, its source must be offered to remote users. Today the
   extension is local-first and has no server. A future website that offers the
   extension download or hosted features should include a source link.
4. **Appropriate legal notices.** AGPL asks interactive interfaces to show the
   licence notice and warranty disclaimer where applicable. The current UI shows
   privacy and about text but no licence notice. **PROFESSIONAL REVIEW** whether
   the About/options page needs an explicit licence line before a wider launch.
5. **No commercial licence fee is required today.** Nothing in the current
   dependency set forces a paid licence. The model's exact weight licence is the
   one point that needs written clarification before monetisation.

---

## 5. Cost audit

| Item | Cost today | Type | Decision needed |
| --- | --- | --- | --- |
| Local AI model and ONNX Runtime Web | 0 | Free, local | None |
| Block lists (StevenBlack, oisd) | 0 | Free, local | Keep credits |
| Microsoft Edge Add-ons store | 0 | Free | None |
| Google Chrome Web Store | 5 USD once, not used | Optional | Approve only if Chrome work starts |
| Privacy policy / block list hosting | 0 on GitHub Pages, Cloudflare Pages or Netlify free tier | Free tier, optional | Free account only |
| Domain name (optional, for a product site) | about 10 to 15 USD per year | Optional | Requires approval |
| Support email | 0 on a free mailbox | Free | None |
| Cloud AI API / GPU / database / paid server | 0 (none exists) | Not used | No purchase without approval |
| Advertising provider | No provider chosen | Future | Needs the separate compliance review in `V015_ADVERTISING_ARCHITECTURE.md` |

**Recurring operating cost today: 0 USD.** The only unavoidable future optional
cost is a domain name if the product website uses a custom address. Free hosting
tiers can change limits or terms, so the site must keep a static copy in the
package or repository.

---

## 6. Paid API and hosting dependencies

- No paid API, cloud inference, analytics or authentication service is used.
- The extension works fully offline. Blocking rules and the model ship inside
  the package.
- The optional remote block list is a static JSON data file on free hosting. It
  does not send user data. If hosting fails, the packaged list still works.
- All AI inference stays on the device. This must remain true in v0.15 and in
  the advertising plan.

---

## 7. Action list (not executed now)

1. **Before monetisation:** get written legal clarification of the
   `nudenet-320n.onnx` weight licence (AGPL-3.0 vs PyPI MIT metadata) and of
   advertising use. **PROFESSIONAL REVIEW**
2. **Before the next public package:** add third-party notices (ONNX Runtime
   MIT, StevenBlack attribution, oisd GPL-3.0, NudeNet AGPL-3.0) inside the
   distributed material or link them clearly from the store listing.
3. **Before adding Chrome:** record the 5 USD one-time fee as the only store cost.
4. **Documentation:** add `onnxruntime`, `opencv-python` and `websockets` to the
   test setup notes.
5. **Do not** change the model, thresholds, categories or shipped files without
   a separate approved release.
