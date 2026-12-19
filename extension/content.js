// PornGuard AI content script.
// Finds images and videos on the page, asks the background worker for a verdict,
// then blurs or hides what the detector flags.

(() => {
  const DEFAULTS = {
    enabled: true,
    mode: "blur",
    sensitivity: "medium",
    revealSuggestive: true,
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
  const VIDEO_SAMPLE_MS = 2500;
  const MAX_VIDEO_SAMPLES = 20;

  let settings = { ...DEFAULTS };
  let scans = 0;
  let blocked = 0;
  let failures = 0;
  let chip = null;
  let sweepTimer = null;
  let sweepInterval = null;
  let aiUnavailable = false;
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

  // ------------------------------------------------------------- settings

  async function loadSettings() {
    try {
      const stored = await chrome.storage.local.get(["settings", "aiMode"]);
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
    } catch (err) {
      settings = { ...DEFAULTS };
    }
    if (!settings.enabled) clearAll();
    else updateChip();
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

  // Only these three strings are real verdicts. Anything else is uncertain.
  function validVerdict(result) {
    if (!result || typeof result !== "object" || result.error || isUnavailableResult(result)) return "";
    const verdict = result.verdict;
    if (verdict === "explicit" || verdict === "suggestive" || verdict === "safe") return verdict;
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
    } else {
      bumpStats(false);
      updateChip();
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

  function stopVideo(video) {
    const timer = videoTimers.get(video);
    if (timer) clearInterval(timer);
    videoTimers.delete(video);
    activeVideos.delete(video);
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
    const timer = setInterval(async () => {
      // Guard against overlapping async ticks: if a previous inference is
      // still running, skip this tick instead of starting a second one.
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
      if (video.dataset.guardian || video.ended || !document.contains(video)) {
        stopVideo(video);
        return;
      }
      if (video.paused || video.readyState < 2) return;
      if (samples >= MAX_VIDEO_SAMPLES) {
        stopVideo(video);
        return;
      }
      samples += 1;
      const frame = captureFrame(video);
      if (!frame) {
        if (!captureUnavailableVideos.has(video)) {
          captureUnavailableVideos.add(video);
          sendActivityEvent("captureUnavailable", 1);
        }
        return;
      }
      if (samples >= MAX_VIDEO_SAMPLES) stopVideo(video);
      inFlight = true;
      let result = null;
      try {
        result = await chrome.runtime.sendMessage({ type: "classifyData", dataUrl: frame, mediaKind: "video_frame" });
      } catch (err) {
        if (generation === scanGeneration && settings.enabled) noteFailure();
        return;
      } finally {
        inFlight = false;
      }
      if (generation !== scanGeneration || !settings.enabled || siteAllowed()) return;
      if (isUnavailableResult(result)) {
        markAiUnavailable();
        return;
      }
      // Backpressure from the queue is not a failed inference; just try again
      // on the next sample tick.
      if (result && result.error === "busy") return;
      const verdict = validVerdict(result);
      if (!verdict) {
        noteFailure();
        return;
      }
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
        stopVideo(video);
      }
    }, VIDEO_SAMPLE_MS);
    videoTimers.set(video, timer);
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
    if (!settings.enabled || !settings.blockAdult || scans >= MAX_SCANS) return;
    if (el.dataset.guardian || el.dataset.guardianRevealed) return;
    if (!nearViewport(el)) return;

    const url = mediaUrl(el);
    if (!url) return;
    if (lastUrl.get(el) === url) return; // already done, or sampling runs
    lastUrl.set(el, url);
    scans += 1;
    const generation = scanGeneration;

    if (el.tagName === "VIDEO") {
      captureUnavailableVideos.delete(el);
      if (el.poster) scanPoster(el, generation);
      stopVideo(el); // a new source starts new samples
      watchVideo(el);
      return;
    }

    const known = cachedFor(url);
    if (known) {
      applyVerdict(el, known);
      return;
    }

    const request = url.startsWith("data:")
      ? chrome.runtime.sendMessage({ type: "classifyData", dataUrl: url, mediaKind: "image" })
      : sharedClassify(url);

    request
      .then((result) => {
        if (generation !== scanGeneration || !settings.enabled) return;
        // A busy queue is backpressure, not a failed inference. Retry on the
        // next sweep without consuming a retry token or counting a failure.
        if (result && result.error === "busy") {
          lastUrl.delete(el);
          scans = Math.max(0, scans - 1);
          return;
        }
        if (applyVerdict(el, result) === "retry") allowRetry(el);
      })
      .catch(() => {
        if (generation !== scanGeneration || !settings.enabled) return;
        noteFailure();
        allowRetry(el);
      });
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
        applyVerdict(el, known);
        continue;
      }
      sharedClassify(url)
        .then((result) => {
          if (generation !== scanGeneration || !settings.enabled) return;
          if (result && result.error === "busy") {
            lastUrl.delete(el);
            scans = Math.max(0, scans - 1);
            return;
          }
          if (applyVerdict(el, result) === "retry") allowRetry(el);
        })
        .catch(() => {
          if (generation !== scanGeneration || !settings.enabled) return;
          noteFailure();
          allowRetry(el);
        });
    }
  }

  function sweep() {
    if (!settings.enabled || document.visibilityState === "hidden") return;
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
    if (sweepTimer) return;
    sweepTimer = setTimeout(() => {
      sweepTimer = null;
      sweep();
      scheduleKeywordScan();
    }, 400);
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
      return [host, decode(parsed.pathname), decode(parsed.search), decode(parsed.hash)].join(" ");
    } catch (err) {
      return String(location.href || "");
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
    if (!settings.enabled) {
      hideKeywordOverlay();
      return;
    }
    const entries = entriesForScope("title");
    if (!entries.length) {
      hideKeywordOverlay();
      return;
    }
    if (entries.some((e) => matchCustomKeyword(document.title || "", e))) {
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
    if (!settings.enabled || !document.createTreeWalker) return;
    const entries = entriesForScope("visible_text");
    document.querySelectorAll(".guardian-keyword-hidden").forEach((el) => el.classList.remove("guardian-keyword-hidden"));
    if (!entries.length) return;
    const root = document.body || document.documentElement;
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    let count = 0;
    const toHide = new Set();
    while ((node = walker.nextNode()) && count < 5000) {
      count++;
      const parent = node.parentElement;
      if (!parent || isExcludedElement(parent)) continue;
      const txt = node.nodeValue || "";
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
    seenPosters.clear();
    verdictCache.clear();
    pending.clear();
    scans = 0;
    failures = 0;
    blocked = 0;
  }

  // ----------------------------------------------------------------- init

  function start() {
    loadSettings().then(() => {
      if (settings.enabled) {
        enforceUrlKeywords();
        sweep();
        startSweepTimer();
      }
      const observer = new MutationObserver(scheduleSweep);
      observer.observe(document.documentElement, { childList: true, subtree: true });
      window.addEventListener("scroll", scheduleSweep, { passive: true });
      window.addEventListener("popstate", scheduleSweep);
      window.addEventListener("hashchange", scheduleSweep);
    });
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local") return;
    const hasSettings = Boolean(changes.settings);
    const hasAiMode = Boolean(changes.aiMode);
    if (!hasSettings && !hasAiMode) return;
    const wasEnabled = settings.enabled;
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
    if (!settings.enabled) {
      clearAll();
      stopSweepTimer();
      hideKeywordOverlay();
    } else {
      enforceUrlKeywords();
      if (!wasEnabled) {
        clearAll();
        startSweepTimer();
      }
      updateChip();
      sweep();
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
