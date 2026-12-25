import fs from "node:fs";
import assert from "node:assert/strict";

const read = (path) => fs.readFileSync(new URL(path, import.meta.url), "utf8");
const onboardingJs = read("../extension/onboarding.js");
const contentJs = read("../extension/content.js");
const onboardingHtml = read("../extension/onboarding.html");
const manifest = JSON.parse(read("../extension/manifest.json"));
const chromeDisclosure = read("../legal-review/CHROME_WEB_STORE_PRIVACY_DECLARATIONS.md");
const edgeDisclosure = read("../legal-review/EDGE_ADDONS_PRIVACY_DECLARATIONS.md");
const hostedPolicy = read("../store/privacy.html");

const version = (source) => {
  const match = source.match(/PRIVACY_DISCLOSURE_VERSION\s*=\s*(\d+)/);
  return match ? Number(match[1]) : null;
};

assert.equal(version(onboardingJs), 2, "onboarding disclosure version must be 2");
assert.equal(version(contentJs), 2, "content-script consent gate must match version 2");

for (const [label, source] of [
  ["in-app disclosure", onboardingHtml],
  ["Chrome store disclosure", chromeDisclosure],
  ["Edge store disclosure", edgeDisclosure],
  ["hosted privacy policy", hostedPolicy],
]) {
  const normalized = source.replace(/\s+/g, " ");
  assert.match(normalized, /page (?:address|URL)/i, label + ": disclose page URL processing");
  assert.match(normalized, /visible non-editable text/i, label + ": disclose visible-text keyword processing");
  assert.match(normalized, /(sampled video|video is sampled)/i, label + ": disclose sampled video processing");
  assert.match(normalized, /IP address/i, label + ": disclose original-host request metadata");
  assert.match(normalized, /local/i, label + ": describe local processing");
  assert.match(normalized, /original media host/i, label + ": disclose metadata visible to the original media host");
  assert.doesNotMatch(normalized, /does not collect or transmit personal data to a remote server/i,
    label + ": avoid an overbroad no-transmission claim when original-host requests occur");
}

assert.match(onboardingHtml, /form fields, passwords, or private messages/i);
assert.match(onboardingHtml, /not uploaded to a PornGuard-operated server/i);
assert.match(onboardingHtml, /credentials and referrer/i);
assert.match(onboardingHtml, /30 days/i);
assert.match(onboardingHtml, /revoke/i);
assert.match(hostedPolicy.replace(/\s+/g, " "), /Form controls and editable content are excluded/i);

// Keep the privacy disclosures aligned with the actual broad page-access scope.
const contentScript = manifest.content_scripts?.find((entry) => entry.js?.includes("content.js"));
assert.deepEqual(manifest.host_permissions, ["<all_urls>"],
  "candidate host access scope changed; update the privacy and store disclosures with any permission change");
assert.ok(contentScript, "manifest content script must be present");
assert.deepEqual(contentScript.matches, ["<all_urls>"],
  "content-script page matching changed; update the privacy and store disclosures");
assert.equal(contentScript.all_frames, true,
  "all-frame processing scope changed; update the privacy and store disclosures");
const blockedResource = manifest.web_accessible_resources?.find((entry) => entry.resources?.includes("blocked.html"));
assert.ok(blockedResource, "blocked page resource declaration must be present");
assert.deepEqual(blockedResource.matches, ["<all_urls>"],
  "blocked-page resource matching changed; update the privacy and store disclosures");

assert.ok(manifest.description.length <= 132, "manifest description must fit the store limit");
assert.match(manifest.description, /Detection can miss content/i, "manifest must avoid guaranteed-detection claims");

console.log("PASS: disclosure version, consent gate, in-app copy, store drafts and manifest claims are aligned.");
