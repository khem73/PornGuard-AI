# V028 Page-Text Evidence Design

## Representation

A separate page-text signal, not a reuse of image evidence fields. Fields:

- modality: "webpage-text"
- research: true
- advisory: true
- status: ok / empty / unknown / error / unsupported
- classifierId, classifierVersion
- featureSchemaVersion
- advisoryCategory (nullable)
- score (0..1)
- blocking: false

## Exclusions

No raw page text, no full page URL, no form data, no sensitive content.

## Advisory only

The prototype must not block, override allowlists, change thresholds, cache
raw text, or mark an unknown page SAFE. Unknown and error states remain
non-SAFE.