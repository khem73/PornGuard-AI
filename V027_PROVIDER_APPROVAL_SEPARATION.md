# V027 Provider Approval Separation

## 1. Why the old name was unclear

In V026 the registry in `extension/provider_factory.js` was named
`APPROVED_PROVIDERS`, with helpers `listApprovedProviders`,
`isApprovedProvider` and `approvedProviderMetadata`, and the offscreen status
field `approvedProvider`. "Approved" can be read as "legally approved" or
"approved for product release". It is not either of those. It only means the
runtime is allowed to load that provider module.

## 2. Names used in V027

This rename is a naming change only. It does not change runtime behaviour,
allowlists, thresholds or the default provider.

| V026 name | V027 name | Meaning |
| --- | --- | --- |
| `APPROVED_PROVIDERS` (private constant) | `RUNTIME_PROVIDER_ALLOWLIST` | Frozen map of provider ids the runtime may load by static import. |
| `listApprovedProviders()` | `listAllowlistedProviders()` | Returns runtime-allowlisted provider ids. |
| `isApprovedProvider(id)` | `isAllowlistedProvider(id)` | True only for a runtime-allowlisted id. |
| `approvedProviderMetadata(id)` | `allowlistedProviderMetadata(id)` | Returns a copy of the runtime metadata, or null. |
| status field `approvedProvider` | status field `providerAllowlisted` | Shows the configured provider is runtime-allowlisted. |

All imports, production code, V026 tests and browser tools were updated. V026
report files are historical and were not rewritten.

## 3. Three separate questions

### A. Technically permitted runtime provider

Question: may the extension load and run this provider module?

- Managed by `RUNTIME_PROVIDER_ALLOWLIST` in `extension/provider_factory.js`.
- Only one entry today: `nudenet-320n`, with a static local loader
  `() => import("./model_nudenet.js")`.
- Selection comes only from the internal `extension/ai_config.js`.
- No message, page, URL, image content or user setting can choose a provider
  id or module path. Offscreen rejects non-extension sender URLs and ignores
  `provider`/`model` fields and unknown message types.
- This is a technical switch. It is not a legal switch and must never be used
  to record or bypass licensing duties.

### B. Legally cleared for intended distribution

Question: do we have the rights needed to copy the code, weights, ONNX export
and required notices in the intended distribution route (including an
advertising-supported public extension)?

- Separate evidence review. See `V027_CURRENT_MODEL_RIGHTS_STATUS.md` and
  `V027_PROVIDER_RELEASE_GATES.md` part B.
- **No candidate passes this gate today.**
- NudeNet is the only currently enabled production runtime provider, but its
  redistribution rights remain unresolved. Technical enablement is not legal
  clearance.
- A provider can pass every technical test and still be blocked for public
  distribution.

### C. Passed product technical acceptance

Question: has this provider passed the full technical release gate for a
specific product release (conformance, browser execution, preprocessing,
performance, memory, lifecycle, timeout/recovery, cache compatibility, privacy)?

- See `V027_PROVIDER_RELEASE_GATES.md` part A.
- **No alternative provider passes this gate today.**
- NudeNet has been exercised through the real production path in V027
  (`extension/model_nudenet.js` unchanged, bundled weights unchanged), but its
  full technical acceptance record is for the existing frozen v0.14.1 baseline.
  V027 adds real runtime validation and timeout/recovery coverage.

## 4. Current provider status

| Provider | Runtime allowlist (A) | Technical acceptance (C) | Rights clearance (B) |
| --- | --- | --- | --- |
| `nudenet-320n` | **Enabled** (only entry) | Existing frozen production provider; V027 real Edge validation passed | **Unresolved / blocked for new public distribution** |
| Owen XS | Not listed | Research adapter only (synthetic conformance) | **Blocked** |
| NotSoSafety Nano (FP32/FP16/INT8) | Not listed | Research adapter only (synthetic conformance); INT8 excluded pending quantisation review | **Blocked** |
| NotSoSafety Small | Not listed | Not integrated or tested with weights | **Blocked** |

## 5. Rules kept

- No legal-status flag or bypass switch was added to code or settings.
- No external message or page content can select a provider.
- No new provider, model weight or release ZIP was added.
- Tests keep using temporary copies and injected loaders; production
  `offscreen.js` still calls `createProvider({ config: AI_CONFIG })` only.
