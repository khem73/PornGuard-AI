// Guard the packaged-model settings UI against the old experimental upload flow.
// Run: bun tools/packaged_model_options_test.mjs

import { readFileSync } from "node:fs";

const html = readFileSync(new URL("../extension/options.html", import.meta.url), "utf8");
const js = readFileSync(new URL("../extension/options.js", import.meta.url), "utf8");

let pass = 0;
let fail = 0;
function check(name, ok, detail = "") {
  if (ok) {
    pass += 1;
    console.log(`PASS ${name}`);
  } else {
    fail += 1;
    console.log(`FAIL ${name}${detail ? ` :: ${detail}` : ""}`);
  }
}

check("settings section is named AI engine", /<h2 id="aiEngineHeading">AI engine<\/h2>/.test(html));
check("settings UI has an initialize action", /id="modelWarmBtn"/.test(html));
check("settings UI has a concise live status element", /id="modelStatus"/.test(html));
check("settings UI has a separate diagnostics area", /id="modelDiagnostics"/.test(html));
check("legacy model file picker is removed", !/modelFileInput/.test(html + js));
check("legacy verify-and-install button is removed", !/modelInstallBtn|Verify and install/.test(html + js));
check("legacy clear-installed-model button is removed", !/modelClearBtn|Clear installed model/.test(html + js));
check("misleading no-model-bundled copy is removed", !/No model is bundled|Model not installed\./.test(html + js));
check("settings reads the live engine status", /sendMessage\(\{ type: "engineStatus" \}\)/.test(js));
check("settings initializes the packaged engine on request", /sendMessage\(\{ type: "warmUp" \}\)/.test(js));
check("status displays pinned model identity and hash", /engine\.modelVersion/.test(js) && /engine\.modelSha256/.test(js));
check("status displays inference counters", /runtime\.inferenceCompleted/.test(js) && /runtime\.inferenceFailed/.test(js));
check("model-free build is described accurately", /AI model is not included in this build/.test(js));
check("automatic site-exit setting is visible", /id="fAiSiteExit"/.test(html));
check("automatic site-exit offers explicit-only mode", /value="explicit_only"/.test(html));
check("automatic site-exit offers explicit-and-suggestive mode", /value="explicit_and_suggestive"/.test(html));
check("advanced tools are collapsed under a details section", /<details class="advanced"/.test(html));
check("VPN filtering placeholder is removed", !/Browsing Filter by VPN/.test(html));
check("guest mode placeholder is removed", !/Block Guest Mode/.test(html));
check("phone emulator placeholder is removed", !/Block Phone Emulators/.test(html));
check("unsupported browser placeholder is removed", !/Block all Unsupported Browsers/.test(html));
check("new profile blocking placeholder is removed", !/Block Adding User Profiles/.test(html));
check("partner service cards are removed", !/Uninstall Notification|Email Partner Protection/.test(html));
check("advanced diagnostics remain available", /id="diagPreview"/.test(html) && /id="backupExport"/.test(html));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
