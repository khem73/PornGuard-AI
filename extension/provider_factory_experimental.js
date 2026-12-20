// Experimental provider factory. This is not used by the default build.
// It keeps the production NudeNet provider and adds the Owen classifier
// candidate for separate evaluation. It does not bundle any model weights.

import {
  allowlistedProviderMetadata as baseMetadata,
  createProvider as createBaseProvider,
  isAllowlistedProvider as baseIsAllowlisted,
  listAllowlistedProviders as baseList,
  validateProviderDescriptor,
} from "./provider_factory.js";
import { EVIDENCE_SCHEMA } from "./evidence.js";
import { MODEL_FREE_REASON } from "./ai_config.js";

const NOTSOSAFETY_ENTRY = Object.freeze({
  id: "notsosafety-nano-experimental",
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
});

const OWEN_ENTRY = Object.freeze({
  id: "owen-image-safety-xs",
  model: "owen-image-safety-xs",
  modelVersion: "research-xs",
  evidenceSchema: EVIDENCE_SCHEMA,
  capabilities: Object.freeze({
    input: "image-bytes",
    output: "classification",
    regions: false,
    wholeImage: true,
  }),
  load: () => import("./model_owen_xs.js"),
});

const EXPERIMENTAL_ALLOWLIST = Object.freeze({
  "notsosafety-nano-experimental": NOTSOSAFETY_ENTRY,
  "owen-image-safety-xs": OWEN_ENTRY,
});

export function listAllowlistedProviders() {
  return [...baseList(), ...Object.keys(EXPERIMENTAL_ALLOWLIST)];
}

export function isAllowlistedProvider(id) {
  return baseIsAllowlisted(id) || (typeof id === "string" && Object.hasOwn(EXPERIMENTAL_ALLOWLIST, id));
}

export function allowlistedProviderMetadata(id) {
  const base = baseMetadata(id);
  if (base) return base;
  const entry = EXPERIMENTAL_ALLOWLIST[id];
  if (!entry) return null;
  return {
    id: entry.id,
    model: entry.model,
    modelVersion: entry.modelVersion,
    evidenceSchema: entry.evidenceSchema,
    capabilities: { ...entry.capabilities },
  };
}

function validateEntry(entry) {
  if (!entry || typeof entry !== "object" || Array.isArray(entry)) return "invalid-loader";
  if (typeof entry.id !== "string" || entry.id.length === 0 || entry.id.length > 64) return "invalid-provider-id";
  if (typeof entry.model !== "string" || entry.model.length === 0 || entry.model.length > 128) return "invalid-model";
  if (typeof entry.modelVersion !== "string" || entry.modelVersion.length === 0 || entry.modelVersion.length > 64) return "invalid-model-version";
  if (entry.evidenceSchema !== EVIDENCE_SCHEMA) return "invalid-evidence-schema";
  if (!entry.capabilities || typeof entry.capabilities !== "object" || Array.isArray(entry.capabilities)) return "invalid-capabilities";
  if (typeof entry.capabilities.input !== "string" || typeof entry.capabilities.output !== "string") return "invalid-capabilities";
  if (typeof entry.load !== "function") return "provider-loader-missing";
  return null;
}

export async function createProvider(options = {}) {
  const config = Object.hasOwn(options, "config") && options.config !== undefined ? options.config : null;
  const effectiveConfig = config || (await import("./ai_config.js")).AI_CONFIG;
  const loaders = Object.hasOwn(options, "loaders") && options.loaders !== undefined ? options.loaders : null;

  if (!effectiveConfig || typeof effectiveConfig !== "object" || Array.isArray(effectiveConfig)) {
    throw new Error("invalid-config");
  }
  if (effectiveConfig.provider === "none") throw new Error(MODEL_FREE_REASON);
  if (typeof effectiveConfig.provider !== "string") throw new Error("unsupported-provider");

  const isExperimental = effectiveConfig.provider === "owen-image-safety-xs" ||
    (loaders && Object.hasOwn(loaders, effectiveConfig.provider) && EXPERIMENTAL_ALLOWLIST[effectiveConfig.provider] === undefined && effectiveConfig.provider === "owen-image-safety-xs");

  // Determine if the requested provider is the Owen experimental one.
  const experimentalRequested = effectiveConfig.provider === "owen-image-safety-xs" || effectiveConfig.provider === "notsosafety-nano-experimental";

  if (experimentalRequested) {
    const pid = effectiveConfig.provider;
    if (!isAllowlistedProvider(pid)) throw new Error("unsupported-provider");
    const entry = (loaders && loaders[pid]) || EXPERIMENTAL_ALLOWLIST[pid];
    const entryInvalid = validateEntry(entry);
    if (entryInvalid) throw new Error(entryInvalid === "provider-loader-missing" ? "provider-loader-missing" : entryInvalid);
    if (entry.id !== effectiveConfig.provider) throw new Error("invalid-config");
    if (entry.evidenceSchema !== EVIDENCE_SCHEMA) throw new Error("invalid-evidence-schema");
    if (effectiveConfig.model && effectiveConfig.model !== entry.model) throw new Error("invalid-config");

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

  // Delegate all other providers to the production factory unchanged.
  return createBaseProvider(options);
}

export { validateProviderDescriptor };