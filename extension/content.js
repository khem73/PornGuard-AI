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
    allowList: [],
  };

  const AI_DOWN = "PornGuard AI: the AI did not start. Reload the page.";
  const MODEL_FREE_CHIP =
    "AI image detection is unavailable in this build. Site and keyword blocking still works.";

  const MAX_SCANS = 800;
  const MAX_CACHE = 500;
  const MAX_RETRY = 2; // a failed check is tried again, but not forever
  const MIN_SIZE = 96;
  const MAX_BACKGROUNDS = 60;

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

  // Shorts and Reels feeds. A link is hidden with the card around it.
  const SHORTS_SELECTORS = [
    "ytd-reel-shelf-renderer",
    "ytd-shorts",
    "ytm-reel-shelf-renderer",
    'a[href^="/shorts/"]',
    'a[href^="/reel/"]',
    'a[href^="/reels/"]',
    '[aria-label="Reels"]',
    '[aria-label="Shorts"]',
  ];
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

  // ------------------------------------------------------------- settings

  async function loadSettings() {
    try {
      const stored = await chrome.storage.local.get(["settings", "aiMode"]);
      settings = { ...DEFAULTS, ...(stored.settings || {}) };
      // The worker writes this when it loads the rules. A model-free build
      // says so at once, so the first page does not send a scan per picture.
      if (stored.aiMode === "none") aiUnavailable = true;
    } catch (err) {
      settings = { ...DEFAULTS };
    }
    if (!settings.enabled) clearAll();
    else if (aiUnavailable) showChip(MODEL_FREE_CHIP);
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

  function updateChip() {
    if (aiUnavailable) showChip(MODEL_FREE_CHIP);
    else if (blocked > 0) showChip(`PornGuard AI blocked ${blocked} item${blocked === 1 ? "" : "s"}`);
  }

  // The build has no image model. Stop scanning pictures, keep site and keyword
  // rules, and say so. No picture is marked as checked or safe.
  function markAiUnavailable() {
    if (aiUnavailable) return;
    aiUnavailable = true;
    showChip(MODEL_FREE_CHIP);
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
    if (!result || result.error || !result.verdict) {
      if (result && (result.modelFree || result.reason === "model-not-bundled")) {
        markAiUnavailable();
        return "unavailable";
      }
      noteFailure();
      return "retry";
    }

    failures = 0;
    const verdict = result.verdict;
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
      if (blocked === 0 && chip && !aiUnavailable) chip.classList.remove("guardian-chip-visible");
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
    if (!result || result.error || !result.verdict) return;
    if (verdictCache.size >= MAX_CACHE) verdictCache.clear();
    verdictCache.set(url, result);
  }

  // Many elements can use one image URL. Share one request while it is in
  // flight, and cache a real verdict, so a page does not scan the same URL
  // again and again.
  function sharedClassify(url) {
    if (pending.has(url)) return pending.get(url);
    const request = chrome.runtime
      .sendMessage({ type: "classify", url })
      .then((result) => {
        cacheResult(url, result);
        return result;
      })
      .finally(() => pending.delete(url));
    pending.set(url, request);
    return request;
  }

  function noteFailure() {
    failures += 1;
    if (failures === 3) showChip(AI_DOWN);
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

  function siteAllowed() {
    const host = location.hostname.toLowerCase();
    return (settings.allowList || []).some((d) => host === d || host.endsWith("." + d));
  }

  function onSocialSite() {
    const host = location.hostname.toLowerCase();
    return SOCIAL_HOSTS.some((d) => host === d || host.endsWith("." + d));
  }

  function applyShorts() {
    if (!settings.shorts) return;
    for (const selector of SHORTS_SELECTORS) {
      document.querySelectorAll(selector).forEach((el) => {
        const card =
          el.closest(
            "ytd-rich-item-renderer, ytd-item-section-renderer, article, li, div[role='listitem']"
          ) || el;
        card.classList.add("guardian-shorts-hidden");
      });
    }
    if (/^\/(shorts|reels?)\//.test(location.pathname)) {
      document.querySelectorAll("main video, article video").forEach((video) => {
        video.classList.add("guardian-shorts-hidden");
      });
      showChip("PornGuard AI: short videos are off. Open a normal page.");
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
  async function checkVideoMemory(video) {
    const url = video.currentSrc || video.src;
    if (!url || url.startsWith("blob:") || url.startsWith("data:")) return false;
    try {
      const res = await chrome.runtime.sendMessage({
        type: "cachedVerdicts",
        urls: [url],
        sensitivity: settings.sensitivity,
      });
      const hit = res && res.verdicts && res.verdicts[url];
      if (hit && (hit.verdict === "explicit" || hit.verdict === "suggestive")) {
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
  }

  function watchVideo(video) {
    if (videoTimers.has(video)) return;
    videoTimers.set(video, null);
    checkVideoMemory(video).then((known) => {
      if (!known) startVideoSamples(video);
    });
  }

  // A video poster is one still picture, and the page can always read it. On
  // Instagram and X the video frames are cross-origin, so the poster is often
  // the only picture we get.
  function scanPoster(video) {
    const poster = video.poster;
    if (!poster || poster.startsWith("data:") || seenPosters.has(poster)) return;
    if (seenPosters.size >= MAX_POSTERS) seenPosters.clear();
    seenPosters.add(poster);
    chrome.runtime
      .sendMessage({ type: "classify", url: poster })
      .then((result) => {
        if (result && (result.modelFree || result.reason === "model-not-bundled")) {
          markAiUnavailable();
          return;
        }
        cacheResult(poster, result);
        if (result && (result.verdict === "explicit" || result.verdict === "suggestive")) {
          applyVerdict(video, result);
          stopVideo(video); // a known bad poster needs no frames
        }
      })
      .catch(() => noteFailure());
  }

  function startVideoSamples(video) {
    let samples = 0;
    const timer = setInterval(async () => {
      if (!settings.enabled || !settings.blockAdult || aiUnavailable) {
        clearInterval(timer);
        videoTimers.delete(video);
        return;
      }
      if (video.dataset.guardian) return;
      if (video.paused || video.readyState < 2) return;
      if (samples >= MAX_VIDEO_SAMPLES) {
        clearInterval(timer);
        return;
      }
      if (video.dataset.guardian) {
        clearInterval(timer);
        return;
      }
      samples += 1;
      const frame = captureFrame(video);
      if (!frame) return;
      let result = null;
      try {
        result = await chrome.runtime.sendMessage({ type: "classifyData", dataUrl: frame });
      } catch (err) {
        return;
      }
      if (result && result.verdict === "explicit") {
        applyVerdict(video, result);
        const url = video.currentSrc || video.src;
        if (url && !url.startsWith("blob:") && !url.startsWith("data:")) {
          chrome.runtime
            .sendMessage({ type: "rememberMedia", url, result })
            .catch(() => {});
        }
        clearInterval(timer);
      }
    }, VIDEO_SAMPLE_MS);
    videoTimers.set(video, timer);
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

    if (el.tagName === "VIDEO") {
      if (el.poster) scanPoster(el);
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
      ? chrome.runtime.sendMessage({ type: "classifyData", dataUrl: url })
      : sharedClassify(url);

    request
      .then((result) => {
        if (applyVerdict(el, result) === "retry") allowRetry(el);
      })
      .catch(() => {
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
      const known = cachedFor(url);
      if (known) {
        applyVerdict(el, known);
        continue;
      }
      sharedClassify(url)
        .then((result) => {
          if (applyVerdict(el, result) === "retry") allowRetry(el);
        })
        .catch(() => {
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
    if (settings.shorts) applyShorts();
    if (settings.blockAdult && !aiUnavailable) {
      document.querySelectorAll("img, video").forEach(scanMedia);
      if (onSocialSite()) scanBackgrounds();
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
    }, 400);
  }

  function clearAll() {
    document.querySelectorAll("[data-guardian]").forEach((el) => {
      el.classList.remove("guardian-explicit", "guardian-suggestive", "guardian-hide");
      el.removeAttribute("data-guardian");
    });
    if (chip) chip.classList.remove("guardian-chip-visible");
    lastUrl = new WeakMap();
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
        sweep();
        startSweepTimer();
      }
      const observer = new MutationObserver(scheduleSweep);
      observer.observe(document.documentElement, { childList: true, subtree: true });
      window.addEventListener("scroll", scheduleSweep, { passive: true });
    });
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local" || !changes.settings) return;
    const wasEnabled = settings.enabled;
    settings = { ...DEFAULTS, ...(changes.settings.newValue || {}) };
    if (!settings.enabled) {
      clearAll();
      stopSweepTimer();
    } else {
      if (!wasEnabled) {
        clearAll();
        startSweepTimer();
      }
      sweep();
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
