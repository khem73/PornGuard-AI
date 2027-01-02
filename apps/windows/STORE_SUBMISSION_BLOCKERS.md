# Microsoft Store release gate — Windows app

This register distinguishes repository work from publisher-account tasks. A development certificate or green build is not a Store approval.

| Item | Current state | What closes it |
|---|---|---|
| Package signing for local test | Implemented in CI with an ephemeral self-signed certificate; signature is checked before artifact upload | Install the artifact on the target Windows device and verify install, launch, upgrade and uninstall |
| Production publisher identity | Open | Copy the exact Package/Publisher identity assigned after reserving the app in Partner Center. The development manifest identity must not be submitted |
| Public privacy policy | Open | Publish a stable public HTTPS policy URL that matches the actual Windows app data handling and include it in Partner Center |
| Support contact | Open | Supply a monitored support email or URL to display in the Store listing |
| Age rating | Open | Complete Partner Center's age-rating questionnaire truthfully for the exact Windows app and its features |
| Store artwork and screenshots | Open | Supply final correctly-sized logos and real screenshots from the tested build |
| WACK certification | Not run | Run Windows App Certification Kit on the final signed candidate and resolve or document all findings |
| Store certification | Not submitted | Upload the package under the correct Partner Center product identity and complete certification |
| AI model clearance | Open / intentionally disabled | Complete model and training-data rights/provenance evidence before including any model or advertising AI classification |

## Publisher-provided values required before Store submission

- Exact Package/Identity Name from Partner Center
- Exact Publisher value from Partner Center
- Public privacy policy URL
- Support contact email or support URL
- Completed age-rating questionnaire result
- Store listing metadata, screenshots and artwork

Do not guess these values or copy the development publisher string into the production manifest. The Store package identity must match the Partner Center reservation exactly.
