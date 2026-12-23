# PHASE 3B.2A BROWSER ACCEPTANCE REPORT

## Package under test
- ZIP: `dist/pornguard-ai-0.14.2-model-backed.zip`
- ZIP SHA-256: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`
- Package size: 27,438,442 bytes
- Entry count: 90
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
- Model size: 19,870,256 bytes

## Browsers
- Chrome: 159.0.8154.113
- Edge: 159.0.4402.78

## Results
- Chrome image inference: 9/9 passed (`tools/image_inference_chrome_report.json`).
- Edge image inference: 9/9 passed (`tools/image_inference_edge_report.json`).
- Chrome video inference: 13/13 passed (`tools/video_inference_chrome_report.json`).
- Edge video inference: 13/13 passed (`tools/video_inference_edge_report.json`).

## Consent flow
Consent was granted through the real onboarding UI checkbox and acceptance button in a clean disposable profile. No extension storage was edited directly. Protection started after acceptance, model initialized, image and video inference ran, and revocation stopped scanning.

## Outcome
Candidate ACCEPTED for exact-package Chrome and Edge acceptance.