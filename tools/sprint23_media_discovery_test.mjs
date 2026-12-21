// Sprint 23: dynamic media discovery tests (static).
// Run: "$FREEBUFF_BUN" tools/sprint23_media_discovery_test.mjs

import { readFileSync } from "node:fs";
let pass=0,fail=0;
function check(n,ok,e=""){ if(ok){pass++;console.log("  ok   "+n);}else{fail++;console.log("  FAIL "+n+(e?" -> "+e:""));} }

const src = readFileSync("extension/content.js","utf8");
check("handles img elements", src.includes('document.querySelectorAll("img, video")'));
check("uses currentSrc", src.includes("el.currentSrc || el.src"));
check("srcset/currentSrc via currentSrc", src.includes("mediaUrl(el)"));
check("background images supported", src.includes("scanBackgrounds"));
check("posters supported", src.includes("scanPoster"));
check("video frames supported", src.includes("captureFrame"));
check("mutation observer", src.includes("new MutationObserver"));
check("SPA navigation resweep", src.includes("popstate") && src.includes("hashchange"));
check("bfcache recovery", src.includes("pageshow"));
check("bounded queue", src.includes("MAX_IMAGE_IN_FLIGHT"));
check("dedup cache", src.includes("verdictCache"));
check("scan generation", src.includes("scanGeneration"));
check("broken image skip", src.includes("if (!url) return;"));
check("lazy viewport gating", src.includes("nearViewport"));
console.log(`\nSprint 23 media tests: ${pass} passed, ${fail} failed`);
process.exit(fail?1:0);
