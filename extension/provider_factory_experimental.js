// Experimental provider factory. This is not used by the default build.
// It keeps the production NudeNet provider and adds the Owen classifier
// candidate for separate evaluation. It does not bundle any model weights.

import {
  AI_CONFIG as OWEN_CONFIG,
} from "./ai_config_owen_xs.js";
import {
  allowlistedProviderMetadata as baseMetadata,
  createProvider as createBaseProvider,
  isAllowlistedProvider as baseIsAllowlisted,
  listAllowlistedProviders as baseList,
  validateProviderDescriptor,
} from "./provider_factory.js";
import { EVIDENCE_SCHEMA } from "./evidence.js";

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
  "owen-image-safety-xs": OWEN_ENTRY,
});

export function listAllowlistedProviders() {
  return [...baseList(), ...Object.keys(EXPERIMENTAL_ALLOWLIST)];
}

export function isAllowlistedProvider(id) {
  return baseIsAllowlisted(id) || Object.hasOwn(EXPERIMENTAL_ALLOWLIST, id);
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

export async function createProvider(options = {}) {
  const config = Object.hasOwn(options, "config") && options.config !== undefined ? options.config : null;
  const effectiveConfig = config || (await import("./ai_config.js")).AI_CONFIG;

  if (effectiveConfig && effectiveConfig.provider === "owen-image-safety-xs") {
    if (!isAllowlistedProvider("owen-image-safety-xs")) throw new Error("unsupported-provider");
    const entry = EXPERIMENTAL_ALLOWLIST["owen-image-safety-xs"];
    const module = await entry.load();
    if (!module || typeof module.createProvider !== "function") {
      throw new Error("provider-module-invalid");
    }
    const provider = module.createProvider();
    const invalid = validateProviderDescriptor(provider);
    if (invalid) throw new Error(`provider-invalid:${invalid}`);
    if (provider.id !== entry.id || provider.model !== entry.model) {
      throw new Error("provider-metadata-mismatch");
    }
    return provider;
  }

  return createBaseProvider(options);
}

export { validateProviderDescriptor };