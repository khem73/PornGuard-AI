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

  const MAX_SCANS = 800;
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

  // One <img> can show many pictures in a feed. The URL is the true key, so a
  // new picture in an old element gets a new scan.
  const lastUrl = new WeakMap();
  // A poster is a URL string, so this must be a Set. A WeakSet throws on a
  // string, and one throw stopped the whole sweep: no picture after the first
  // video was ever checked.
  const seenPosters = new Set();
  const MAX_POSTERS = 400;
  const videoTimers = new WeakMap();

  // ------------------------------------------------------------- settings

  async function loadSettings() {
    try {
      const { settings: saved } = await chrome.storage.local.get("settings");
      settings = { ...DEFAULTS, ...(saved || {}) };
    } catch (err) {
      settings = { ...DEFAULTS };
    }
    if (!settings.enabled) clearAll();
  }

  function bumpStats(flagged) {
    chrome.storage.local
      .get("stats")
      .then(({ stats }) => {
        const next = stats || { scanned: 0, blocked: 0 };
        next.scanned += 1;
        if (flagged) next.blocked += 1;
        return chrome.storage.local.set({ stats: next });
      })
      .catch(() => {});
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
    if (blocked > 0) showChip(`PornGuard AI blocked ${blocked} item${blocked === 1 ? "" : "s"}`);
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
    // No answer is not a safe answer. Count it, tell the user after three, and
    // let the caller ask again. The old code stopped at this line, so a failed
    // check looked like a clean picture.
    if (!result || result.error || !result.verdict) {
      noteFailure();
      return "retry";
    }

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
    }
    delete el.dataset.guardianRetry;
    return "done";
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
      if (!settings.enabled || video.dataset.guardian) return;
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

    const request = url.startsWith("data:")
      ? chrome.runtime.sendMessage({ type: "classifyData", dataUrl: url })
      : chrome.runtime.sendMessage({ type: "classify", url });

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
      chrome.runtime
        .sendMessage({ type: "classify", url })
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
    if (settings.blockAdult) {
      document.querySelectorAll("img, video").forEach(scanMedia);
      if (onSocialSite()) scanBackgrounds();
    }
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
  }

  // ----------------------------------------------------------------- init

  function start() {
    loadSettings().then(() => {
      sweep();
      const observer = new MutationObserver(scheduleSweep);
      observer.observe(document.documentElement, { childList: true, subtree: true });
      window.addEventListener("scroll", scheduleSweep, { passive: true });
      setInterval(sweep, 2500);
    });
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local" || !changes.settings) return;
    settings = { ...DEFAULTS, ...(changes.settings.newValue || {}) };
    if (!settings.enabled) {
      clearAll();
    } else {
      sweep();
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
