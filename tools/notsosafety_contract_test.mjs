import { readFileSync } from "node:fs";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const manifest = readFileSync("extension/notsosafety_manifest.js", "utf8");
const caps = readFileSync("extension/model_capabilities.js", "utf8");
const provider = readFileSync("extension/model_notsosafety.js", "utf8");
const provenance = JSON.parse(readFileSync("extension/model_provenance.json", "utf8"));

const EXPECTED_REVISION = "2b91a4a71e722fd2029d9a6d06f63022a8750fe5";
const EXPECTED_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675";
const EXPECTED_SIZE = 19870256;
const EXPECTED_LABELS = ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"];

check("manifest revision pinned", manifest.includes(`NOTSOSAFETY_REVISION = "${EXPECTED_REVISION}"`));
check("manifest sha pinned", manifest.includes(`NOTSOSAFETY_EXPECTED_SHA256 = "${EXPECTED_SHA}"`));
check("manifest size pinned", manifest.includes(`NOTSOSAFETY_EXPECTED_SIZE = ${EXPECTED_SIZE}`));
check("manifest labels pinned in order", EXPECTED_LABELS.every((l) => manifest.includes(`"${l}"`)));
check("provenance revision", provenance.revision === EXPECTED_REVISION);
check("provenance sha", provenance.model.sha256 === EXPECTED_SHA);
check("provenance size", provenance.model.size === EXPECTED_SIZE);

// capability declaration
check("capability artifact sha", caps.includes(`artifactSha256: "${EXPECTED_SHA}"`));
check("capability size", caps.includes("modelSizeBytes: 19870256"));
check("capability revision", caps.includes(`revision: "${EXPECTED_REVISION}"`));
check("capability image true", caps.includes("capabilities: { image: true, video: false"));
check("capability video false (not yet qualified)", caps.includes("video: false"));
check("capability sigmoid-multilabel", caps.includes('type: "sigmoid-multilabel"'));
check("capability output labels order", caps.includes('outputLabels: ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"]'));

// provider contract
check("provider input name pixels", provider.includes('inputName !== "pixels"'));
check("provider output name probs", provider.includes('outputName !== "probs"'));
check("provider input count check", provider.includes("created.inputNames.length !== 1"));
check("provider output count check", provider.includes("created.outputNames.length !== 1"));
check("provider input size 256", provider.includes("const INPUT_SIZE = 256"));
check("provider output dims check", provider.includes("result.dims[1] !== LABELS.length"));
check("provider scores length check", provider.includes("scores.length !== LABELS.length"));
check("provider finiteness/range check", provider.includes("invalid-model-output"));
check("provider failure never safe (invalid output throws)", provider.includes("throw new Error(\"invalid-model-output\")"));
check("provider preprocessing normalize", provider.includes("(r / 255 - 0.5) / 0.5"));
check("provider letterbox padding 128", provider.includes('ctx.fillStyle = "rgb(128,128,128)"'));

// provenance license notices
check("license sha match", provenance.notices.license.sha256 === "ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d");
check("notice sha match", provenance.notices.notice.sha256 === "16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307");
check("credits sha match", provenance.notices.credits.sha256 === "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec");

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);