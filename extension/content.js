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
    "AI image detection is unavailable in this build. Site and keyword blocking still work; pictures and videos are not checked.";

  const MAX_SCANS = 800;
  const MAX_CACHE = 500;
  const MAX_RETRY = 2; // a failed check is tried again, but not forever
  const MIN_SIZE = 96;
  const MAX_BACKGROUNDS = 60;

  // Content scripts cannot import ES modules. This is the same curated
  // public-suffix list as extension/domains.js; keep the two lists in sync.
  const PUBLIC_SUFFIXES = new Set(
    `
    co.uk org.uk me.uk ltd.uk plc.uk net.uk ac.uk gov.uk mod.uk nhs.uk police.uk sch.uk
    com.au net.au org.au edu.au gov.au asn.au id.au
    co.jp ne.jp or.jp go.jp ac.jp ed.jp gr.jp lg.jp
    co.nz net.nz org.nz govt.nz ac.nz school.nz geek.nz gen.nz kiwi.nz maori.nz
    com.br net.br org.br gov.br edu.br mil.br art.br blog.br
    co.in net.in org.in gov.in ac.in edu.in res.in
    com.cn net.cn org.cn gov.cn edu.cn ac.cn
    com.mx org.mx gob.mx edu.mx net.mx
    co.za org.za gov.za ac.za net.za
    com.sg edu.sg gov.sg org.sg net.sg
    com.hk edu.hk gov.hk org.hk net.hk idv.hk
    com.tw edu.tw gov.tw org.tw net.tw
    com.tr gov.tr edu.tr org.tr net.tr
    com.ar gob.ar org.ar net.ar
    com.co gov.co edu.co org.co net.co
    com.pe gob.pe org.pe edu.pe net.pe
    com.my gov.my edu.my org.my net.my
    com.ph gov.ph edu.ph org.ph net.ph
    com.vn gov.vn edu.vn org.vn net.vn
    co.id go.id ac.id or.id web.id
    com.pk gov.pk edu.pk org.pk net.pk
    com.eg gov.eg edu.eg org.eg net.eg
    co.ke go.ke ac.ke or.ke
    com.ng gov.ng edu.ng org.ng
    co.il gov.il ac.il org.il
    com.ua gov.ua edu.ua org.ua net.ua
    co.kr or.kr go.kr ac.kr ne.kr
    com.ru org.ru net.ru
    com.pl net.pl org.pl info.pl
    co.th or.th ac.th go.th in.th
    com.sa gov.sa edu.sa org.sa net.sa
    com.qa gov.qa edu.qa org.qa net.qa
    com.kw gov.kw edu.kw org.kw net.kw
    com.ec gov.ec edu.ec org.ec net.ec
    com.uy gub.uy org.uy net.uy
    com.py gov.py org.py net.py
    com.bo gob.bo org.bo net.bo
    com.do gob.do org.do net.do
    com.gt gob.gt org.gt net.gt
    com.sv gob.sv org.sv net.sv
    com.hn gob.hn org.hn net.hn
    com.ni gob.ni org.ni net.ni
    com.pa gob.pa org.pa net.pa
    com.ve gob.ve org.ve net.ve
    co.zw gov.zw ac.zw org.zw
    com.gh gov.gh edu.gh org.gh
    com.et gov.et edu.et org.et
    com.tz go.tz ac.tz or.tz
    com.ug go.ug ac.ug or.ug
    com.bd gov.bd edu.bd org.bd net.bd
    com.np gov.np edu.np org.np net.np
    com.lk gov.lk edu.lk org.lk net.lk
    com.mm gov.mm edu.mm org.mm net.mm
    com.kh gov.kh edu.kh org.kh net.kh
    com.la gov.la edu.la org.la net.la
    com.mo gov.mo edu.mo org.mo net.mo
    blogspot.com github.io pages.dev netlify.app vercel.app herokuapp.com appspot.com
    `.trim().split(/\s+/)
  );

  function baseHostDomain(text) {
    const labels = text.split(".");
    for (let i = 0; i < labels.length; i += 1) {
      const candidate = labels.slice(i).join(".");
      if (PUBLIC_SUFFIXES.has(candidate)) return candidate;
    }
    return labels[labels.length - 1];
  }

  function validHostText(text) {
    if (!text || text.length > 253) return "";
    const labels = text.split(".");
    if (labels.length < 2) return "";
    for (const label of labels) {
      if (!label || label.length > 63) return "";
      if (!/^[a-z0-9-]+$/.test(label)) return "";
      if (label.startsWith("-") || label.endsWith("-")) return "";
    }
    const suffix = baseHostDomain(text);
    if (!suffix || suffix === text) return "";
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
      const withoutWww = validHostText(text.slice(4));
      if (withoutWww) text = withoutWww;
    }
    return validHostText(text);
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

  // ------------------------------------------------------------- settings

  async function loadSettings() {
    try {
      const stored = await chrome.storage.local.get(["settings", "aiMode"]);
      settings = { ...DEFAULTS, ...(stored.settings || {}) };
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
      .sendMessage({ type: "classify", url })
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
    const host = normalizeHostText(location.hostname);
    if (!host) return false;
    return (settings.allowList || []).some((d) => {
      const allowed = normalizeHostText(d);
      if (!allowed) return false;
      return host === allowed || host.endsWith("." + allowed);
    });
  }

  function onSocialSite() {
    const host = normalizeHostText(location.hostname);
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
      if (!known) startVideoSamples(video, generation);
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
    const timer = setInterval(async () => {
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
      if (video.dataset.guardian || video.ended) {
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
      if (!frame) return;
      if (samples >= MAX_VIDEO_SAMPLES) stopVideo(video);
      let result = null;
      try {
        result = await chrome.runtime.sendMessage({ type: "classifyData", dataUrl: frame });
      } catch (err) {
        if (generation === scanGeneration && settings.enabled) noteFailure();
        return;
      }
      if (generation !== scanGeneration || !settings.enabled || siteAllowed()) return;
      if (isUnavailableResult(result)) {
        markAiUnavailable();
        return;
      }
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
      ? chrome.runtime.sendMessage({ type: "classifyData", dataUrl: url })
      : sharedClassify(url);

    request
      .then((result) => {
        if (generation !== scanGeneration || !settings.enabled) return;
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
    if (settings.shorts) applyShorts();
    if (aiUnavailable) updateChip();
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
    scanGeneration += 1;
    stopAllVideos();
    document.querySelectorAll("[data-guardian]").forEach((el) => {
      el.classList.remove("guardian-explicit", "guardian-suggestive", "guardian-hide");
      el.removeAttribute("data-guardian");
    });
    hideChip();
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
    if (area !== "local") return;
    const hasSettings = Boolean(changes.settings);
    const hasAiMode = Boolean(changes.aiMode);
    if (!hasSettings && !hasAiMode) return;
    const wasEnabled = settings.enabled;
    if (hasSettings) settings = { ...DEFAULTS, ...(changes.settings.newValue || {}) };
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
    } else {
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
