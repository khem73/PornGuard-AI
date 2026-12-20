# Security and Privacy Audit - V040.2

## Permissions to code justification

| Permission | Justification |
| --- | --- |
| storage | Save settings, rule counts, activity counts. |
| declarativeNetRequest | Block domains and keywords. |
| alarms | Schedule local refresh tasks. |
| host_permissions <all_urls> | Required to block any site and inject the content script. |

## Content script

Runs on all URLs. It reads settings and redirects blocked pages. It does not
scan page content in this build.

## Network

- No image, video, or page content is uploaded.
- classifyImage returns unavailable before any fetch in model-free mode.
- Remote domain updates are disabled.
- Only packaged local files are read.

## Secrets

No API keys, tokens, or credentials are in the package.

## Model

No .onnx, .pt, .pth, .wasm, or model runtime files are present.

## Telemetry

No telemetry or analytics.

## AI status

Unavailable AI checks return an error and never a safe verdict.
