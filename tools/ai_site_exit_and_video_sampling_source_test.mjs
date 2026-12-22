import { readFileSync } from "node:fs";

const content = readFileSync(new URL("../extension/content.js", import.meta.url), "utf8");
const policy = readFileSync(new URL("../extension/site_exit_policy.js", import.meta.url), "utf8");
const background = readFileSync(new URL("../extension/background.js", import.meta.url), "utf8");
const blocked = readFileSync(new URL("../extension/blocked.js", import.meta.url), "utf8");

let passed = 0;
let failed = 0;
function check(name, condition) {
  if (condition) passed++;
  else {
    failed++;
    console.error("FAIL", name);
  }
}

check("video sample throttle is one second", /const VIDEO_SAMPLE_MS = 1000;/.test(content));
check("video uses requestVideoFrameCallback when available", /typeof video\.requestVideoFrameCallback === "function"/.test(content));
check("video fallback timer uses the same throttle", /setInterval\(\(\) => \{[\s\S]{0,300}VIDEO_SAMPLE_MS/.test(content));
check("video frame callback keeps a one-second fallback interval", /handle\.fallback = setInterval\(\(\) => \{/.test(content));
check("video stop clears the fallback interval", /clearInterval\(handle\.fallback\)/.test(content));
check("video sampling has an in-flight guard", /if \(inFlight\) return;/.test(content));
check("image discovery-to-result timing is recorded", /resultLatencyTotalMs/.test(content) && /recordImageResultLatency\(job\)/.test(content));
check("video capture-to-result timing is recorded", /frameLatencyTotalMs/.test(content) && /frameLatencyCount/.test(content));
check("image latency exposes median and p95", /resultLatencyMedianMs/.test(content) && /resultLatencyP95Ms/.test(content));
check("video latency exposes median and p95", /frameLatencyMedianMs/.test(content) && /frameLatencyP95Ms/.test(content));
check("bounded mutation observer records insertion times", /MAX_MUTATION_MEDIA_MARKS = 500/.test(content) && /markInsertedImages\(records\)/.test(content));
check("pause and resume state remains tracked", /wasPaused = true/.test(content) && /resumedAfterPause = true/.test(content));
check("video-frame callback is cancelled on stop", /cancelVideoFrameCallback\(handle\.id\)/.test(content));
check("AI site exit only requests actionable categories", /verdict === "explicit" \|\| verdict === "suggestive"/.test(content));
check("AI site exit is deduplicated in each content context", /if \(aiExitRequested\) return;/.test(content));
check("background rechecks site-exit preference", /shouldRequestSiteExit\(settings, category\)/.test(background));
check("background checks the top-level tab allowlist", /hostAllowed\(pageUrl\.hostname, settings\.allowList\)/.test(background));
check("background navigates only the originating tab", /chrome\.tabs\.update\(tabId, \{ url: blockedUrl \}\)/.test(background));
check("AI block page closes the tab rather than returning to the flagged site", /closeBlockedTab\(\)/.test(blocked) && /reason === "ai-explicit"/.test(blocked));

console.log(`passed=${passed} failed=${failed}`);
if (failed) process.exit(1);
