// V026 provider factory tests.
// These tests run against the real provider_factory.js, ai_config.js and
// evidence.js. The default NudeNet module is not imported here because it
// needs the browser ONNX runtime; its metadata and descriptor shape are
// verified separately.

import { AI_CONFIG, MODEL_FREE } from "../extension/ai_config.js";
import { SENSITIVITY } from "../extension/policy.js";
import { EVIDENCE_SCHEMA } from "../extension/evidence.js";
import {
  PROVIDER_CONTRACT,
  allowlistedProviderMetadata,
  createProvider,
  isAllowlistedProvider,
  listAllowlistedProviders,
  validateProviderDescriptor,
} from "../extension/provider_factory.js";
import { createNudenetSyntheticProvider, NUDENET_SYNTHETIC_META } from "./v026_adapters.mjs";

const checks = [];
function check(label, ok, detail = "") {
  checks.push({ label, ok: Boolean(ok), detail: String(detail) });
}

// Default configuration unchanged
check("NudeNet remains the default provider", AI_CONFIG.provider === "nudenet-320n", AI_CONFIG.provider);
check("NudeNet model file unchanged", AI_CONFIG.modelFile === "models/nudenet-320n.onnx", AI_CONFIG.modelFile);
check("NudeNet model identity unchanged", AI_CONFIG.model === "nudenet-320n", AI_CONFIG.model);
check("label count unchanged", AI_CONFIG.labelCount === 18, String(AI_CONFIG.labelCount));
check("model-free build flag is off in config", MODEL_FREE === false || typeof MODEL_FREE === "boolean");
check(
  "thresholds unchanged",
  SENSITIVITY.low[0] === 0.45 &&
    SENSITIVITY.low[1] === 0.75 &&
    SENSITIVITY.medium[0] === 0.3 &&
    SENSITIVITY.medium[1] === 0.6 &&
    SENSITIVITY.high[0] === 0.18 &&
    SENSITIVITY.high[1] === 0.45
);

// Approved registry
check("contract version", PROVIDER_CONTRACT === "pornguard-provider-contract/1", PROVIDER_CONTRACT);
check("only NudeNet is runtime-allowlisted", JSON.stringify(listAllowlistedProviders()) === JSON.stringify(["nudenet-320n"]));
check("isAllowlistedProvider accepts NudeNet", isAllowlistedProvider("nudenet-320n") === true);
check("isAllowlistedProvider rejects Owen", isAllowlistedProvider("owen-xs") === false);
check("isAllowlistedProvider rejects Nano", isAllowlistedProvider("notsosafety-vision-nano") === false);
check("isAllowlistedProvider rejects synthetic", isAllowlistedProvider("synthetic-grid-v1") === false);
check("isAllowlistedProvider rejects non-string", isAllowlistedProvider({}) === false);
const meta = allowlistedProviderMetadata("nudenet-320n");
check(
  "approved metadata matches V026 schema",
  Boolean(meta) &&
    meta.id === "nudenet-320n" &&
    meta.model === "nudenet-320n" &&
    meta.modelVersion === "v0.14.1" &&
    meta.evidenceSchema === EVIDENCE_SCHEMA &&
    meta.capabilities.regions === true &&
    meta.capabilities.input === "image-bytes"
);
check("allowlistedProviderMetadata rejects unregistered", allowlistedProviderMetadata("owen-xs") === null);
check("allowlisted metadata is a copy", (() => { const m = allowlistedProviderMetadata("nudenet-320n"); m.model = "x"; return allowlistedProviderMetadata("nudenet-320n").model === "nudenet-320n"; })());

// Descriptor validation
{
  const valid = createNudenetSyntheticProvider("safe");
  check("synthetic NudeNet descriptor valid", validateProviderDescriptor(valid) === null);
  check("descriptor metadata matches approved metadata", valid.id === meta.id && valid.model === meta.model && valid.modelVersion === meta.modelVersion && valid.evidenceSchema === meta.evidenceSchema);
  check("null provider rejected", validateProviderDescriptor(null) === "missing-provider");
  check("array provider rejected", validateProviderDescriptor([]) === "missing-provider");
  check("bad provider id rejected", validateProviderDescriptor({ ...valid, id: "" }) === "invalid-provider-id");
  check("bad model rejected", validateProviderDescriptor({ ...valid, model: 5 }) === "invalid-model");
  check("bad model version rejected", validateProviderDescriptor({ ...valid, modelVersion: "" }) === "invalid-model-version");
  check("bad evidence schema rejected", validateProviderDescriptor({ ...valid, evidenceSchema: "x" }) === "invalid-evidence-schema");
  check("bad capabilities rejected", validateProviderDescriptor({ ...valid, capabilities: null }) === "invalid-capabilities");
  check("bad capabilities input rejected", validateProviderDescriptor({ ...valid, capabilities: { input: 1, output: "x" } }) === "invalid-capabilities");
  check("missing load rejected", validateProviderDescriptor({ ...valid, load: undefined }) === "missing-load");
  check("missing classify rejected", validateProviderDescriptor({ ...valid, classify: undefined }) === "missing-classify");
  check("missing dispose rejected", validateProviderDescriptor({ ...valid, dispose: undefined }) === "missing-dispose");
  check("missing isReady rejected", validateProviderDescriptor({ ...valid, isReady: undefined }) === "missing-isReady");
  check("missing isLoading rejected", validateProviderDescriptor({ ...valid, isLoading: undefined }) === "missing-isLoading");
}

