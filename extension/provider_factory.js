// PornGuard AI internal provider factory.
//
// One place creates the image-analysis provider named in ai_config.js.
// Only runtime-allowlisted providers are listed here. Research adapters live
// under tools/ and are never imported by this file. No message, page or
// setting can choose a provider id or a module path.
//
// The allowlist is a technical runtime boundary, not a legal clearance. A
// model's weights may be allowed here and still be blocked for public
// redistribution. See V027_PROVIDER_APPROVAL_SEPARATION.md.
//
// The factory separates: creation (createProvider), initialization (load),
// readiness (isReady/isLoading), classification (classify) and disposal
// (dispose). offscreen.js owns the runtime lifecycle around these calls.

import { AI_CONFIG, MODEL_FREE_REASON } from "./ai_config.js";
import { EVIDENCE_SCHEMA } from "./evidence.js";
import { MODEL_CANDIDATES, validateModelCapability } from "./model_capabilities.js";

export const PROVIDER_CONTRACT = "pornguard-provider-contract/1";

// Runtime-allowlisted production providers. Static module paths only. Adding
// a provider here is a production change and needs the release gates:
// technical gates + independent rights gate + mandatory conformance + browser
// compatibility tests. Membership here never means legal clearance.
const RUNTIME_PROVIDER_ALLOWLIST = Object.freeze({
  "pornguard-first-party-cnn": Object.freeze({
    id: "pornguard-first-party-cnn",
    model: "pornguard-first-party-cnn",
    modelVersion: "research-0.1",
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: Object.freeze({
      input: "image-bytes",
      output: "classification",
      regions: false,
      wholeImage: true,
    }),
    // Research adapter remains fail-closed until a reviewed model artifact
    // is trained, evaluated, pinned in first_party_model_manifest.js, and
    // explicitly selected by a separately qualified build.
    load: () => import("./model_first_party.js"),
  }),
  "notsosafety-nano-experimental": Object.freeze({
    id: "notsosafety-nano-experimental",
    capabilityId: "notsosafety-nano",
    model: "notsosafety-nano",
    modelVersion: "v0.10-preview",
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: Object.freeze({
      input: "image-bytes",
      output: "multilabel",
      regions: false,
      wholeImage: true,
    }),
    load: () => import("./model_notsosafety.js"),
  }),
});

export function listAllowlistedProviders() {
  return Object.keys(RUNTIME_PROVIDER_ALLOWLIST);
}

export function isAllowlistedProvider(id) {
  return typeof id === "string" && Object.hasOwn(RUNTIME_PROVIDER_ALLOWLIST, id);
}

export function allowlistedProviderMetadata(id) {
  if (!isAllowlistedProvider(id)) return null;
  const entry = RUNTIME_PROVIDER_ALLOWLIST[id];
  return {
    id: entry.id,
    model: entry.model,
    modelVersion: entry.modelVersion,
    evidenceSchema: entry.evidenceSchema,
    capabilities: { ...entry.capabilities },
  };
}

// A provider object must satisfy the V022/V025 contract before it is used.
export function validateProviderDescriptor(provider) {
  if (!provider || typeof provider !== "object" || Array.isArray(provider)) return "missing-provider";
  if (typeof provider.id !== "string" || provider.id.length === 0 || provider.id.length > 64) {
    return "invalid-provider-id";
  }
  if (typeof provider.model !== "string" || provider.model.length === 0 || provider.model.length > 128) {
    return "invalid-model";
  }
  if (
    typeof provider.modelVersion !== "string" ||
    provider.modelVersion.length === 0 ||
    provider.modelVersion.length > 64
  ) {
    return "invalid-model-version";
  }
  if (provider.evidenceSchema !== EVIDENCE_SCHEMA) return "invalid-evidence-schema";
  if (
    !provider.capabilities ||
    typeof provider.capabilities !== "object" ||
    Array.isArray(provider.capabilities)
  ) {
    return "invalid-capabilities";
  }
  if (
    typeof provider.capabilities.input !== "string" ||
    typeof provider.capabilities.output !== "string"
  ) {
    return "invalid-capabilities";
  }
  for (const name of ["load", "classify", "dispose", "isReady", "isLoading"]) {
    if (typeof provider[name] !== "function") return `missing-${name}`;
  }
  return null;
}

// Create a provider for the configured identity. options.config is AI_CONFIG
// by default. options.loaders exists only as a dependency-injection seam for
// isolated tests; offscreen.js never passes it, and no message or setting can
// reach it. The returned provider is not loaded yet; the caller calls load().
export async function createProvider(options = {}) {
  const config = Object.hasOwn(options, "config") && options.config !== undefined ? options.config : AI_CONFIG;
  const loaders = Object.hasOwn(options, "loaders") && options.loaders !== undefined ? options.loaders : RUNTIME_PROVIDER_ALLOWLIST;
  if (!config || typeof config !== "object" || Array.isArray(config)) {
    throw new Error("invalid-config");
  }
  if (config.provider === "none") throw new Error(MODEL_FREE_REASON);
  if (typeof config.provider !== "string" || !Object.hasOwn(loaders, config.provider)) {
    throw new Error("unsupported-provider");
  }
  const entry = loaders[config.provider];
  if (!entry || typeof entry !== "object" || typeof entry.load !== "function") {
    throw new Error("provider-loader-missing");
  }
  const capability = MODEL_CANDIDATES[config.provider];
  if (capability) {
    const capCheck = validateModelCapability(capability);
    if (!capCheck.ok) throw new Error(`invalid-capability-declaration:${capCheck.errors.join(",")}`);
  }
  if (entry.id !== config.provider) throw new Error("invalid-config");
  if (entry.evidenceSchema !== EVIDENCE_SCHEMA) throw new Error("invalid-evidence-schema");
  if (config.model && config.model !== entry.model) throw new Error("invalid-config");
  if (entry.capabilityId) {
    const capability = MODEL_CANDIDATES[entry.capabilityId];
    const capabilityCheck = validateModelCapability(capability);
    if (!capabilityCheck.ok) throw new Error("invalid-capability-declaration");
  }

  const metadata = {
    id: entry.id,
    model: entry.model,
    modelVersion: entry.modelVersion,
    evidenceSchema: entry.evidenceSchema,
    capabilities: entry.capabilities ? { ...entry.capabilities } : null,
  };

  const module = await entry.load();
  if (!module || typeof module.createProvider !== "function") {
    throw new Error("provider-module-invalid");
  }
  const provider = module.createProvider();
  const invalid = validateProviderDescriptor(provider);
  if (invalid) throw new Error(`provider-invalid:${invalid}`);
  if (
    provider.id !== metadata.id ||
    provider.model !== metadata.model ||
    provider.modelVersion !== metadata.modelVersion ||
    provider.evidenceSchema !== metadata.evidenceSchema
  ) {
    throw new Error("provider-metadata-mismatch");
  }
  if (!metadata.capabilities) throw new Error("invalid-capabilities");
  return provider;
}
