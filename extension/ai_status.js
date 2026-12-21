// PornGuard AI runtime status and capability description. Pure functions only.
//
// Build type and runtime state are separate. A model-backed package can still
// fail to load; weights in a package are not proof that inference works. All
// capability flags come from the live engine status and rule state.

import { MODEL_FREE } from "./ai_config.js";

export const RUNTIME_STATES = [
  "initializing",
  "ready",
  "partially_available",
  "unavailable",
  "disabled",
];

export const RUNTIME_LABELS = {
  initializing: "Initializing",
  ready: "Ready",
  partially_available: "Partially available",
  unavailable: "Unavailable",
  disabled: "Disabled",
};

export function buildType() {
  return MODEL_FREE ? "model-free" : "model-backed";
}

const CAPABILITY_LABELS = {
  websiteFiltering: "Website filtering",
  urlKeywordBlocking: "URL keyword blocking",
  pageTextMatching: "Page-title and visible-text matching",
  imageScanning: "Image scanning",
  videoPosterScanning: "Video poster scanning",
  videoFrameSampling: "Video frame sampling",
};

export function describeAiStatus({ settings = {}, engine = null, ruleMode = "off", ruleError = "" } = {}) {
  const enabled = settings.enabled !== false;
  const type = buildType();
  const modelFree = Boolean(MODEL_FREE || (engine && (engine.modelFree === true || engine.provider === "none")));
  const engineMissing = !engine || Boolean(engine.error);
  const engineUnavailable = Boolean(engine && engine.unavailable);
  const engineReady = Boolean(engine && engine.ready === true);
  const rulesWorking = ruleMode === "redirect" || ruleMode === "block";
  const rulesLimited = ruleMode === "failed" || (ruleMode === "block" && Boolean(ruleError));

  let runtimeState = "initializing";
  let reason = "";
  if (!enabled) {
    runtimeState = "disabled";
    reason = "protection-off";
  } else if (modelFree) {
    runtimeState = "unavailable";
    reason = "model-not-bundled";
  } else if (engineMissing || engineUnavailable) {
    runtimeState = "unavailable";
    reason = engineMissing ? "engine-unavailable" : String(engine.unavailable);
  } else if (!engineReady) {
    runtimeState = "initializing";
    reason = engine && engine.loading ? "model-loading" : "model-not-started";
  } else if (rulesLimited) {
    runtimeState = "partially_available";
    reason = ruleMode === "block" ? "block-page-unavailable" : "site-rules-limited";
  } else {
    runtimeState = "ready";
    reason = "model-ready";
  }

  const aiImages = enabled && !modelFree && !engineMissing && !engineUnavailable && engineReady;
  const videoCapabilities = (engine && engine.videoCapabilities) || {};
  const videoPosterScanning = aiImages && Boolean(videoCapabilities.poster);
  const videoFrameSampling = aiImages && Boolean(videoCapabilities.frameSampling);
  const imageReason = aiImages
    ? ""
    : !enabled
      ? "protection-off"
      : modelFree
        ? "model-not-bundled"
        : engineUnavailable
          ? String(engine.unavailable)
          : engineMissing
            ? "engine-unavailable"
            : "model-not-ready";

  const capabilities = {};
  const flags = {
    websiteFiltering: enabled && rulesWorking,
    urlKeywordBlocking: enabled && rulesWorking,
    pageTextMatching: enabled,
    imageScanning: aiImages,
    videoPosterScanning: videoPosterScanning,
    videoFrameSampling: videoFrameSampling,
  };
  for (const [key, label] of Object.entries(CAPABILITY_LABELS)) {
    const available = Boolean(flags[key]);
    capabilities[key] = {
      label,
      available,
      reason: available
        ? ""
        : key === "imageScanning" || key === "videoPosterScanning" || key === "videoFrameSampling"
          ? imageReason
          : !enabled
            ? "protection-off"
            : "site-rules-limited",
    };
  }

  return {
    buildType: type,
    modelFree,
    runtimeState,
    runtimeLabel: RUNTIME_LABELS[runtimeState],
    reason,
    rulesWorking,
    rulesLimited,
    capabilities,
  };
}
