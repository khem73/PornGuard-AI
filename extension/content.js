// PornGuard AI content script.
// Finds images and videos on the page, asks the background worker for a verdict,
// then blurs or hides what the detector flags.

(() => {
  const DEFAULTS = {
    enabled: true,
    mode: "blur",
    sensitivity: "medium",
    revealSuggestive: true,
    aiSiteExitMode: "explicit_and_suggestive",
    blockAdult: true,
    shorts: true,
    shortsPlatforms: { youtube: true, instagram: true, facebook: true },
    allowList: [],
    customKeywords: [],
  };

  const AI_DOWN = "PornGuard AI: the AI did not start. Reload the page.";
  const MODEL_FREE_CHIP =
    "Site and keyword blocking work. Image and video checks are unavailable.";

  const MAX_SCANS = 800;
  const MAX_CACHE = 500;
  const MAX_RETRY = 2; // a failed check is tried again, but not forever
  const MIN_SIZE = 96;
  const MAX_BACKGROUNDS = 60;
  const MAX_MUTATION_MEDIA_MARKS = 500;
  // Sprint 6 bounded per-page image scheduler. Four local in-flight image
  // requests leave room in the shared offscreen queue (max 8) for video frames.
  const MAX_IMAGE_IN_FLIGHT = 4;
  // Backpressure retry limit per element. A busy queue is transient, but an
  // element is not retried forever.
  const MAX_BUSY_RETRIES = 8;

  // Content scripts cannot import ES modules. The options page normalizes
  // allow-list entries with domains.js (full Public Suffix List snapshot).
  // Here we only match the exact host or its subdomains and do not strip
  // "www.", so an unnormalized "www.co.uk" entry can never allow "bad.co.uk".
  function validHostText(text) {
    if (!text || text.length > 253) return "";
    const labels = text.split(".");
    if (labels.length < 2) return "";
    for (const label of labels) {
      if (!label || label.length > 63) return "";
      if (!/^[a-z0-9-]+$/.test(label)) return "";
      if (label.startsWith("-") || label.endsWith("-")) return "";
    }
    return text;
  }

  function normalizeHostText(value) {
    let text = String(value == null ? "" : value).trim().toLowerCase();
    if (!text) return "";
    text = text.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
    text = text.replace(/^[^@/]*@/, "");
    text = text.split(/[/?#\\]/)[0];
    text = text.replace(/:\d+$/, "");
    text = text.replace(/^\*?\.+/, "").replace(/\.+$/, "");
    if (!text) return "";
    if (text.startsWith("www.")) {
      const rest = text.slice(4);
      if (rest.split(".").length >= 3 && validHostText(rest)) text = rest;
    }
    if (/[^\x00-\x7f]/.test(text)) {
      try {
        text = new URL(`http://${text}`).hostname.toLowerCase();
      } catch (err) {
        return "";
      }
    }
    return validHostText(text);
  }

  // Text normalization copied from extension/keywords.js so custom keyword
  // matching stays consistent. Keep them in sync.
  const ZERO_WIDTH = /[\u00AD\u200B-\u200D\u2060\uFEFF]/g;
  const LEET_DIGITS = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t" };
  function foldToken(token) {
    if (!/[a-z]/.test(token) || !/[013457]/.test(token)) return token;
    return token.replace(/[013457]/g, (digit) => LEET_DIGITS[digit] || digit);
  }
  function normalizeText(value) {
    if (typeof value !== "string") return "";
    let text = value.normalize("NFKC").toLowerCase();
    text = text.replace(ZERO_WIDTH, "");
    text = text.normalize("NFD").replace(/\p{M}+/gu, "");
    text = text.replace(/[_\-./\\]+/g, " ");
    text = text.replace(/[^\p{L}\p{N}]+/gu, " ");
    return text
      .split(/\s+/)
      .filter(Boolean)
      .map(foldToken)
      .join(" ");
  }
  function customEntryEnabled(entry) {
    return Boolean(entry && entry.enabled !== false && entry.text);
  }
  function matchCustomKeyword(value, entry) {
    if (!customEntryEnabled(entry)) return false;
    const text = normalizeText(value);
    if (!text) return false;
    const needle = normalizeText(entry.text);
    if (!needle) return false;
    const mode = entry.matchMode === "any_word" ? "any_word" : "exact_phrase";
    if (mode === "any_word") {
      const tokens = new Set(text.split(" "));
      return needle.split(" ").some((t) => tokens.has(t));
    }
    return ` ${text} `.includes(` ${needle} `);
  }
  function entriesForScope(scope) {
    return (settings.customKeywords || []).filter(
      (e) => customEntryEnabled(e) && (!Array.isArray(e.scopes) || e.scopes.includes(scope))
    );
  }

  // Feeds on these sites reuse one element for many pictures, and draw some
  // video posters as a CSS background.
  const SOCIAL_HOSTS = [
    "instagram.com",
    "reddit.com",
    "x.com",
    "twitter.com",
    "facebook.com",
    "tiktok.com",
  ];

  // Shorts and Reels: one separate detector per platform. Keep the host lists
  // and route shapes in step with extension/shorts_settings.js.
  const SHORTS_PLATFORMS = {
    youtube: {
      id: "youtube",
      hosts: ["youtube.com"],
      entrySelectors: [
        "ytd-reel-shelf-renderer",
        "ytm-reel-shelf-renderer",
        'a[href^="/shorts/"]',
        'a[href="/shorts"]',
        '[aria-label="Shorts"]',
      ],
      cardSelectors:
        "ytd-rich-item-renderer, ytd-video-renderer, ytd-grid-video-renderer, ytd-playlist-video-renderer, ytd-compact-video-renderer",
      routePattern: /^\/shorts(\/|$)/,
      playerSelectors: ["ytd-shorts", "ytd-reel-video-renderer", "#shorts-container", "main video"],
      notice: "PornGuard AI: YouTube Shorts are hidden. Open a normal video or page.",
    },
    instagram: {
      id: "instagram",
      hosts: ["instagram.com"],
      entrySelectors: [
        'a[href^="/reel/"]',
        'a[href^="/reels/"]',
        'a[href="/reels"]',
        '[aria-label="Reels"]',
      ],
      cardSelectors: "article, div[role='listitem']",
      routePattern: /^\/reels?(\/|$)/,
      playerSelectors: ["main video", "article video", "[role='main'] video"],
      notice: "PornGuard AI: Instagram Reels are hidden. Open a normal post or page.",
    },
    facebook: {
      id: "facebook",
      hosts: ["facebook.com"],
      entrySelectors: [
        'a[href*="/reel/"]',
        'a[href*="/reels/"]',
        "[aria-label=\"Reels\"]",
        "[aria-label=\"Reel\"]",
      ],
      cardSelectors: "div[role='article'], article",
      routePattern: /^\/(reels?|watch\/reel)(\/|$)/,
      playerSelectors: ["main video", "[role='main'] video", "div[role='article'] video"],
      notice: "PornGuard AI: Facebook Reels are hidden. Open a normal post or page.",
    },
  };
  const VIDEO_SAMPLE_MS = 1000;
  const MAX_VIDEO_SAMPLES = 20;
  // Bound local keyword inspection per scan to prevent unbounded page-text reads.
  const MAX_PAGE_URL_TEXT_CHARS = 8192;
  const MAX_PAGE_TITLE_CHARS = 2000;
  const MAX_VISIBLE_TEXT_CHARS = 100000;

  let settings = { ...DEFAULTS };
  let scans = 0;
  let blocked = 0;
  let failures = 0;
  let chip = null;
  let sweepTimer = null;
  let sweepInterval = null;
  let aiUnavailable = false;
  let privacyConsent = false;
  const PRIVACY_DISCLOSURE_VERSION = 1;
  function consentGrantedFromState(raw) {
    const pd = raw && raw.privacyDisclosure;
    return !!(pd && pd.accepted === true && pd.version === PRIVACY_DISCLOSURE_VERSION);
  }
  let aiExitRequested = false;
  let scanGeneration = 0;
  const verdictCache = new Map();
  const pending = new Map();

  // One <img> can show many pictures in a feed. The URL is the true key, so a
  // new picture in an old element gets a new scan.
  let lastUrl = new WeakMap();
  // A poster is a URL string, so this must be a Set. A WeakSet throws on a
  // string, and one throw stopped the whole sweep: no picture after the first
  // video was ever checked.
  const seenPosters = new Set();
  const MAX_POSTERS = 400;
  const videoTimers = new WeakMap();
  const activeVideos = new Set();
  // Activity-only bookkeeping: elements already reported to the worker so a
  // repeated sweep never counts the same item twice on this page load.
  let notScannedSeen = new WeakSet();
  let captureUnavailableVideos = new WeakSet();

  // Sprint 6 scheduler state and privacy-safe page workload telemetry.
  // Telemetry stores numbers only: no URLs, page text, images or frames.
  const imageQueue = [];
  let imageInFlight = 0;
  let discoveredImages = new WeakSet();
  let discoveryTimes = new WeakMap();
  let eligibleImages = new WeakSet();
  let videoTelemetry = new WeakMap();
  let nextVideoIndex = 0;
  let workloadSaveTimer = null;
  let workload = emptyWorkload();

  function emptyWorkload() {
    return {
      startedAt: Date.now(),
      updatedAt: Date.now(),
      images: {
        discovered: 0,
        eligible: 0,
        scheduled: 0,
        deduped: 0,
        completed: 0,
        failed: 0,
        terminalFailures: 0,
        busy: 0,
        retries: 0,
        removedBeforeDispatch: 0,
        removedDuringProcessing: 0,
        pending: 0,
        inFlight: 0,
        resultLatencyCount: 0,
        resultLatencyTotalMs: 0,
        resultLatencyMaxMs: 0,
        resultLatencyLastMs: null,
        resultLatencySamples: [],
        resultLatencyMedianMs: null,
        resultLatencyP95Ms: null,
      },
      videos: [],
    };
  }

  function snapshotWorkload() {
    workload.updatedAt = Date.now();
    workload.images.pending = imageQueue.length;
    workload.images.inFlight = imageInFlight;
    return JSON.parse(JSON.stringify(workload));
  }

  function saveWorkload() {
    // Never persist workload data without privacy consent.
    if (!privacyConsent) {
      if (workloadSaveTimer) {
        clearTimeout(workloadSaveTimer);
        workloadSaveTimer = null;
      }
      return;
    }
    if (workloadSaveTimer) return;
    workloadSaveTimer = setTimeout(() => {
      workloadSaveTimer = null;
      // Recheck consent inside the delayed callback.
      if (!privacyConsent) return;
      try {
        const saved = chrome.storage.local.set({ pageWorkload: snapshotWorkload() });
        if (saved && typeof saved.catch === "function") saved.catch(() => {});
      } catch (err) {}
    }, 400);
  }

  // ------------------------------------------------------------- settings

  async function loadSettings() {
    try {
      const stored = await chrome.storage.local.get(["settings", "aiMode", "onboarding"]);
      const savedSettings = stored.settings || {};
      settings = {
        ...DEFAULTS,
        ...savedSettings,
        shortsPlatforms: { ...DEFAULTS.shortsPlatforms, ...(savedSettings.shortsPlatforms || {}) },
      };
      // The worker writes this when it loads the rules. A model-free build
      // says so at once, so the first page does not send a scan per picture.
      if (stored.aiMode === "none") aiUnavailable = true;
      else if (stored.aiMode === "model") aiUnavailable = false;
      privacyConsent = consentGrantedFromState(stored.onboarding);
    } catch (err) {
      settings = { ...DEFAULTS };
      privacyConsent = false;
    }
    if (!privacyConsent) {
      // No DOM cleanup or chip before consent.
    } else if (!settings.enabled) {
      clearAll();
    } else {
      updateChip();
    }
  }

  // Serialize updates so two pictures that finish together do not overwrite
  // each other's count.
  let statsChain = Promise.resolve();
  function bumpStats(flagged) {
    statsChain = statsChain
      .then(async () => {
        const { stats } = await chrome.storage.local.get("stats");
        const next = stats || { scanned: 0, blocked: 0 };
        next.scanned += 1;
        if (flagged) next.blocked += 1;
        await chrome.storage.local.set({ stats: next });
      })
      .catch(() => {});
    return statsChain;
  }

  // ----------------------------------------------------------------- chip

  function showChip(text) {
    if (!chip) {
      chip = document.createElement("div");
      chip.id = "guardian-chip";
      (document.body || document.documentElement).appendChild(chip);
    }
    chip.textContent = text;
    chip.classList.add("guardian-chip-visible");
  }

  function hideChip() {
    if (chip) chip.classList.remove("guardian-chip-visible");
  }

  // One place for the on-page state. An allowlisted site and a disabled switch
  // hide the chip. AI unavailability is a separate state and never hides the
  // warning unless the site is allowlisted or protection is off.
  function updateChip() {
    if (!settings.enabled || siteAllowed()) {
      hideChip();
      return;
    }
    if (aiUnavailable) {
      showChip(MODEL_FREE_CHIP);
      return;
    }
    if (blocked > 0) {
      showChip(`PornGuard AI blocked ${blocked} item${blocked === 1 ? "" : "s"}`);
      return;
    }
    hideChip();
  }

  function isUnavailableResult(result) {
    return Boolean(result && (result.modelFree === true || result.reason === "model-not-bundled"));
  }

  // Real verdicts. "uncertain" is a distinct state, not a safe picture.
  function validVerdict(result) {
    if (!result || typeof result !== "object" || result.error || result.skipped === true || isUnavailableResult(result)) return "";
    const verdict = result.verdict;
    if (verdict === "explicit" || verdict === "suggestive" || verdict === "safe" || verdict === "uncertain") return verdict;
    return "";
  }

  // The build has no image model. Stop scanning pictures and videos, keep site
  // and keyword rules, and say so. No picture is marked as checked or safe.
  function markAiUnavailable() {
    aiUnavailable = true;
    stopAllVideos();
    updateChip();
  }

  // -------------------------------------------------------------- verdicts

  function revealOnce(event) {
    event.preventDefault();
    event.stopPropagation();
    const el = event.currentTarget;
    el.classList.remove("guardian-suggestive");
    el.removeAttribute("data-guardian");
    el.dataset.guardianRevealed = "1";
  }

  function requestAiSiteExit(category) {
    if (aiExitRequested) return;
    const mode = settings.aiSiteExitMode || "off";
    const enabled = category === "explicit"
      ? mode === "explicit_only" || mode === "explicit_and_suggestive"
      : category === "suggestive" && mode === "explicit_and_suggestive";
    if (!enabled) return;

    aiExitRequested = true;
    stopAllVideos();
    chrome.runtime.sendMessage({ type: "aiSiteExit", category })
      .then((reply) => {
        if (!reply || reply.redirected !== true) {
          aiExitRequested = false;
          scheduleSweep();
        }
      })
      .catch(() => {
        aiExitRequested = false;
        scheduleSweep();
      });
  }

  function applyVerdict(el, result) {
    // No answer is not a safe answer. A model-free build is reported as an
    // explicit unavailable state. Other failures are counted, told to the user
    // after three, and retried by the caller. A failed check never looks like a
    // clean picture.
    if (isUnavailableResult(result)) {
      markAiUnavailable();
      return "unavailable";
    }
    if (!settings.enabled || siteAllowed()) return "ignored";
    const verdict = validVerdict(result);
    if (!verdict) {
      noteFailure();
      return "retry";
    }

    failures = 0;
    if (verdict === "explicit") {
      el.classList.add("guardian-explicit");
      if (settings.mode === "hide") el.classList.add("guardian-hide");
      el.setAttribute("data-guardian", "explicit");
      if (el.tagName === "VIDEO") {
        try {
          el.pause();
        } catch (err) {}
      }
      blocked += 1;
      bumpStats(true);
      updateChip();
    } else if (verdict === "suggestive") {
      el.classList.add("guardian-suggestive");
      el.setAttribute("data-guardian", "suggestive");
      if (settings.revealSuggestive) {
        el.addEventListener("click", revealOnce, { once: true, capture: true });
      }
      blocked += 1;
      bumpStats(true);
      updateChip();
    } else if (verdict === "uncertain") {
      el.classList.add("guardian-uncertain");
      el.setAttribute("data-guardian", "uncertain");
      updateChip();
    } else {
      bumpStats(false);
      updateChip();
    }
    if (verdict === "explicit" || verdict === "suggestive") {
      requestAiSiteExit(verdict);
    }
    delete el.dataset.guardianRetry;
    return "done";
  }

  function cachedFor(url) {
    if (!url || url.startsWith("data:") || url.startsWith("blob:")) return null;
    return verdictCache.get(url) || null;
  }

  function cacheResult(url, result) {
    if (!url || url.startsWith("data:") || url.startsWith("blob:")) return;
    if (!validVerdict(result)) return;
    if (verdictCache.size >= MAX_CACHE) verdictCache.clear();
    verdictCache.set(url, result);
  }

  // Many elements can use one image URL. Share one request while it is in
  // flight, and cache a real verdict, so a page does not scan the same URL
  // again and again.
  function sharedClassify(url) {
    if (pending.has(url)) return pending.get(url);
    const generation = scanGeneration;
    let request;
    request = chrome.runtime
      .sendMessage({ type: "classify", url, mediaKind: "image" })
      .then((result) => {
        if (generation === scanGeneration && settings.enabled) cacheResult(url, result);
        return result;
      })
      .finally(() => {
        if (pending.get(url) === request) pending.delete(url);
      });
    pending.set(url, request);
    return request;
  }

  function noteFailure() {
    failures += 1;
    if (failures === 3 && settings.enabled && !siteAllowed() && !aiUnavailable) showChip(AI_DOWN);
  }

  // Send one activity event to the worker. Only an event name and a count are
  // sent; no URL, page text or image data is included.
  function sendActivityEvent(event, count) {
    try {
      chrome.runtime.sendMessage({ type: "activityEvent", event, count }).catch(() => {});
    } catch (err) {
      // activity reporting must never disturb page protection
    }
  }

  // Count media elements that are visible near the viewport but cannot be
  // scanned because AI image detection is unavailable or turned off. One count
  // per element per page load. These are never reported as clean.
  function reportNotScanned() {
    let count = 0;
    document.querySelectorAll("img, video").forEach((el) => {
      if (notScannedSeen.has(el)) return;
      if (!nearViewport(el)) return;
      if (!mediaUrl(el)) return;
      notScannedSeen.add(el);
      count += 1;
    });
    if (count > 0) sendActivityEvent("notScanned", count);
  }

  // Drop the "done" mark so the next sweep asks again, and give the scan
  // budget back. A picture that fails on a slow first scan still gets checked.
  function allowRetry(el) {
    const used = Number(el.dataset.guardianRetry || 0);
    if (used >= MAX_RETRY) return;
    el.dataset.guardianRetry = String(used + 1);
    lastUrl.delete(el);
    scans = Math.max(0, scans - 1);
  }

  // ------------------------------------------------------------ short feeds

  function entryHostname(value) {
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return value.hostname || value.domain || value.host || "";
    }
    return value;
  }
  function entryEnabled(value) {
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return value.enabled !== false;
    }
    return true;
  }
  function entryIncludesSubdomains(value) {
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return value.includeSubdomains !== false;
    }
    return true;
  }
  function siteAllowed() {
    const host = normalizeHostText(location.hostname);
    if (!host) return false;
    return (settings.allowList || []).some((d) => {
      if (!entryEnabled(d)) return false;
      const allowed = normalizeHostText(entryHostname(d));
      if (!allowed) return false;
      if (entryIncludesSubdomains(d)) {
        return host === allowed || host.endsWith("." + allowed);
      }
      return host === allowed;
    });
  }

  function onSocialSite() {
    const host = normalizeHostText(location.hostname);
    return SOCIAL_HOSTS.some((d) => host === d || host.endsWith("." + d));
  }

  function platformForHost() {
    const host = normalizeHostText(location.hostname);
    if (!host) return null;
    for (const id of Object.keys(SHORTS_PLATFORMS)) {
      const platform = SHORTS_PLATFORMS[id];
      if (platform.hosts.some((h) => host === h || host.endsWith("." + h))) return platform;
    }
    return null;
  }

  let shortsHref = "";
  let shortsNotice = null;

  function showShortsNotice(text, platformId) {
    if (!shortsNotice) {
      shortsNotice = document.createElement("div");
      shortsNotice.className = "guardian-shorts-notice";
      (document.body || document.documentElement).appendChild(shortsNotice);
    }
    shortsNotice.textContent = text;
    shortsNotice.dataset.platform = platformId;
  }

  function hideShortsNotice() {
    if (shortsNotice) {
      shortsNotice.remove();
      shortsNotice = null;
    }
  }

  function clearShorts(platformId) {
    document.querySelectorAll("[data-guardian-shorts]").forEach((el) => {
      if (!platformId || el.dataset.guardianShorts === platformId) {
        el.classList.remove("guardian-shorts-hidden");
        delete el.dataset.guardianShorts;
      }
    });
    if (!platformId || (shortsNotice && shortsNotice.dataset.platform === platformId)) hideShortsNotice();
  }

  function hideForPlatform(el, platform) {
    if (!el || el === document.body || el === document.documentElement) return false;
    if (el.dataset.guardianShorts === platform.id) return false;
    if (el.closest && el.closest(".guardian-shorts-hidden")) return false;
    el.classList.add("guardian-shorts-hidden");
    el.dataset.guardianShorts = platform.id;
    return true;
  }

  function applyPlatformShorts(platform) {
    let changed = 0;
    for (const selector of platform.entrySelectors) {
      let list = [];
      try {
        list = document.querySelectorAll(selector);
      } catch (err) {
        continue;
      }
      list.forEach((el) => {
        if (el.closest && el.closest(".guardian-shorts-hidden")) return;
        let target = el;
        if (el.matches && el.matches("a, [aria-label]")) {
          const card = el.closest ? el.closest(platform.cardSelectors) : null;
          if (card) target = card;
        }
        if (hideForPlatform(target, platform)) changed += 1;
      });
      if (changed > 400) break; // keep work bounded on very large pages
    }
    if (platform.routePattern.test(location.pathname || "")) {
      for (const selector of platform.playerSelectors) {
        let list = [];
        try {
          list = document.querySelectorAll(selector);
        } catch (err) {
          continue;
        }
        list.forEach((el) => {
          if (hideForPlatform(el, platform)) changed += 1;
        });
      }
      showShortsNotice(platform.notice, platform.id);
    } else if (shortsNotice && shortsNotice.dataset.platform === platform.id) {
      hideShortsNotice();
    }
    return changed;
  }

  function shortsActive(platform) {
    if (!settings.enabled) return false;
    if (siteAllowed()) return false;
    if (settings.shorts !== true) return false;
    const prefs = settings.shortsPlatforms || DEFAULTS.shortsPlatforms;
    return prefs[platform.id] !== false;
  }

  function applyShorts() {
    const platform = platformForHost();
    if (!platform) {
      hideShortsNotice();
      return;
    }
    if (!shortsActive(platform)) {
      clearShorts(platform.id);
      shortsHref = location.href;
      return;
    }
    // Single-page navigation: remove stale marks before applying the new route.
    if (shortsHref && shortsHref !== location.href) clearShorts(platform.id);
    shortsHref = location.href;
    try {
      applyPlatformShorts(platform);
    } catch (err) {
      // A defect in one platform must not stop keywords, media or other platforms.
    }
  }

  // ---------------------------------------------------------------- videos

  function captureFrame(video) {
    try {
      const w = video.videoWidth;
      const h = video.videoHeight;
      if (!w || !h) return null;
      if (w > 4096 || h > 4096 || w * h > 16 * 1024 * 1024) return null;
      const scale = Math.min(1, 320 / Math.max(w, h));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(w * scale);
      canvas.height = Math.round(h * scale);
      const ctx = canvas.getContext("2d");
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      return canvas.toDataURL("image/jpeg", 0.7);
    } catch (err) {
      return null; // cross-origin video: the canvas is tainted
    }
  }

  // A video that was flagged last time is blocked at once, before any frame is
  // taken. The worker keeps that memory on disk.
  async function checkVideoMemory(video, generation) {
    const url = video.currentSrc || video.src;
    if (!url || url.startsWith("blob:") || url.startsWith("data:")) return false;
    try {
      const res = await chrome.runtime.sendMessage({
        type: "cachedVerdicts",
        urls: [url],
        sensitivity: settings.sensitivity,
      });
      const hit = res && res.verdicts && res.verdicts[url];
      if (
        hit &&
        (hit.verdict === "explicit" || hit.verdict === "suggestive") &&
        generation === scanGeneration &&
        settings.enabled &&
        !siteAllowed()
      ) {
        applyVerdict(video, hit);
        return true;
      }
    } catch (err) {
      return false;
    }
    return false;
  }

  function stopVideo(video, reason = "") {
    const handle = videoTimers.get(video);
    if (handle) {
      if (typeof handle === "object" && handle.type === "video-frame") {
        handle.stopped = true;
        if (handle.fallback !== null && handle.fallback !== undefined) clearInterval(handle.fallback);
        if (handle.id !== null && typeof video.cancelVideoFrameCallback === "function") {
          try { video.cancelVideoFrameCallback(handle.id); } catch (err) {}
        }
      } else {
        clearInterval(typeof handle === "object" ? handle.id : handle);
      }
    }
    videoTimers.delete(video);
    activeVideos.delete(video);
    const rec = videoTelemetry.get(video);
    if (rec && reason) {
      if (reason === "removed") rec.removed = true;
      else if (reason === "source-changed") rec.sourceChanges = (rec.sourceChanges || 0) + 1;
      else if (reason === "ended") rec.ended = true;
      else if (reason === "flagged") rec.flagged = true;
      saveWorkload();
    }
  }

  function stopAllVideos() {
    for (const video of [...activeVideos]) stopVideo(video);
    activeVideos.clear();
  }

  function watchVideo(video) {
    if (videoTimers.has(video)) return;
    videoTimers.set(video, null);
    activeVideos.add(video);
    const generation = scanGeneration;
    checkVideoMemory(video, generation).then((known) => {
      if (generation !== scanGeneration || !settings.enabled || siteAllowed()) {
        stopVideo(video);
        return;
      }
      if (known) {
        // A known bad poster needs no frame sampling; release the entry so a
        // removed video does not stay in activeVideos forever.
        stopVideo(video);
        return;
      }
      startVideoSamples(video, generation);
    });
  }

  // A video poster is one still picture, and the page can always read it. On
  // Instagram and X the video frames are cross-origin, so the poster is often
  // the only picture we get.
  function scanPoster(video, generation) {
    const poster = video.poster;
    if (!poster || poster.startsWith("data:") || seenPosters.has(poster)) return;
    if (seenPosters.size >= MAX_POSTERS) seenPosters.clear();
    seenPosters.add(poster);
    sharedClassify(poster)
      .then((result) => {
        if (generation !== scanGeneration || !settings.enabled || siteAllowed()) return;
        if (video.poster !== poster) return;
        if (isUnavailableResult(result)) {
          markAiUnavailable();
          stopVideo(video);
          return;
        }
        if (!validVerdict(result)) {
          noteFailure();
          return;
        }
        if (result.verdict === "explicit" || result.verdict === "suggestive") {
          applyVerdict(video, result);
          stopVideo(video); // a known bad poster needs no frames
        }
      })
      .catch(() => {
        if (generation === scanGeneration && settings.enabled && !siteAllowed()) noteFailure();
      });
  }

  function startVideoSamples(video, generation) {
    let samples = 0;
    let inFlight = false;
    let wasPaused = false;
    let lastSampleAt = -Infinity;
    let rec = videoTelemetry.get(video);
    if (!rec) {
      rec = {
        index: nextVideoIndex++,
        framesSent: 0,
        framesCompleted: 0,
        busy: 0,
        failures: 0,
        unusableCaptures: 0,
        pausedTicks: 0,
        firstFrameAt: null,
        lastFrameAt: null,
        frameTimes: [],
        frameLatencyCount: 0,
        frameLatencyTotalMs: 0,
        frameLatencyMaxMs: 0,
        frameLatencySamples: [],
        frameLatencyMedianMs: null,
        frameLatencyP95Ms: null,
        removed: false,
      };
      videoTelemetry.set(video, rec);
      workload.videos.push(rec);
      if (workload.videos.length > 120) workload.videos.shift();
    }

    const recordFrameLatency = (startedAt) => {
      const elapsed = Math.max(0, performance.now() - startedAt);
      rec.frameLatencyCount += 1;
      rec.frameLatencyTotalMs += elapsed;
      rec.frameLatencyMaxMs = Math.max(rec.frameLatencyMaxMs, elapsed);
      rec.frameLatencySamples.push(elapsed);
      if (rec.frameLatencySamples.length > 50) rec.frameLatencySamples.shift();
      const sorted = [...rec.frameLatencySamples].sort((a, b) => a - b);
      const mid = Math.floor(sorted.length / 2);
      rec.frameLatencyMedianMs = Math.round(sorted.length % 2
        ? sorted[mid]
        : (sorted[mid - 1] + sorted[mid]) / 2);
      rec.frameLatencyP95Ms = Math.round(sorted[Math.max(0, Math.ceil(sorted.length * 0.95) - 1)]);
      saveWorkload();
    };

    const tick = async () => {
      // A single real frame is processed at a time. Extra display callbacks
      // are skipped while WASM inference or the shared queue is busy.
      if (inFlight) return;
      if (
        generation !== scanGeneration ||
        !settings.enabled ||
        !settings.blockAdult ||
        aiUnavailable ||
        siteAllowed()
      ) {
        stopVideo(video);
        return;
      }
      if (document.visibilityState === "hidden") return;
      if (!document.contains(video)) {
        stopVideo(video, "removed");
        return;
      }
      if (video.dataset.guardian || video.ended) {
        stopVideo(video, video.dataset.guardian ? "flagged" : "ended");
        return;
      }
      if (video.paused || video.readyState < 2) {
        if (video.paused) {
          wasPaused = true;
          rec.pausedTicks += 1;
          saveWorkload();
        }
        return;
      }
      if (samples >= MAX_VIDEO_SAMPLES) {
        stopVideo(video);
        return;
      }

      samples += 1;
      const frame = captureFrame(video);
      if (!frame) {
        rec.unusableCaptures += 1;
        if (!captureUnavailableVideos.has(video)) {
          captureUnavailableVideos.add(video);
          sendActivityEvent("captureUnavailable", 1);
        }
        saveWorkload();
        if (rec.unusableCaptures >= 2) stopVideo(video, "capture-unsupported");
        return;
      }
      if (wasPaused) {
        rec.resumedAfterPause = true;
        wasPaused = false;
      }
      rec.framesSent += 1;
      const now = Date.now();
      if (rec.firstFrameAt === null) rec.firstFrameAt = now;
      rec.lastFrameAt = now;
      rec.frameTimes.push(now);
      if (rec.frameTimes.length > 40) rec.frameTimes.shift();
      saveWorkload();

      inFlight = true;
      const frameStartedAt = performance.now();
      let result = null;
      try {
        result = await chrome.runtime.sendMessage({ type: "classifyData", dataUrl: frame, mediaKind: "video_frame" });
      } catch (err) {
        if (generation === scanGeneration && settings.enabled) {
          recordFrameLatency(frameStartedAt);
          rec.failures += 1;
          noteFailure();
          saveWorkload();
        }
        return;
      } finally {
        inFlight = false;
      }
      if (generation !== scanGeneration || !settings.enabled || siteAllowed()) return;
      recordFrameLatency(frameStartedAt);
      if (isUnavailableResult(result)) {
        markAiUnavailable();
        return;
      }
      if (result && result.error === "busy") {
        rec.busy += 1;
        saveWorkload();
        return;
      }
      const verdict = validVerdict(result);
      if (!verdict) {
        rec.failures += 1;
        saveWorkload();
        noteFailure();
        return;
      }
      rec.framesCompleted += 1;
      saveWorkload();
      if (verdict === "explicit" || verdict === "suggestive") {
        applyVerdict(video, result);
        if (verdict === "explicit") {
          const url = video.currentSrc || video.src;
          if (url && !url.startsWith("blob:") && !url.startsWith("data:")) {
            chrome.runtime
              .sendMessage({ type: "rememberMedia", url, result })
              .catch(() => {});
          }
        }
        stopVideo(video, "flagged");
      }
    };

    if (typeof video.requestVideoFrameCallback === "function") {
      const handle = {
        type: "video-frame",
        id: null,
        stopped: false,
        lastCallbackAt: performance.now(),
        fallback: null,
      };
      const onFrame = (now) => {
        if (handle.stopped || generation !== scanGeneration) return;
        handle.lastCallbackAt = performance.now();
        // Schedule the next callback before inference so stopVideo can cancel
        // it if this frame produces a positive result.
        handle.id = video.requestVideoFrameCallback(onFrame);
        if (now - lastSampleAt < VIDEO_SAMPLE_MS) return;
        lastSampleAt = now;
        tick().catch(() => {});
      };
      handle.id = video.requestVideoFrameCallback(onFrame);
      // One-second fallback interval. Some videos present no new compositor
      // frames for a while (a static frame, a loop boundary or a hidden
      // compositor), so rVFC alone can go silent. If no frame callback arrived
      // in the last interval, the timer samples instead with the same throttle
      // and the same in-flight guard. It never runs while frame callbacks flow.
      handle.fallback = setInterval(() => {
        if (handle.stopped) return;
        if (performance.now() - handle.lastCallbackAt < VIDEO_SAMPLE_MS) return;
        const now = performance.now();
        if (now - lastSampleAt < VIDEO_SAMPLE_MS) return;
        lastSampleAt = now;
        tick().catch(() => {});
      }, VIDEO_SAMPLE_MS);
      videoTimers.set(video, handle);
    } else {
      const timer = setInterval(() => {
        const now = performance.now();
        if (now - lastSampleAt < VIDEO_SAMPLE_MS) return;
        lastSampleAt = now;
        tick().catch(() => {});
      }, VIDEO_SAMPLE_MS);
      videoTimers.set(video, { type: "interval", id: timer });
    }
    activeVideos.add(video);
  }

  // ----------------------------------------------------------------- scan

  function nearViewport(el) {
    const rect = el.getBoundingClientRect();
    if (rect.width < MIN_SIZE || rect.height < MIN_SIZE) return false;
    return rect.bottom > -200 && rect.top < window.innerHeight + 600;
  }

  function mediaUrl(el) {
    return el.currentSrc || el.src || "";
  }

  function scanMedia(el) {
    if (aiExitRequested || !settings.enabled || !settings.blockAdult || scans >= MAX_SCANS) return;
    if (el.tagName !== "VIDEO") {
      if (!discoveredImages.has(el)) {
        discoveredImages.add(el);
        if (!discoveryTimes.has(el)) discoveryTimes.set(el, performance.now());
        workload.images.discovered += 1;
        saveWorkload();
      }
      if (!eligibleImages.has(el)) {
        const box = el.getBoundingClientRect();
        if (mediaUrl(el) && box.width >= MIN_SIZE && box.height >= MIN_SIZE) {
          eligibleImages.add(el);
          workload.images.eligible += 1;
          saveWorkload();
        }
      }
    }
    if (el.dataset.guardian || el.dataset.guardianRevealed) return;
    if (!nearViewport(el)) return;

    const url = mediaUrl(el);
    if (!url) return;
    if (lastUrl.get(el) === url) return; // already done, or sampling runs
    const previousUrl = lastUrl.get(el);
    lastUrl.set(el, url);
    if (el.tagName !== "VIDEO" && previousUrl) discoveryTimes.set(el, performance.now());
    scans += 1;
    const generation = scanGeneration;

    if (el.tagName === "VIDEO") {
      captureUnavailableVideos.delete(el);
      if (el.poster) scanPoster(el, generation);
      stopVideo(el, previousUrl ? "source-changed" : ""); // a new source starts new samples
      watchVideo(el);
      return;
    }

    const known = cachedFor(url);
    if (known) {
      workload.images.deduped += 1;
      workload.images.completed += 1;
      saveWorkload();
      applyVerdict(el, known);
      return;
    }
    scheduleImageJob(el, url, generation, discoveryTimes.get(el));
  }

  // --------------------------------------------------- image scheduler

  function scheduleImageJob(el, url, generation, discoveredAt = performance.now()) {
    if (generation !== scanGeneration) return;
    workload.images.scheduled += 1;
    imageQueue.push({ el, url, generation, discoveredAt });
    saveWorkload();
    drainImageQueue();
  }

  function recordImageResultLatency(job) {
    if (!Number.isFinite(job.discoveredAt)) return;
    const elapsed = Math.max(0, performance.now() - job.discoveredAt);
    const metrics = workload.images;
    metrics.resultLatencyCount += 1;
    metrics.resultLatencyTotalMs += elapsed;
    metrics.resultLatencyMaxMs = Math.max(metrics.resultLatencyMaxMs, elapsed);
    metrics.resultLatencyLastMs = Math.round(elapsed);
    metrics.resultLatencySamples.push(elapsed);
    if (metrics.resultLatencySamples.length > 50) metrics.resultLatencySamples.shift();
    const sorted = [...metrics.resultLatencySamples].sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    metrics.resultLatencyMedianMs = Math.round(sorted.length % 2
      ? sorted[mid]
      : (sorted[mid - 1] + sorted[mid]) / 2);
    metrics.resultLatencyP95Ms = Math.round(sorted[Math.max(0, Math.ceil(sorted.length * 0.95) - 1)]);
  }

  function handleImageResult(job, result) {
    const { el, url, generation } = job;
    if (generation !== scanGeneration || !settings.enabled) return;
    if (!document.contains(el)) {
      workload.images.removedDuringProcessing += 1;
      saveWorkload();
      return;
    }
    if (result && result.error === "busy") {
      workload.images.busy += 1;
      lastUrl.delete(el);
      scans = Math.max(0, scans - 1);
      const used = Number(el.dataset.guardianBusy || 0);
      if (used >= MAX_BUSY_RETRIES) {
        // Bounded retries exhausted. Leave the element unmarked (never safe).
        lastUrl.set(el, url);
        workload.images.terminalFailures += 1;
        saveWorkload();
        return;
      }
      el.dataset.guardianBusy = String(used + 1);
      workload.images.retries += 1;
      saveWorkload();
      return;
    }
    recordImageResultLatency(job);
    if (result && !result.error && validVerdict(result)) {
      workload.images.completed += 1;
    }
    const outcome = applyVerdict(el, result);
    if (outcome === "retry") {
      const before = Number(el.dataset.guardianRetry || 0);
      allowRetry(el);
      const after = Number(el.dataset.guardianRetry || 0);
      if (after > before) {
        workload.images.retries += 1;
      } else {
        workload.images.failed += 1;
        workload.images.terminalFailures += 1;
      }
    }
    saveWorkload();
  }

  function drainImageQueue() {
    if (aiExitRequested || !settings.enabled || document.visibilityState === "hidden") return;
    while (imageQueue.length > 0 && imageInFlight < MAX_IMAGE_IN_FLIGHT) {
      const job = imageQueue.shift();
      const { el, url, generation } = job;
      if (generation !== scanGeneration) continue;
      if (!document.contains(el)) {
        workload.images.removedBeforeDispatch += 1;
        lastUrl.delete(el);
        scans = Math.max(0, scans - 1);
        saveWorkload();
        continue;
      }
      if (el.dataset.guardian || el.dataset.guardianRevealed) continue;
      const known = cachedFor(url);
      if (known) {
        workload.images.deduped += 1;
        workload.images.completed += 1;
        applyVerdict(el, known);
        saveWorkload();
        continue;
      }
      const dedupe = pending.has(url);
      if (dedupe) workload.images.deduped += 1;
      imageInFlight += 1;
      saveWorkload();
      let request;
      if (url.startsWith("data:")) {
        request = chrome.runtime.sendMessage({ type: "classifyData", dataUrl: url, mediaKind: "image" });
      } else {
        request = sharedClassify(url);
      }
      Promise.resolve(request)
        .then((result) => {
          if (job.generation !== scanGeneration) return;
          imageInFlight = Math.max(0, imageInFlight - 1);
          handleImageResult(job, result);
          drainImageQueue();
        })
        .catch(() => {
          if (job.generation !== scanGeneration) return;
          imageInFlight = Math.max(0, imageInFlight - 1);
          recordImageResultLatency(job);
          if (settings.enabled) {
            workload.images.failed += 1;
            saveWorkload();
            noteFailure();
            allowRetry(el);
          }
          drainImageQueue();
        });
    }
  }

  // X and Reddit draw some video posters as a CSS background. There is no <img>
  // element, so read the background image of the element.
  function backgroundUrl(el) {
    const text = (el.style && el.style.backgroundImage) || "";
    const match = /url\(["']?(.*?)["']?\)/.exec(text);
    return match ? match[1] : "";
  }

  function scanBackgrounds() {
    let budget = MAX_BACKGROUNDS;
    const list = document.querySelectorAll(
      'div[style*="background-image"], span[style*="background-image"]'
    );
    for (const el of list) {
      if (budget <= 0 || scans >= MAX_SCANS) return;
      if (el.dataset.guardian || el.dataset.guardianRevealed) continue;
      const url = backgroundUrl(el);
      if (!url || !/^https?:/i.test(url)) continue;
      if (lastUrl.get(el) === url) continue;
      if (!nearViewport(el)) continue;
      lastUrl.set(el, url);
      scans += 1;
      budget -= 1;
      const generation = scanGeneration;
      const known = cachedFor(url);
      if (known) {
        workload.images.deduped += 1;
        applyVerdict(el, known);
        continue;
      }
      scheduleImageJob(el, url, generation);
    }
  }

  function handleVisibility() {
    if (document.visibilityState === "visible") {
      scheduleSweep();
      drainImageQueue();
    }
  }

  function sweep() {
    if (!privacyConsent) return;
    if (aiExitRequested || !settings.enabled || document.visibilityState === "hidden") return;
    if (siteAllowed()) {
      clearAll();
      return;
    }
    applyShorts();
    if (aiUnavailable) updateChip();
    scheduleKeywordScan();
    if (settings.blockAdult && !aiUnavailable) {
      document.querySelectorAll("img, video").forEach(scanMedia);
      if (onSocialSite()) scanBackgrounds();
    } else {
      reportNotScanned();
    }
  }

  function startSweepTimer() {
    if (!sweepInterval) sweepInterval = setInterval(sweep, 2500);
  }

  function stopSweepTimer() {
    if (!sweepInterval) return;
    clearInterval(sweepInterval);
    sweepInterval = null;
  }

  function scheduleSweep() {
    if (!privacyConsent) return;
    if (sweepTimer) return;
    sweepTimer = setTimeout(() => {
      sweepTimer = null;
      sweep();
      scheduleKeywordScan();
    }, 120);
  }

  function customUrlText() {
    try {
      const parsed = new URL(location.href);
      const decode = (t) => {
        try {
          return decodeURIComponent(t);
        } catch (err) {
          return t;
        }
      };
      const host = parsed.hostname.replace(/^www\./, "");
      return [host, decode(parsed.pathname), decode(parsed.search), decode(parsed.hash)].join(" ").slice(0, MAX_PAGE_URL_TEXT_CHARS);
    } catch (err) {
      return String(location.href || "").slice(0, MAX_PAGE_URL_TEXT_CHARS);
    }
  }

  let keywordOverlay = null;
  function showKeywordOverlay(message) {
    if (keywordOverlay) return;
    keywordOverlay = document.createElement("div");
    keywordOverlay.className = "guardian-keyword-overlay";
    keywordOverlay.textContent = message;
    (document.body || document.documentElement).appendChild(keywordOverlay);
  }
  function hideKeywordOverlay() {
    if (keywordOverlay) {
      keywordOverlay.remove();
      keywordOverlay = null;
    }
  }
  function enforceUrlKeywords() {
    if (!privacyConsent) return;
    if (!settings.enabled) return;
    if (String(location.href || "").includes("blocked.html")) return;
    const entries = entriesForScope("url");
    if (!entries.length) return;
    if (entries.some((e) => matchCustomKeyword(customUrlText(), e))) {
      try {
        if (typeof window.location.replace === "function") window.location.replace(chrome.runtime.getURL("blocked.html"));
      } catch (err) {}
    }
  }
  function enforceTitleKeywords() {
    if (!privacyConsent || !settings.enabled) {
      hideKeywordOverlay();
      return;
    }
    const entries = entriesForScope("title");
    if (!entries.length) {
      hideKeywordOverlay();
      return;
    }
    if (entries.some((e) => matchCustomKeyword(String(document.title || "").slice(0, MAX_PAGE_TITLE_CHARS), e))) {
      showKeywordOverlay("PornGuard AI: this page matches a blocked keyword.");
    } else {
      hideKeywordOverlay();
    }
  }
  function isExcludedElement(el) {
    if (!el) return true;
    const tag = String(el.tagName || "").toUpperCase();
    if ("SCRIPT STYLE NOSCRIPT INPUT TEXTAREA SELECT OPTION".split(" ").includes(tag)) return true;
    if (el.isContentEditable) return true;
    let cur = el;
    while (cur && cur !== document.body && cur !== document.documentElement) {
      if (cur.isContentEditable) return true;
      let style = null;
      try {
        style = window.getComputedStyle ? window.getComputedStyle(cur) : null;
      } catch (err) {
        style = null;
      }
      if (style && (style.display === "none" || style.visibility === "hidden")) return true;
      cur = cur.parentElement;
    }
    return false;
  }
  function safeContainer(node) {
    let el = node && node.parentElement;
    while (el && el !== document.body && el !== document.documentElement) {
      if (el.matches && el.matches('article, li, section, [role="listitem"], .card, .post, .item, .entry')) return el;
      if (el.parentElement === document.body || el.parentElement === document.documentElement) {
        const tag = String(el.tagName || "").toUpperCase();
        if (tag === "DIV" || tag === "SECTION" || tag === "ARTICLE" || tag === "LI" || tag === "ASIDE") return el;
        return null;
      }
      el = el.parentElement;
    }
    return null;
  }
  function applyVisibleKeywordBlocks() {
    if (!privacyConsent || !settings.enabled || !document.createTreeWalker) return;
    const entries = entriesForScope("visible_text");
    document.querySelectorAll(".guardian-keyword-hidden").forEach((el) => el.classList.remove("guardian-keyword-hidden"));
    if (!entries.length) return;
    const root = document.body || document.documentElement;
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    let count = 0;
    let charsRead = 0;
    const toHide = new Set();
    while ((node = walker.nextNode()) && count < 5000 && charsRead < MAX_VISIBLE_TEXT_CHARS) {
      count++;
      const parent = node.parentElement;
      if (!parent || isExcludedElement(parent)) continue;
      const remaining = MAX_VISIBLE_TEXT_CHARS - charsRead;
      const txt = typeof node.substringData === "function"
        ? node.substringData(0, remaining)
        : String(node.nodeValue || "").slice(0, remaining);
      charsRead += txt.length;
      if (!normalizeText(txt)) continue;
      if (entries.some((e) => matchCustomKeyword(txt, e))) {
        const container = safeContainer(node);
        if (container) toHide.add(container);
      }
    }
    toHide.forEach((el) => el.classList.add("guardian-keyword-hidden"));
  }
  let keywordScanTimer = null;
  function scheduleKeywordScan() {
    if (keywordScanTimer) return;
    keywordScanTimer = setTimeout(() => {
      keywordScanTimer = null;
      try {
        enforceTitleKeywords();
        applyVisibleKeywordBlocks();
      } catch (err) {}
    }, 300);
  }

  function clearAll() {
    scanGeneration += 1;
    // Cancel any pending workload save so cleanup cannot persist stale data.
    if (workloadSaveTimer) {
      clearTimeout(workloadSaveTimer);
      workloadSaveTimer = null;
    }
    stopAllVideos();
    clearShorts();
    document.querySelectorAll("[data-guardian]").forEach((el) => {
      el.classList.remove("guardian-explicit", "guardian-suggestive", "guardian-hide");
      el.removeAttribute("data-guardian");
    });
    hideChip();
    lastUrl = new WeakMap();
    notScannedSeen = new WeakSet();
    captureUnavailableVideos = new WeakSet();
    discoveredImages = new WeakSet();
    discoveryTimes = new WeakMap();
    eligibleImages = new WeakSet();
    videoTelemetry = new WeakMap();
    nextVideoIndex = 0;
    imageQueue.length = 0;
    imageInFlight = 0;
    workload = emptyWorkload();
    seenPosters.clear();
    verdictCache.clear();
    pending.clear();
    scans = 0;
    failures = 0;
    blocked = 0;
    if (privacyConsent) saveWorkload();
  }

  // ----------------------------------------------------------------- init

  function markInsertedImages(records) {
    const insertedAt = performance.now();
    let budget = MAX_MUTATION_MEDIA_MARKS;
    for (const record of records || []) {
      for (const node of record.addedNodes || []) {
        if (budget <= 0) return;
        if (!node || node.nodeType !== 1) continue;
        if (node.tagName === "IMG" && !discoveryTimes.has(node)) {
          discoveryTimes.set(node, insertedAt);
          budget -= 1;
        }
        if (budget <= 0 || typeof node.querySelectorAll !== "function") continue;
        for (const image of node.querySelectorAll("img")) {
          if (budget <= 0) break;
          if (!discoveryTimes.has(image)) {
            discoveryTimes.set(image, insertedAt);
            budget -= 1;
          }
        }
      }
    }
  }

  // Protection lifecycle. Observers/listeners are installed only after consent.
  let protectionStarted = false;
  let mutationObserver = null;
  const pageListeners = [];
  function addPageListener(target, event, handler, options) {
    target.addEventListener(event, handler, options);
    pageListeners.push({ target, event, handler, options });
  }
  function removeAllPageListeners() {
    for (const l of pageListeners) {
      try { l.target.removeEventListener(l.event, l.handler, l.options); } catch (e) {}
    }
    pageListeners.length = 0;
  }
  function startProtection() {
    if (protectionStarted) return;
    if (!privacyConsent) return;
    // Reset workload tracking on (re)acceptance.
    if (workloadSaveTimer) {
      clearTimeout(workloadSaveTimer);
      workloadSaveTimer = null;
    }
    workload = emptyWorkload();
    protectionStarted = true;
    if (settings.enabled) {
      enforceUrlKeywords();
      sweep();
      startSweepTimer();
    }
    mutationObserver = new MutationObserver((records) => {
      markInsertedImages(records);
      scheduleSweep();
    });
    try { mutationObserver.observe(document.documentElement, { childList: true, subtree: true }); } catch (e) {}
    addPageListener(window, "scroll", scheduleSweep, { passive: true });
    addPageListener(window, "popstate", scheduleSweep);
    addPageListener(window, "hashchange", scheduleSweep);
    addPageListener(window, "pageshow", (event) => {
      if (event.persisted) {
        clearAll();
        sweep();
      }
    });
    addPageListener(document, "visibilitychange", handleVisibility);
    updateChip();
  }
  function stopProtection() {
    if (!protectionStarted) return;
    protectionStarted = false;
    scanGeneration += 1; // invalidate stale async results
    if (workloadSaveTimer) {
      clearTimeout(workloadSaveTimer);
      workloadSaveTimer = null;
    }
    try { clearAll(); } catch (e) {}
    stopSweepTimer();
    try { hideKeywordOverlay(); } catch (e) {}
    if (mutationObserver) {
      try { mutationObserver.disconnect(); } catch (e) {}
      mutationObserver = null;
    }
    removeAllPageListeners();
    try { updateChip(); } catch (e) {}
  }

  function start() {
    loadSettings().then(() => {
      if (privacyConsent) startProtection();
    });
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local") return;
    const hasSettings = Boolean(changes.settings);
    const hasAiMode = Boolean(changes.aiMode);
    const hasOnboarding = Boolean(changes.onboarding);
    if (!hasSettings && !hasAiMode && !hasOnboarding) return;
    const wasEnabled = settings.enabled;
    const wasConsent = privacyConsent;
    if (hasSettings) {
      const nextSettings = changes.settings.newValue || {};
      settings = {
        ...DEFAULTS,
        ...nextSettings,
        shortsPlatforms: { ...DEFAULTS.shortsPlatforms, ...(nextSettings.shortsPlatforms || {}) },
      };
    }
    if (hasAiMode) {
      if (changes.aiMode.newValue === "none") {
        aiUnavailable = true;
        stopAllVideos();
      } else if (changes.aiMode.newValue === "model") {
        aiUnavailable = false;
      }
    }
    if (hasOnboarding) {
      privacyConsent = consentGrantedFromState(changes.onboarding.newValue);
    }
    if (!privacyConsent) {
      if (wasConsent) stopProtection();
      else {
        stopSweepTimer();
        hideKeywordOverlay();
      }
      return;
    }
    if (!settings.enabled) {
      if (protectionStarted) {
        clearAll();
        stopSweepTimer();
        hideKeywordOverlay();
      }
      updateChip();
      return;
    }
    if (!protectionStarted) {
      startProtection();
      return;
    }
    // consent present and enabled
    enforceUrlKeywords();
    if (!wasEnabled) {
      clearAll();
      startSweepTimer();
    }
    updateChip();
    sweep();
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