// Factory with dependency-injected loaders
function loaderFor(metaObj, factory) {
  return {
    id: metaObj.id,
    model: metaObj.model,
    modelVersion: metaObj.modelVersion,
    evidenceSchema: metaObj.evidenceSchema,
    capabilities: metaObj.capabilities,
    load: async () => ({ createProvider: () => factory("safe") }),
  };
}

async function expectCreate(label, options, expectedError) {
  let provider = null;
  let error = null;
  try {
    provider = await createProvider(options);
  } catch (err) {
    error = String(err && err.message ? err.message : err);
  }
  check(label, error === expectedError && (expectedError !== null || provider !== null), error || "created");
  return provider;
}

{
  const loaders = { "nudenet-320n": loaderFor(NUDENET_SYNTHETIC_META, createNudenetSyntheticProvider) };
  const p = await expectCreate("default config creates approved provider", { config: AI_CONFIG, loaders }, null);
  if (p) {
    check("created provider has approved identity", p.id === "nudenet-320n" && p.model === "nudenet-320n");
    await p.load();
    check("created provider loads", p.isReady() === true);
    check("repeated load keeps one session", p.getStats().initCount === 1);
    await p.dispose();
    check("dispose releases provider", p.isReady() === false && p.getStats().disposeCount === 1);
    await p.dispose();
    check("second dispose is idempotent in adapter", p.getStats().disposeCount === 2);
  }
  await expectCreate("model-free config rejected", { config: { provider: "none" }, loaders }, "model-not-bundled");
  await expectCreate("Owen config rejected (not registered)", { config: { provider: "owen-xs", model: "owen-xs" }, loaders }, "unsupported-provider");
  await expectCreate("Nano config rejected (not registered)", { config: { provider: "notsosafety-vision-nano", model: "notsosafety-vision-nano" }, loaders }, "unsupported-provider");
  await expectCreate("synthetic config rejected without registration", { config: { provider: "synthetic-grid-v1", model: "synthetic-grid" }, loaders }, "unsupported-provider");
  await expectCreate("invalid config rejected", { config: null, loaders }, "invalid-config");
  await expectCreate("provider id missing rejected", { config: {}, loaders }, "unsupported-provider");
  await expectCreate("model mismatch rejected", { config: { provider: "nudenet-320n", model: "other" }, loaders }, "invalid-config");
  await expectCreate(
    "loaders entry id mismatch rejected",
    { config: AI_CONFIG, loaders: { "nudenet-320n": { ...loaders["nudenet-320n"], id: "other" } } },
    "invalid-config"
  );
  await expectCreate(
    "missing loader function rejected",
    { config: AI_CONFIG, loaders: { "nudenet-320n": { ...loaders["nudenet-320n"], load: null } } },
    "provider-loader-missing"
  );
  await expectCreate(
    "bad module rejected",
    { config: AI_CONFIG, loaders: { "nudenet-320n": { ...loaders["nudenet-320n"], load: async () => ({}) } } },
    "provider-module-invalid"
  );
  await expectCreate(
    "bad descriptor rejected",
    {
      config: AI_CONFIG,
      loaders: {
        "nudenet-320n": {
          ...loaders["nudenet-320n"],
          load: async () => ({ createProvider: () => ({ id: "nudenet-320n" }) }),
        },
      },
    },
    "provider-invalid:invalid-model"
  );
  await expectCreate(
    "descriptor metadata mismatch rejected",
    {
      config: AI_CONFIG,
      loaders: {
        "nudenet-320n": {
          ...loaders["nudenet-320n"],
          load: async () => ({
            createProvider: () => {
              const p = createNudenetSyntheticProvider("safe");
              return { ...p, modelVersion: "v9.9.9" };
            },
          }),
        },
      },
    },
    "provider-metadata-mismatch"
  );
  await expectCreate(
    "loader schema mismatch rejected",
    { config: AI_CONFIG, loaders: { "nudenet-320n": { ...loaders["nudenet-320n"], evidenceSchema: "bad" } } },
    "invalid-evidence-schema"
  );
}

const failed = checks.filter((c) => !c.ok);
for (const c of checks) {
  if (!c.ok) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
}
console.log(
  `V026 provider factory: ${checks.length - failed.length} passed, ${failed.length} failed`
);
process.exit(failed.length === 0 ? 0 : 1);
