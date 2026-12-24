// PornGuard AI background worker.
//
// Four jobs:
//   1. Turn the settings into network rules (block list, categories, safe
//      search, custom links, whitelist).
//   2. Ask the offscreen page for a verdict. The AI model lives there.
//   3. Remember flagged media on disk, so a page that is closed and opened
//      again is blurred at once, with no scan and no flash.
//   4. Keep the rules in step with the settings the user changes.
// 
import { isScore, rememberedVerdict, verdictFromScores, verdictFromEvidence } from "./policy.js";
import { validateExtensionMessage } from "./message_validation.js";
import { validateEvidence, EVIDENCE_SCHEMA_VERSION } from "./evidence.js";
import { getSettings, hostAllowed } from "./settings.js";
import { shouldRequestSiteExit } from "./site_exit_policy.js";
import { buildRules, categoryList, KEYWORDS } from "./rules.js";
import { validateRemoteUpdate } from "./domains.js";
import { AI_CONFIG, MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import { allowlistedProviderMetadata } from "./provider_factory.js";
import { applySignedUpdate, verifySignedUpdate, TRUSTED_PUBLIC_KEY_JWK, loadState } from "./signed_update.js";
import { emptyActivity, normalizeActivity, recordAttempt, recordEvent } from "./activity.js";
import { defaultOnboardingState, loadOnboardingState, PRIVACY_DISCLOSURE_VERSION, isPrivacyConsentGranted as onboardingConsentGranted, resetPrivacyDisclosure } from "./onboarding.js";

const BLOCKLIST_FILE = "blocklist.txt";
const BIG_META_FILE = "blocklist-meta.json";
const BIG_RULESET_ID = "adult"; // the static ruleset with 500,000 domains
const CATEGORIES_FILE = "categories.json";
const OFFSCREEN_FILE = "offscreen.html";
const MAX_IMAGE_BYTES = 12 * 1024 * 1024;
const MEMORY_LIMIT = 5000; // flagged URLs kept on disk
const MEMORY_SAVE_MS = 1500;
// A remembered verdict is valid for 30 days. An expired record is rescanned.
const MEMORY_MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000;
const RULES_DEBOUNCE_MS = 400;
// Legacy remote-blocklist configuration retained for migration compatibility.
// Remote list retrieval is disabled in this candidate; no remote list is fetched.
const REMOTE_BLOCKLIST_URL = "";
const REMOTE_MAX_DOMAINS = 20000;
const REMOTE_MIN_DOMAINS = 50; // a shorter answer is a broken download
// Remote blocklist updates are disabled until a signed, authenticated update
// mechanism exists. An HTTPS URL alone is not enough to trust a list.
const REMOTE_UPDATES_ENABLED = false;
const REMOTE_DISABLED_REASON = "disabled-pending-authentication";
// Signed remote data updates: foundation implemented, production disabled.
const SIGNED_UPDATES_ENABLED = false;
const SIGNED_UPDATES_DISABLED_REASON = "disabled-pending-provisioning";

// Per-tab short deduplication window for AI-positive site-exit requests.
const aiSiteExitAt = new Map();
const AI_SITE_EXIT_DEDUPE_MS = 20_000;
const AI_SITE_EXIT_MAX_TRACKED_TABS = 500;

function modelFreeResult() {
  return { error: "ai-unavailable", reason: MODEL_FREE_REASON, modelFree: true };
}

function modelFreeStatus(base = {}) {
  return {
    ready: false,
    loading: false,
    unavailable: MODEL_FREE_REASON,
    modelFree: true,
    provider: "none",
    queue: 0,
    modelSha256: null,
    ...base,
  };
}

// url -> { schemaVersion, provider, model, modelVersion,
//          explicit_score, suggestive_score, verdict, ts }
const memory = new Map();

function memoryExpectation() {
  const meta = allowlistedProviderMetadata(AI_CONFIG.provider);
  return {
    schemaVersion: EVIDENCE_SCHEMA_VERSION,
    provider: AI_CONFIG.provider,
    model: AI_CONFIG.model,
    modelVersion: meta ? meta.modelVersion : undefined,
    maxAgeMs: MEMORY_MAX_AGE_MS,
  };
}

// Production boundary: a fresh answer must carry valid normalized evidence
// for the configured provider, and the flat verdict fields returned to the
// page must agree with that evidence. Invalid evidence is never safe.
function validateProviderResult(result, sensitivity, settings = {}) {
  if (!result || typeof result !== "object" || Array.isArray(result)) {
    return { error: "ai-unavailable" };
  }
  if (result.error) return result;
  if (!result.evidence || typeof result.evidence !== "object") {
    return { error: "invalid-evidence", reason: "missing-evidence" };
  }
  const meta = allowlistedProviderMetadata(AI_CONFIG.provider);
  const invalid = validateEvidence(result.evidence, {
    knownProviders: [AI_CONFIG.provider],
    expectedModel: AI_CONFIG.model,
    allowedVersions: meta ? [meta.modelVersion] : undefined,
  });
  if (invalid) return { error: "invalid-evidence", reason: invalid };
  if (meta && result.evidence.modelVersion !== meta.modelVersion) {
    return { error: "invalid-evidence", reason: "model-version-mismatch" };
  }
  const moderationOptions = {
    moderationProfile: settings.moderationProfile,
    moderationSuggestiveAction: settings.moderationSuggestiveAction,
    moderationUncertainAction: settings.moderationUncertainAction,
    moderationExplicitThreshold: settings.moderationExplicitThreshold,
    moderationSuggestiveThreshold: settings.moderationSuggestiveThreshold,
    moderationLowConfidenceThreshold: settings.moderationLowConfidenceThreshold,
    forceUncertain: result.forceUncertain === true,
  };
  const checked = verdictFromEvidence(result.evidence, sensitivity, moderationOptions);
  if (checked.error) return checked;
  // The provider's own verdict must agree with the evidence category. The
  // moderation layer may refine it (e.g. to "uncertain"), which is carried
  // separately and is authoritative for the browser action.
  if (result.verdict !== result.evidence.category) return { error: "invalid-verdict" };
  if (!isScore(result.explicit_score) || !isScore(result.suggestive_score)) {
    return { error: "invalid-score" };
  }
  if (
    result.explicit_score !== checked.explicit_score ||
    result.suggestive_score !== checked.suggestive_score
  ) {
    return { error: "invalid-score" };
  }
  // Apply the authoritative moderation decision to the result.
  result.verdict = checked.verdict;
  result.moderationDecision = checked.moderationDecision;
  result.moderationReasonCode = checked.moderationReasonCode;
  result.moderationPolicyVersion = checked.moderationPolicyVersion;
  result.moderationCategory = checked.moderationCategory;
  result.moderationProfile = settings.moderationProfile;
  return null;
}
let memoryLoading = null;
let memoryWriteChain = Promise.resolve();
let saveTimer = null;
let creating = null;
let rulesTimer = null;

// Consent generation for race safety. Incremented whenever the granted state
// changes, so callers can detect a revoke/accept that happened mid-flight.
let consentGeneration = 0;
let consentGrantedCached = false;
let consentRefreshPromise = null;
async function refreshConsentState() {
  if (consentRefreshPromise) return consentRefreshPromise;
  consentRefreshPromise = (async () => {
    try {
      const granted = await onboardingConsentGranted();
      if (granted !== consentGrantedCached) {
        consentGrantedCached = granted;
        consentGeneration += 1;
      }
      return granted;
    } catch (e) {
      if (consentGrantedCached !== false) {
        consentGrantedCached = false;
        consentGeneration += 1;
      }
      return false;
    } finally {
      consentRefreshPromise = null;
    }
  })();
  return consentRefreshPromise;
}

// ---------------------------------------------------------------- activity

let activityCache = null;
let activityChain = Promise.resolve();

async function loadActivity() {
  if (activityCache) return activityCache;
  try {
    const stored = await chrome.storage.local.get("activity");
    activityCache = normalizeActivity(stored.activity);
  } catch (err) {
    activityCache = emptyActivity();
  }
  return activityCache;
}

function mutateActivity(mutator) {
  activityChain = activityChain
    .then(async () => {
      if (!(await isPrivacyConsentGranted())) return;
      const current = await loadActivity();
      mutator(current);
      current.updatedAt = Date.now();
      await chrome.storage.local.set({ activity: current });
    })
    .catch(() => {});
  return activityChain;
}

function activityErrorCode(result) {
  if (!result || typeof result !== "object" || Array.isArray(result)) return "invalid-result";
  if (!result.error) {
    return ["safe", "explicit", "suggestive"].includes(result.verdict) ? "" : "invalid-verdict";
  }
  const reason = String(result.reason || "");
  if (result.modelFree === true || reason === "model-not-bundled") return "model-not-bundled";
  if (result.error === "busy") return "busy";
  if (result.error === "inference-timeout" || reason === "provider-stalled") return "inference-timeout";
  if (result.error === "ai-failed") {
    // Split generic provider errors into stable, privacy-safe causes.
    if (/decod/i.test(reason)) return "decode-failed";
    if (/image-too-large|invalid-image|dimension/i.test(reason)) return "invalid-image";
    if (/invalid-evidence|evidence/i.test(reason)) return "invalid-evidence";
    if (/model|contract|output/i.test(reason)) return "model-output-invalid";
    return "ai-failed";
  }
  const code = String(result.error || "unknown").toLowerCase().replace(/[^a-z0-9-]/g, "-").slice(0, 40);
  return code || "unknown";
}

async function noteClassify(kind, result, latencyMs) {
  const verdict =
    result && !result.error && ["safe", "explicit", "suggestive"].includes(result.verdict)
      ? result.verdict
      : null;
  const errorCode = activityErrorCode(result);
  await mutateActivity((a) => recordAttempt(a, { kind, verdict, errorCode, latencyMs }));
}

// Chrome sends extension messages as JSON, so a Uint8Array arrives as a plain
// object and the offscreen page cannot decode it. Base64 is the safe way to
// carry bytes. Measured in Edge 159: every image failed with "The source image
// could not be decoded" before this change.
function toBase64(bytes) {
  let binary = "";
  const chunk = 0x8000; // 32 KB per call keeps the argument list small
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}

// ------------------------------------------------------------- data files

async function readLines(file) {
  const res = await fetch(chrome.runtime.getURL(file), { cache: "no-store" });
  const text = await res.text();
  return text
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter((line) => line && !line.startsWith("#") && line.includes("."));
}

// The big list lives in a static ruleset, so there is nothing to read into
// memory. Only its size, for the settings page, comes from this small file.
let bigCount = 0;
async function bigListCount() {
  if (bigCount) return bigCount;
  try {
    const res = await fetch(chrome.runtime.getURL(BIG_META_FILE), { cache: "no-store" });
    bigCount = Number((await res.json()).count) || 0;
  } catch (err) {
    bigCount = 0;
  }
  return bigCount;
}

// Reconcile the packaged static ruleset with the user's setting and verify the
// browser's resulting state. Do not silently report full protection if a
// browser rejected activation or deactivation.
async function setBigRuleset(on) {
  const dnr = chrome.declarativeNetRequest;
  let error = "";
  let before = [];
  try {
    before = await dnr.getEnabledRulesets();
  } catch (err) {
    error = `could-not-read-enabled-rulesets: ${errorText(err)}`;
  }

  const wasEnabled = before.includes(BIG_RULESET_ID);
  if (on !== wasEnabled) {
    try {
      await dnr.updateEnabledRulesets(
        on
          ? { enableRulesetIds: [BIG_RULESET_ID] }
          : { disableRulesetIds: [BIG_RULESET_ID] }
      );
    } catch (err) {
      error = [error, `could-not-update-${BIG_RULESET_ID}: ${errorText(err)}`]
        .filter(Boolean)
        .join(" | ");
    }
  }

  let after = [];
  try {
    after = await dnr.getEnabledRulesets();
  } catch (err) {
    error = [error, `could-not-verify-enabled-rulesets: ${errorText(err)}`]
      .filter(Boolean)
      .join(" | ");
  }

  const enabled = after.includes(BIG_RULESET_ID);
  if (on && !enabled) {
    error = [error, `static-ruleset-${BIG_RULESET_ID}-not-enabled`].filter(Boolean).join(" | ");
  } else if (!on && enabled) {
    error = [error, `static-ruleset-${BIG_RULESET_ID}-remained-enabled`].filter(Boolean).join(" | ");
  }

  let remainingStaticRuleCount = null;
  if (typeof dnr.getAvailableStaticRuleCount === "function") {
    try {
      remainingStaticRuleCount = await dnr.getAvailableStaticRuleCount();
    } catch (err) {
      // This is supplemental capacity telemetry; enabled-state verification
      // above remains authoritative for the requested ruleset.
    }
  }

  return {
    id: BIG_RULESET_ID,
    requested: Boolean(on),
    enabled,
    remainingStaticRuleCount,
    error,
    checkedAt: Date.now(),
  };
}

let categoryCache = null;
async function readCategories() {
  if (categoryCache) return categoryCache;
  const res = await fetch(chrome.runtime.getURL(CATEGORIES_FILE), { cache: "no-store" });
  categoryCache = await res.json();
  return categoryCache;
}

// --------------------------------------------------------- remote block list

async function remoteSourceUrl() {
  // Remote updates are disabled in every build. Ignore any stored URL.
  return "";
}

async function disableRemoteUpdates() {
  await chrome.storage.local.set({
    remoteBlocklist: [],
    remoteStatus: { ok: false, reason: REMOTE_DISABLED_REASON, at: Date.now(), kept: 0 },
  });
}

// A failed download returns 0 and keeps the old list. It never throws, so the
// caller needs no error branch. A bad update is rejected and recorded, so the
// settings page can show that the old list is still in use.
async function refreshBlocklist() {
  // Remote updates are disabled until an authenticated signed-update mechanism
  // exists. No network request is made, even when a URL is stored.
  await disableRemoteUpdates();
  return 0;
}

async function remoteDomains() {
  const { remoteBlocklist } = await chrome.storage.local.get({ remoteBlocklist: [] });
  return Array.isArray(remoteBlocklist) ? remoteBlocklist : [];
}

// ------------------------------------------------------------------ rules

async function writeRules(rules) {
  const existing = await chrome.declarativeNetRequest.getDynamicRules();
  await chrome.declarativeNetRequest.updateDynamicRules({
    removeRuleIds: existing.map((rule) => rule.id),
    addRules: rules,
  });
}

// Settings page shows these values, so a browser that refuses a rule is not a
// silent failure.
let ruleMode = "off";
let ruleError = "";

function errorText(err) {
  return String((err && err.message) || err || "unknown error");
}

// One regex the browser refuses makes the whole update fail, and then no rule
// works. Ask the browser about each pattern first, and keep the rest.
async function dropUnsupported(rules) {
  const dnr = chrome.declarativeNetRequest;
  if (!dnr.isRegexSupported) return { rules, dropped: [] };
  const kept = [];
  const dropped = [];
  for (const rule of rules) {
    const regex = rule.condition && rule.condition.regexFilter;
    if (!regex) {
      kept.push(rule);
      continue;
    }
    try {
      const answer = await dnr.isRegexSupported({ regex, isCaseSensitive: false });
      if (answer && answer.isSupported) kept.push(rule);
      else dropped.push(`${rule.id}:${(answer && answer.reason) || "refused"}`);
    } catch (err) {
      dropped.push(`${rule.id}:${errorText(err)}`);
    }
  }
  return { rules: kept, dropped };
}

async function applyRules() {
  const settings = await getSettings();
  const consent = await isPrivacyConsentGranted();
  const effectiveEnabled = settings.enabled && consent;
  const useAdultList = effectiveEnabled && settings.blockAdult;
  const adultRulesetStatus = await setBigRuleset(useAdultList);
  const packagedDomains = useAdultList ? await readLines(BLOCKLIST_FILE) : [];
  const remote = REMOTE_UPDATES_ENABLED && useAdultList ? await remoteDomains() : [];
  const adultDomains = [...new Set([...packagedDomains, ...remote])];
  let categoryDomains = [];
  if (effectiveEnabled) {
    categoryCache = null;
    categoryDomains = categoryList(settings, await readCategories());
  }

  const blockedPageUrl = chrome.runtime.getURL("blocked.html");
  const plan = {
    settings,
    adultDomains,
    categoryDomains,
    blockedPageUrl,
    keywords: effectiveEnabled && settings.blockAdult ? KEYWORDS : [],
    customKeywords: effectiveEnabled ? settings.customKeywords || [] : [],
  };
  const built = effectiveEnabled ? buildRules(plan) : [];
  const checked = await dropUnsupported(built);
  const rules = checked.rules;

  let count = rules.length;
  let mode = effectiveEnabled ? "redirect" : "off";
  const ruleErrors = [];
  if (checked.dropped.length) {
    ruleErrors.push(`${checked.dropped.length} rule(s) refused by the browser (${checked.dropped[0]})`);
  }
  if (adultRulesetStatus.error) ruleErrors.push(adultRulesetStatus.error);
  let error = ruleErrors.join(" | ");

  try {
    await writeRules(rules);
  } catch (err) {
    error = [error, errorText(err)].filter(Boolean).join(" | ");
    // Some Chrome builds reject the redirect to our own block page. Block the
    // page with no block screen, so protection still works.
    const plainBuilt = effectiveEnabled ? buildRules({ ...plan, plain: true }) : [];
    const plain = (await dropUnsupported(plainBuilt)).rules;
    try {
      await writeRules(plain);
      count = plain.length;
      mode = effectiveEnabled ? "block" : "off";
    } catch (err2) {
      count = 0;
      mode = "failed";
      error = [error, errorText(err2)].filter(Boolean).join(" | ");
    }
  }

  ruleMode = mode;
  ruleError = error;
  await chrome.storage.local.set({
    blocklistSize: adultDomains.length + (useAdultList ? await bigListCount() : 0),
    adultRulesetStatus,
    categoryCount: categoryDomains.length,
    domainCounts: { packaged: packagedDomains.length, remote: remote.length, total: adultDomains.length },
    aiMode: MODEL_FREE || AI_CONFIG.provider === "none" ? "none" : "model",
    ruleCount: count,
    ruleMode: mode,
    ruleError: error,
  });
  return count;
}

function applyRulesSoon() {
  if (rulesTimer) return;
  rulesTimer = setTimeout(() => {
    rulesTimer = null;
    applyRules().catch(() => {});
  }, RULES_DEBOUNCE_MS);
}

// ----------------------------------------------------------- media memory

async function loadMemory() {
  if (!(await isPrivacyConsentGranted())) return memoryLoading;
  if (!memoryLoading) {
    memoryLoading = (async () => {
      const { mediaMemory } = await chrome.storage.local.get("mediaMemory");
      if (mediaMemory === undefined) return;
      if (!mediaMemory || typeof mediaMemory !== "object" || Array.isArray(mediaMemory)) {
        scheduleSave();
        return;
      }
      let dropped = false;
      const expected = memoryExpectation();
      for (const [url, entry] of Object.entries(mediaMemory)) {
        // Legacy records without provider/model/schema are rejected and
        // rescanned. They never become records of the current model.
        if (!url || rememberedVerdict(entry, "medium", expected).error) {
          dropped = true;
          continue;
        }
        memory.set(url, entry);
      }
      if (dropped) scheduleSave();
    })();
  }
  return memoryLoading;
}

function scheduleSave() {
  if (saveTimer) return;
  // Never queue a memory write without consent.
  refreshConsentState().then((consent) => {
    if (!consent) return;
    saveTimer = setTimeout(() => {
      saveTimer = null;
      saveNow().catch(() => {});
    }, MEMORY_SAVE_MS);
  }).catch(() => {});
}

async function saveNow() {
  const startGeneration = getConsentGeneration();
  if (!(await isPrivacyConsentGranted())) return;
  const newest = [...memory.entries()].sort((a, b) => (b[1].ts || 0) - (a[1].ts || 0));
  const keep = {};
  for (const [url, entry] of newest.slice(0, MEMORY_LIMIT)) keep[url] = entry;
  memoryWriteChain = memoryWriteChain.catch(() => {}).then(async () => {
    if (startGeneration !== getConsentGeneration() || !(await isPrivacyConsentGranted())) return;
    await chrome.storage.local.set({ mediaMemory: keep });
  });
  await memoryWriteChain;
}

function remember(url, result) {
  // Consent is checked by callers; this is a synchronous helper. Memory writes
  // are gated by scheduleSave/saveNow consent checks anyway.
  if (!url || typeof url !== "string" || !result || typeof result !== "object" || result.error) {
    return false;
  }
  const evidence = result.evidence;
  if (!evidence || typeof evidence !== "object") return false;
  const meta = allowlistedProviderMetadata(AI_CONFIG.provider);
  const invalid = validateEvidence(evidence, {
    knownProviders: [AI_CONFIG.provider],
    expectedModel: AI_CONFIG.model,
    allowedVersions: meta ? [meta.modelVersion] : undefined,
  });
  if (invalid || evidence.status !== "ok") return false;
  if (meta && evidence.modelVersion !== meta.modelVersion) return false;
  if (evidence.category !== result.verdict) return false;
  const explicit = result.explicit_score;
  const suggestive = result.suggestive_score;
  if (!isScore(explicit) || !isScore(suggestive)) return false;
  const decision = verdictFromEvidence(result.evidence, result.sensitivity || "medium", {
    moderationProfile: (result && result.moderationProfile) || undefined,
  });
  if (decision.error || decision.verdict !== result.verdict) return false;
  if (result.verdict === "safe") {
    if (memory.delete(url)) scheduleSave();
    return true;
  }
  memory.set(url, {
    schemaVersion: EVIDENCE_SCHEMA_VERSION,
    provider: evidence.provider,
    model: evidence.model,
    modelVersion: evidence.modelVersion || null,
    explicit_score: explicit,
    suggestive_score: suggestive,
    photo_score: typeof result.photo_score === "number" ? result.photo_score : null,
    verdict: result.verdict,
    moderationProfile: result.moderationProfile || settings?.moderationProfile,
    ts: Date.now(),
  });
  if (memory.size > MEMORY_LIMIT) {
    const oldest = [...memory.entries()].sort((a, b) => (a[1].ts || 0) - (b[1].ts || 0))[0];
    if (oldest) memory.delete(oldest[0]);
  }
  scheduleSave();
  return true;
}

// ------------------------------------------------------------------ engine

async function ensureOffscreen() {
  if (MODEL_FREE || AI_CONFIG.provider === "none") throw new Error(MODEL_FREE_REASON);
  const contexts = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
  if (contexts.length) return;
  if (!creating) {
    creating = chrome.offscreen
      .createDocument({
        url: OFFSCREEN_FILE,
        reasons: ["WORKERS"],
        justification: "Run the local nudity model on images.",
      })
      .catch((err) => {
        // Two calls at the same time: the second one is not a real failure.
        if (!String(err).includes("Only a single offscreen")) throw err;
      });
  }
  try {
    await creating;
  } finally {
    creating = null;
  }
}

async function askOffscreen(message) {
  if (MODEL_FREE || AI_CONFIG.provider === "none") return modelFreeResult();
  await ensureOffscreen();
  try {
    const reply = await chrome.runtime.sendMessage({ target: "offscreen", ...message });
    if (!reply) throw new Error("no answer");
    return reply;
  } catch (err) {
    // The page closes after 5 quiet minutes. Open it again, then ask once more.
    await ensureOffscreen();
    return await chrome.runtime.sendMessage({ target: "offscreen", ...message });
  }
}

async function warmUp() {
  if (!(await isPrivacyConsentGranted())) {
    return { error: "privacy-disclosure-not-accepted", reason: "privacy-disclosure-not-accepted", skipped: true };
  }
  if (MODEL_FREE || AI_CONFIG.provider === "none") return modelFreeResult();
  try {
    if (!(await isPrivacyConsentGranted())) {
      return { error: "privacy-disclosure-not-accepted", reason: "privacy-disclosure-revoked", skipped: true };
    }
    return await askOffscreen({ type: "warmUp" });
  } catch (err) {
    return { error: "ai-unavailable", reason: String(err) };
  }
}

async function isPrivacyConsentGranted() {
  return await refreshConsentState();
}

function getConsentGeneration() {
  return consentGeneration;
}

async function engineStatus() {
  const consent = await isPrivacyConsentGranted();
  if (!consent) {
    return { ready: false, loading: false, unavailable: null, queue: 0, modelFree: false, provider: AI_CONFIG.provider, remembered: 0, privacyConsent: false };
  }
  await loadMemory();
  if (MODEL_FREE || AI_CONFIG.provider === "none") {
    return modelFreeStatus({ remembered: memory.size });
  }
  let status = { ready: false, loading: false, unavailable: null, queue: 0, modelFree: false, provider: AI_CONFIG.provider };
  try {
    const contexts = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
    if (contexts.length) {
      status = (await chrome.runtime.sendMessage({ target: "offscreen", type: "status" })) || status;
    }
  } catch (err) {
    // The page may have closed between the check and the question. That is not
    // a broken browser, so `unavailable` stays null.
    status = { ready: false, loading: false, unavailable: null, queue: 0, modelFree: false, provider: AI_CONFIG.provider };
  }
  return { ...status, remembered: memory.size, privacyConsent: true };
}

// ---------------------------------------------------------------- classify

async function classifyUrl(url, kind = "image") {
  const startGeneration = getConsentGeneration();
  const settings = await getSettings();
  const consent = await isPrivacyConsentGranted();
  if (!consent) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-not-accepted" };
  if (typeof url !== "string" || !url || url.length > 8192) return { error: "invalid-media-url" };
  let mediaUrl;
  try { mediaUrl = new URL(url); } catch (err) { return { error: "invalid-media-url" }; }
  if (!["http:", "https:"].includes(mediaUrl.protocol) || mediaUrl.username || mediaUrl.password) {
    return { error: "invalid-media-url" };
  }
  const consentChanged = () => getConsentGeneration() !== startGeneration;
  if (!settings.enabled || !settings.blockAdult) return { verdict: "safe", skipped: true };
  if (MODEL_FREE || AI_CONFIG.provider === "none") {
    const free = modelFreeResult();
    if (await isPrivacyConsentGranted()) await noteClassify(kind, free, null);
    if (consentChanged() || !(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    return free;
  }

  await loadMemory();
  const known = memory.get(url);
  if (known) {
    const cached = rememberedVerdict(known, settings.sensitivity, memoryExpectation(), { moderationProfile: settings.moderationProfile });
    if (!cached.error) {
      if (consentChanged() || !(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
      return cached;
    }
    memory.delete(url);
    scheduleSave();
  }

  let blob;
  try {
    // Credentials are omitted: the extension does not need the page's cookies
    // to classify an image, and sending them would expose session data to the
    // image host. Redirects are followed by the browser; no cookies are sent on
    // any hop because credentials are "omit".
    const res = await fetch(url, { credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store" });
    if (!res.ok) {
      const failed = { error: "fetch-failed" };
      if (await isPrivacyConsentGranted()) await noteClassify(kind, failed, null);
      return failed;
    }
    if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    blob = await res.blob();
  } catch (err) {
    const failed = { error: "fetch-failed" };
    await noteClassify(kind, failed, null);
    return failed;
  }
  if (!blob.size) {
    const failed = { error: "empty" };
    if (await isPrivacyConsentGranted()) await noteClassify(kind, failed, null);
    return failed;
  }
  if (blob.size > MAX_IMAGE_BYTES) {
    const failed = { error: "too-large" };
    if (await isPrivacyConsentGranted()) await noteClassify(kind, failed, null);
    return failed;
  }

  let result;
  let latencyMs = null;
  try {
    if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    const bytes = new Uint8Array(await blob.arrayBuffer());
    const started = performance.now();
    result = await askOffscreen({
      type: "classifyBytes",
      bytes64: toBase64(bytes),
      mime: blob.type || "image/jpeg",
      sensitivity: settings.sensitivity,
    });
    latencyMs = performance.now() - started;
  } catch (err) {
    const failed = { error: "ai-unavailable" };
    if (await isPrivacyConsentGranted()) await noteClassify(kind, failed, null);
    return failed;
  }

  const invalid = validateProviderResult(result, settings.sensitivity, settings);
  if (invalid) {
    if (await isPrivacyConsentGranted()) await noteClassify(kind, invalid, latencyMs);
    return invalid;
  }
  if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
  if (await isPrivacyConsentGranted()) await noteClassify(kind, result, latencyMs);
  if (await isPrivacyConsentGranted()) remember(url, result);
  if (result.labels) delete result.labels; // the page needs the verdict only
  if (consentChanged() || !(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
  if (result && typeof result === "object") result.mediaKind = kind;
  return result;
}

async function classifyDataUrl(dataUrl, kind = "image") {
  const startGeneration = getConsentGeneration();
  const settings = await getSettings();
  const consent = await isPrivacyConsentGranted();
  if (!consent) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-not-accepted" };
  const consentChanged = () => getConsentGeneration() !== startGeneration;
  if (!settings.enabled || !settings.blockAdult) return { verdict: "safe", skipped: true };
  if (MODEL_FREE || AI_CONFIG.provider === "none") {
    const free = modelFreeResult();
    if (await isPrivacyConsentGranted()) await noteClassify(kind, free, null);
    if (consentChanged() || !(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    return free;
  }
  try {
    if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    const blob = await (await fetch(dataUrl, { referrerPolicy: "no-referrer", cache: "no-store" })).blob();
    if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    const bytes = new Uint8Array(await blob.arrayBuffer());
    const started = performance.now();
    const result = await askOffscreen({
      type: "classifyBytes",
      bytes64: toBase64(bytes),
      mime: blob.type || "image/jpeg",
      sensitivity: settings.sensitivity,
    });
    const latencyMs = performance.now() - started;
    if (!(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    const invalid = validateProviderResult(result, settings.sensitivity, settings);
    if (invalid) {
      if (await isPrivacyConsentGranted()) await noteClassify(kind, invalid, latencyMs);
      return invalid;
    }
    if (await isPrivacyConsentGranted()) await noteClassify(kind, result, latencyMs);
    if (consentChanged() || !(await isPrivacyConsentGranted())) return { verdict: "safe", skipped: true, reason: "privacy-disclosure-revoked" };
    if (result.labels) delete result.labels;
    result.mediaKind = kind;
    return result;
  } catch (err) {
    const failed = { error: "ai-unavailable" };
    if (await isPrivacyConsentGranted()) await noteClassify(kind, failed, null);
    return failed;
  }
}

// A video is one URL and many frames. When a frame is flagged, keep the URL,
// so the next visit pauses and blurs at once.
async function rememberMedia(url, result) {
  const startGeneration = getConsentGeneration();
  let consent = await isPrivacyConsentGranted();
  if (!consent) return { ok: false, reason: "privacy-disclosure-not-accepted" };
  if (!result || result.skipped === true) return { ok: false, reason: "skipped-result" };
  await loadMemory();
  consent = await isPrivacyConsentGranted();
  if (!consent || getConsentGeneration() !== startGeneration) return { ok: false, reason: "privacy-disclosure-revoked" };
  const ok = remember(url, result);
  if (ok) scheduleSave();
  return { ok, remembered: memory.size };
}

// ------------------------------------------------------------------ wiring

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg && msg.target === "offscreen") return false;
  const v = validateExtensionMessage(msg, sender);
  if (!v.ok) {
    sendResponse({ error: "invalid-request", reason: v.reason });
    return false;
  }

  if (msg.type === "aiSiteExit") {
    (async () => {
      const tabId = sender && sender.tab && sender.tab.id;
      if (!Number.isInteger(tabId) || tabId < 0) {
        return { ok: false, reason: "missing-origin-tab" };
      }

      const category = msg.category;
      if (category !== "explicit" && category !== "suggestive") {
        return { ok: false, reason: "invalid-category" };
      }

      const settings = await getSettings();
      if (!shouldRequestSiteExit(settings, category)) {
        return { ok: false, reason: "site-exit-not-enabled-for-category" };
      }

      let tab;
      try {
        tab = await chrome.tabs.get(tabId);
      } catch (err) {
        return { ok: false, reason: "origin-tab-unavailable" };
      }
      let pageUrl;
      try {
        pageUrl = new URL(tab.url || "");
      } catch (err) {
        return { ok: false, reason: "invalid-origin-tab-url" };
      }
      if (!["http:", "https:"].includes(pageUrl.protocol)) {
        return { ok: false, reason: "origin-is-not-a-web-page" };
      }
      // A navigation may have raced the classification result. Never redirect
      // a tab that has moved to a different origin since this frame was scanned.
      try {
        const senderTopUrl = new URL(sender.tab.url || "");
        if (senderTopUrl.origin !== pageUrl.origin) {
          return { ok: false, reason: "origin-tab-changed" };
        }
      } catch (err) {
        return { ok: false, reason: "missing-origin-tab-url" };
      }
      if (hostAllowed(pageUrl.hostname, settings.allowList)) {
        return { ok: false, reason: "origin-is-allowlisted" };
      }

      const now = Date.now();
      const previous = aiSiteExitAt.get(tabId) || 0;
      if (now - previous < AI_SITE_EXIT_DEDUPE_MS) {
        return { ok: true, redirected: false, reason: "duplicate-site-exit-suppressed" };
      }

      const blockedUrl = `${chrome.runtime.getURL("blocked.html")}?reason=ai-${category}`;
      if (aiSiteExitAt.size >= AI_SITE_EXIT_MAX_TRACKED_TABS) {
        const oldestTab = aiSiteExitAt.keys().next().value;
        if (oldestTab !== undefined) aiSiteExitAt.delete(oldestTab);
      }
      aiSiteExitAt.set(tabId, now);
      try {
        await chrome.tabs.update(tabId, { url: blockedUrl });
        return { ok: true, redirected: true, category };
      } catch (err) {
        aiSiteExitAt.delete(tabId);
        return { ok: false, reason: "tab-navigation-failed" };
      }
    })()
      .then(sendResponse)
      .catch(() => sendResponse({ ok: false, reason: "site-exit-failed" }));
    return true;
  }

  if (msg.type === "closeBlockTab") {
    (async () => {
      const tabId = sender && sender.tab && sender.tab.id;
      if (!Number.isInteger(tabId) || tabId < 0) return { closed: false, reason: "missing-origin-tab" };
      let tab;
      try {
        tab = await chrome.tabs.get(tabId);
      } catch (err) {
        return { closed: false, reason: "origin-tab-unavailable" };
      }
      const blockPage = new URL(chrome.runtime.getURL("blocked.html"));
      let currentPage;
      try {
        currentPage = new URL(tab.url || "");
      } catch (err) {
        return { closed: false, reason: "not-a-block-page-tab" };
      }
      if (currentPage.origin !== blockPage.origin || currentPage.pathname !== blockPage.pathname) {
        return { closed: false, reason: "not-a-block-page-tab" };
      }
      try {
        await chrome.tabs.remove(tabId);
        return { closed: true };
      } catch (err) {
        return { closed: false, reason: "tab-close-failed" };
      }
    })()
      .then(sendResponse)
      .catch(() => sendResponse({ closed: false, reason: "tab-close-failed" }));
    return true;
  }

  if (msg.type === "classify") {
    if (typeof msg.url !== "string" || msg.url.length === 0 || msg.url.length > 8192) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    classifyUrl(msg.url, msg.mediaKind === "video_frame" ? "video_frame" : "image").then(sendResponse);
    return true;
  }
  if (msg.type === "classifyData") {
    if (
      typeof msg.dataUrl !== "string" ||
      !msg.dataUrl.startsWith("data:image/") ||
      msg.dataUrl.length > 20 * 1024 * 1024
    ) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    classifyDataUrl(msg.dataUrl, msg.mediaKind === "video_frame" ? "video_frame" : "image").then(sendResponse);
    return true;
  }
  if (msg.type === "activityEvent") {
    const event = msg.event === "captureUnavailable" ? "captureUnavailable" : msg.event === "notScanned" ? "notScanned" : "";
    if (!event) {
      sendResponse({ error: "invalid-event" });
      return false;
    }
    const count = Number.isInteger(msg.count) ? Math.min(1000, Math.max(1, msg.count)) : 1;
    const startGeneration = getConsentGeneration();
    isPrivacyConsentGranted().then((consent) => {
      if (!consent || getConsentGeneration() !== startGeneration) { sendResponse({ ok: false, reason: "privacy-disclosure-not-accepted" }); return; }
      mutateActivity((a) => {
        // Recheck consent before mutating activity.
        return recordEvent(a, event, count);
      })
        .then(() => {
          if (getConsentGeneration() !== startGeneration) { sendResponse({ ok: false, reason: "privacy-disclosure-revoked" }); return; }
          sendResponse({ ok: true });
        })
        .catch(() => sendResponse({ ok: false }));
    });
    return true;
  }
  if (msg.type === "resetActivity") {
    activityChain = activityChain
      .then(async () => {
        activityCache = emptyActivity();
        await chrome.storage.local.set({ activity: activityCache, stats: { scanned: 0, blocked: 0 } });
      })
      .catch(() => {});
    activityChain.then(() => sendResponse({ ok: true, activity: activityCache })).catch(() => sendResponse({ ok: false }));
    return true;
  }
  if (msg.type === "rememberMedia") {
    rememberMedia(msg.url, msg.result).then(sendResponse).catch(() => sendResponse({ ok: false }));
    return true;
  }
  if (msg.type === "cachedVerdicts") {
    const sensitivity = msg.sensitivity;
    const startGeneration = getConsentGeneration();
    isPrivacyConsentGranted().then((consent) => {
      if (!consent) { sendResponse({ verdicts: {} }); return; }
      getSettings().then((settings) => {
      loadMemory()
        .then(() => {
          if (getConsentGeneration() !== startGeneration) {
            sendResponse({ verdicts: {} });
            return;
          }
        const out = {};
        let dropped = false;
        const urls = Array.isArray(msg.urls) ? msg.urls.slice(0, 2000) : [];
        for (const url of urls) {
          const entry = memory.get(url);
          if (!entry) continue;
          const cached = rememberedVerdict(entry, sensitivity, memoryExpectation(), { moderationProfile: settings.moderationProfile });
          if (cached.error) {
            memory.delete(url);
            dropped = true;
            continue;
          }
          out[url] = cached;
        }
        if (dropped) scheduleSave();
        sendResponse({ verdicts: out });
      })
      .catch(() => sendResponse({ verdicts: {} }));
    });
    });
    return true;
  }
  if (msg.type === "engineStatus") {
    engineStatus().then(sendResponse);
    return true;
  }
  if (msg.type === "warmUp") {
    warmUp().then(sendResponse);
    return true;
  }
  if (msg.type === "refreshBlocklist") {
    // A manual check from the settings page: try the remote file, then rebuild.
    refreshBlocklist()
      .then(() => applyRules())
      .then((count) => sendResponse({ count, ruleMode, ruleError }))
      .catch((err) => sendResponse({ error: String(err) }));
    return true;
  }
  if (msg.type === "signedUpdateStatus") {
    sendResponse({
      enabled: SIGNED_UPDATES_ENABLED,
      reason: SIGNED_UPDATES_ENABLED ? "ok" : SIGNED_UPDATES_DISABLED_REASON,
      trustedKeyPresent: Boolean(TRUSTED_PUBLIC_KEY_JWK),
    });
    return false;
  }
  if (msg.type === "applySignedUpdate") {
    if (!SIGNED_UPDATES_ENABLED) {
      sendResponse({ applied: false, reason: SIGNED_UPDATES_DISABLED_REASON });
      return false;
    }
    applySignedUpdate(msg.manifest)
      .then((result) => {
        if (result.applied) applyRules().catch(() => {});
        sendResponse(result);
      })
      .catch((err) => sendResponse({ applied: false, reason: String(err && err.message ? err.message : err) }));
    return true;
  }
  if (msg.type === "refreshRules") {
    applyRules()
      .then((count) => sendResponse({ count, ruleMode, ruleError }))
      .catch((err) => sendResponse({ error: String(err) }));
    return true;
  }
  if (msg.type === "ruleStatus") {
    // Read the disk, because the worker may be new and hold no value yet.
    chrome.storage.local
      .get({
        ruleMode: "off",
        ruleError: "",
        adultRulesetStatus: {
          id: BIG_RULESET_ID,
          requested: false,
          enabled: false,
          remainingStaticRuleCount: null,
          error: "",
          checkedAt: 0,
        },
      })
      .then((state) => sendResponse({
        ruleMode: state.ruleMode,
        ruleError: state.ruleError,
        adultRulesetStatus: state.adultRulesetStatus,
      }))
      .catch(() => sendResponse({ ruleMode: "off", ruleError: "could-not-read-rule-status" }));
    return true;
  }
  if (msg.type === "clearLocalPrivacyData") {
    (async () => {
      // Revoke consent first so in-flight work cannot persist additional data.
      if (consentRefreshPromise) await consentRefreshPromise.catch(() => {});
      consentGrantedCached = false;
      consentGeneration += 1;
      consentRefreshPromise = null;
      if (saveTimer) {
        clearTimeout(saveTimer);
        saveTimer = null;
      }
      if (rulesTimer) {
        clearTimeout(rulesTimer);
        rulesTimer = null;
      }
      await activityChain.catch(() => {});
      activityChain = Promise.resolve();
      if (memoryLoading) await memoryLoading.catch(() => {});
      await memoryWriteChain.catch(() => {});
      memoryWriteChain = Promise.resolve();
      if (saveTimer) {
        clearTimeout(saveTimer);
        saveTimer = null;
      }
      memory.clear();
      memoryLoading = null;
      activityCache = emptyActivity();
      aiSiteExitAt.clear();

      const dynamicRules = await chrome.declarativeNetRequest.getDynamicRules();
      if (dynamicRules.length) {
        await chrome.declarativeNetRequest.updateDynamicRules({
          removeRuleIds: dynamicRules.map((rule) => rule.id),
        });
      }
      if (typeof chrome.declarativeNetRequest.getSessionRules === "function") {
        const sessionRules = await chrome.declarativeNetRequest.getSessionRules();
        if (sessionRules.length) {
          await chrome.declarativeNetRequest.updateSessionRules({
            removeRuleIds: sessionRules.map((rule) => rule.id),
          });
        }
      }
      await chrome.alarms.clear("guardian-rules");
      await chrome.storage.local.clear();
      await chrome.storage.local.set({
        settings: { enabled: false, blockAdult: false },
        onboarding: defaultOnboardingState(),
      });
      consentRefreshPromise = null;
      await refreshConsentState();
      sendResponse({ ok: true, consentGranted: false });
    })().catch((error) => {
      sendResponse({ ok: false, error: String(error && error.message ? error.message : error) });
    });
    return true;
  }
  if (msg.type === "forgetMemory") {
    memory.clear();
    chrome.storage.local.set({ mediaMemory: {} }).then(() => sendResponse({ ok: true }));
    return true;
  }
  if (msg.type === "getPrivacyConsent") {
    isPrivacyConsentGranted().then((granted) => sendResponse({ granted })).catch(() => sendResponse({ granted: false }));
    return true;
  }
  if (msg.type === "resetPrivacyDisclosure") {
    resetPrivacyDisclosure().then(() => sendResponse({ ok: true })).catch(() => sendResponse({ ok: false }));
    return true;
  }
  return false;
});

chrome.runtime.onInstalled.addListener((details) => {
  disableRemoteUpdates().catch(() => {});
  applyRules().catch(() => {});
  chrome.alarms.create("guardian-rules", { periodInMinutes: 720 });
  // A new user sees what the extension does. An update opens no tab, because
  // that would steal a tab from someone who is working.
  if (details && details.reason === "install") openWelcome();
});


function openWelcome() {
  chrome.tabs.create({ url: chrome.runtime.getURL("onboarding.html") }).catch(() => {});
}

// Dynamic rules survive a restart, but a re-apply costs nothing and repairs a
// lost list.
chrome.runtime.onStartup.addListener(() => {
  disableRemoteUpdates().catch(() => {});
  applyRules().catch(() => {});
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name !== "guardian-rules") return;
  refreshBlocklist()
    .then(() => applyRules())
    .catch(() => {});
});

// The options page and the popup write one settings object. Rebuild the rules
// when it changes, so a switch works without a restart.
chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.settings || changes.onboarding) applyRulesSoon();
});
