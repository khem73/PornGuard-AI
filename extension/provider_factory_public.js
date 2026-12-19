// Model-free provider metadata for public builds.
//
// This variant deliberately has no runtime provider allowlist and no dynamic
// import of model-specific code. It keeps the background worker's metadata
// import valid while reporting that AI image detection is unavailable.

export const PROVIDER_CONTRACT = "pornguard-provider-contract/1";

export function listAllowlistedProviders() {
  return [];
}

export function isAllowlistedProvider() {
  return false;
}

export function allowlistedProviderMetadata() {
  return null;
}

export function validateProviderDescriptor() {
  return "model-free-provider-unavailable";
}

export async function createProvider() {
  throw new Error("model-not-bundled");
}
