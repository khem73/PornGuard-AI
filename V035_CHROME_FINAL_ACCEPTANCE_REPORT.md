# V035 Chrome Final Acceptance Report

- Browser: Google Chrome 159.0.8154.113
- OS: Windows 11
- ZIP SHA-256: f3379fc84eec20495cd44b4d3f1a6a487fbe0012d25b3a3a1b7b1849386c14a8
- Commit: 5c4c27b488d58176ada80eddd59966b393c51263

Commands and results:
- `python build.py check --profile public`: PASS, exit 0
- `python build.py zip --profile public`: PASS, exit 0
- Manual CDP load of extracted ZIP: PASS
  - Service worker started
  - Manifest name: PornGuard AI - Model-Free Public Beta
  - Permissions: storage, declarativeNetRequest, alarms
  - Rule mode: redirect, 66 rules, no rule error
  - AI status: model-free, unavailable model-not-bundled
  - warmUp: ai-unavailable
  - classify: ai-unavailable, no safe verdict
  - Adult domain match: 1
  - URL keyword match: 1
  - Control match: 0
  - Offscreen targets: none
  - Disable: rule mode off
  - Enable: rule mode redirect

Known limitations retained:
- Chrome lifecycle reload unresolved.
- Four pre-existing website acceptance failures not re-run here.