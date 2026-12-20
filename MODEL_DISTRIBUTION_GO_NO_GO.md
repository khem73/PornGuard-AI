# Model Distribution Go/No-Go

## Decision: NO-GO for public model-backed distribution.

## Reasons

1. Exact artifact metadata declares AGPL-3.0.
2. Maintainer has not confirmed weight licence.
3. Ultralytics claims AGPL derivative works.
4. Training-data provenance is undisclosed.
5. Adverse CSAM finding adjacent to the NudeNet dataset.
6. No authoritative digest from upstream release.

## Model-free package validated (V040.1)

- ZIP: dist/pornguard-ai-0.14.1-model-free-v040.1.zip
- SHA-256: 4270d4f7cb24c3fa85bd745c98d4a89939e88faf654c5ccc7691c827b09fc78a
- Inspection: 29/29 pass
- Edge: 20/20 pass
- Chrome: 20/20 pass

## Allowed now

- Source code under AGPL-3.0.
- Model-free fallback clearly labelled as not AI-powered.
- BYOM architecture research.

## Not allowed now

- Publishing a model-backed package containing NudeNet weights.
- Claiming model redistribution is licensed.
- Substituting model-free product as AI mission complete.

## Next action

The maintainer clarification has already been submitted as a comment on Issue #198 (https://github.com/notAI-tech/NudeNet/issues/198#issuecomment-7880311381). The maintainer response is pending. If no clearance, proceed with BYOM or a separately reviewed alternative model.
