// Test the protection status helper without a browser.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/status_test.mjs

import { protectionState } from "../extension/settings.js";

let pass = 0;
let fail = 0;

function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

const READY = { ready: true, loading: false, unavailable: null, queue: 0, remembered: 2 };
const STARTING = { ready: false, loading: true, unavailable: null, queue: 0, remembered: 0 };
const UNAVAILABLE = { ready: false, loading: false, unavailable: "model missing", queue: 0, remembered: 0 };

function state(input) {
  return protectionState(input);
}

console.log("status: disabled");
{
  const result = state({ enabled: false, engine: READY, ruleMode: "redirect" });
  check("disabled is its own state", result.state === "disabled", JSON.stringify(result));
  check("disabled is not green", result.tone === "", result.tone);
  check("disabled stops warm-up polling", result.done === true);
  check("disabled does not say AI ready", !/ready|active/i.test(result.text), result.text);
  check("disabled says protection is off", /off/i.test(result.text), result.text);

  const noEngine = state({ enabled: false, engine: null, ruleMode: "failed" });
  check("disabled wins when the worker does not answer", noEngine.state === "disabled", JSON.stringify(noEngine));

  const failedRules = state({ enabled: false, engine: READY, ruleMode: "failed" });
  check("disabled wins over failed rules", failedRules.state === "disabled", JSON.stringify(failedRules));
}

console.log("status: privacy disclosure required");
{
  const result = state({
    enabled: true,
    engine: { ...STARTING, privacyConsent: false },
    ruleMode: "off",
  });
  check("missing privacy consent has a distinct state", result.state === "consent_required", JSON.stringify(result));
  check("missing privacy consent is a warning and stops startup polling", result.tone === "warn" && result.done === true);
  check("missing privacy consent asks for the disclosure", /privacy disclosure/i.test(result.text), result.text);
  check("missing privacy consent does not say AI is starting", !/AI is starting/i.test(result.text), result.text);
}

console.log("status: worker and operational");
{
  const noAnswer = state({ enabled: true, engine: null, ruleMode: "redirect" });
  check("no engine answer is an error", noAnswer.state === "error", JSON.stringify(noAnswer));
  check("no engine answer is red and done", noAnswer.tone === "bad" && noAnswer.done === true);

  const ok = state({ enabled: true, engine: READY, ruleMode: "redirect" });
  check("ready AI and redirect rules are operational", ok.state === "operational", JSON.stringify(ok));
  check("operational is green and done", ok.tone === "ok" && ok.done === true);
  check("operational says protection is active", /active/i.test(ok.text), ok.text);
}

console.log("status: rules unavailable");
{
  for (const mode of ["failed", "off", "unknown"]) {
    const result = state({ enabled: true, engine: READY, ruleMode: mode });
    check(`rules ${mode} with ready AI are rules_unavailable`, result.state === "rules_unavailable", JSON.stringify(result));
    check(`rules ${mode} with ready AI are red`, result.tone === "bad", result.tone);
    check(`rules ${mode} with ready AI are not full protection`, !/active/i.test(result.text), result.text);
    check(`rules ${mode} with ready AI keep AI work`, /AI still checks/i.test(result.text), result.text);
  }

  const noEngine = state({ enabled: true, engine: UNAVAILABLE, ruleMode: "failed" });
  check(
    "failed rules and unavailable AI are rules_unavailable",
    noEngine.state === "rules_unavailable",
    JSON.stringify(noEngine)
  );
  check("failed rules and unavailable AI are red", noEngine.tone === "bad");
  check(
    "failed rules and unavailable AI do not claim site blocking works",
    !/site blocking still works/i.test(noEngine.text) && /not working/i.test(noEngine.text),
    noEngine.text
  );

  const starting = state({ enabled: true, engine: STARTING, ruleMode: "off" });
  check("failed rules while AI starts stay rules_unavailable", starting.state === "rules_unavailable", JSON.stringify(starting));
  check("failed rules while AI starts keep polling", starting.done === false);
  check("failed rules while AI starts say AI is starting", /AI is starting/i.test(starting.text), starting.text);
}

console.log("status: AI unavailable");
{
  const result = state({ enabled: true, engine: UNAVAILABLE, ruleMode: "redirect" });
  check("unavailable AI with working rules is ai_unavailable", result.state === "ai_unavailable", JSON.stringify(result));
  check("unavailable AI is red and done", result.tone === "bad" && result.done === true);
  check("unavailable AI says site blocking still works", /site blocking still works/i.test(result.text), result.text);
  check("unavailable AI does not say AI ready", !/AI ready/i.test(result.text), result.text);

  const limited = state({
    enabled: true,
    engine: UNAVAILABLE,
    ruleMode: "redirect",
    ruleError: "1 rule refused",
  });
  check("unavailable AI with limited rules is partial", limited.state === "partial", JSON.stringify(limited));
  check("unavailable AI with limited rules is amber", limited.tone === "warn", limited.tone);

  const plain = state({ enabled: true, engine: UNAVAILABLE, ruleMode: "block" });
  check("unavailable AI with plain block is partial", plain.state === "partial", JSON.stringify(plain));
  check("unavailable AI with plain block is amber", plain.tone === "warn");
  check("unavailable AI with plain block names both limits", /AI cannot run/i.test(plain.text) && /block page/i.test(plain.text), plain.text);
}

console.log("status: partial protection");
{
  const block = state({ enabled: true, engine: READY, ruleMode: "block", ruleError: "redirect refused" });
  check("plain block mode with ready AI is partial", block.state === "partial", JSON.stringify(block));
  check("plain block mode is amber and done", block.tone === "warn" && block.done === true);
  check("plain block mode says block page cannot show", /block page cannot show/i.test(block.text), block.text);

  const limited = state({ enabled: true, engine: READY, ruleMode: "redirect", ruleError: "1 rule refused" });
  check("redirect with a rule error is partial", limited.state === "partial", JSON.stringify(limited));
  check("redirect with a rule error is amber", limited.tone === "warn");
  check("redirect with a rule error names limited rules", /some site rules/i.test(limited.text), limited.text);

  const startingBlock = state({ enabled: true, engine: STARTING, ruleMode: "block" });
  check("plain block while AI starts is partial", startingBlock.state === "partial", JSON.stringify(startingBlock));
  check("plain block while AI starts keeps polling", startingBlock.done === false);

  const startingLimited = state({
    enabled: true,
    engine: STARTING,
    ruleMode: "redirect",
    ruleError: "1 rule refused",
  });
  check("limited rules while AI starts is partial", startingLimited.state === "partial", JSON.stringify(startingLimited));
  check("limited rules while AI starts keeps polling", startingLimited.done === false);
}

console.log("status: starting and defaults");
{
  const starting = state({ enabled: true, engine: STARTING, ruleMode: "redirect" });
  check("starting AI with working rules is starting", starting.state === "starting", JSON.stringify(starting));
  check("starting AI is neutral and keeps polling", starting.tone === "" && starting.done === false);
  check("starting AI says AI starting", /AI starting/i.test(starting.text), starting.text);

  const empty = protectionState();
  check("an empty input is disabled, not ready", empty.state === "disabled", JSON.stringify(empty));
  check("an empty input says off", /off/i.test(empty.text), empty.text);
}

console.log("status: model-free development build");
{
  const MODEL_FREE = {
    ready: false,
    loading: false,
    unavailable: "model-not-bundled",
    modelFree: true,
    provider: "none",
    queue: 0,
    remembered: 0,
  };
  const result = state({ enabled: true, engine: MODEL_FREE, ruleMode: "redirect" });
  check("model-free with working rules is model_free", result.state === "model_free", JSON.stringify(result));
  check("model-free is red and done", result.tone === "bad" && result.done === true, JSON.stringify(result));
  check("model-free says AI image detection is unavailable", /AI image detection is unavailable/i.test(result.text), result.text);
  check("model-free says site and keyword filtering still work", /site and keyword filtering still work/i.test(result.text), result.text);
  check("model-free says pictures and videos are not checked", /not checked/i.test(result.text), result.text);
  check("model-free never says AI ready", !/AI ready/i.test(result.text), result.text);
  check("model-free reports aiAvailable false", result.aiAvailable === false);

  const block = state({ enabled: true, engine: MODEL_FREE, ruleMode: "block" });
  check("model-free with plain block is partial", block.state === "partial" && block.tone === "warn", JSON.stringify(block));
  check("model-free plain block names the missing block page", /block page/i.test(block.text) && /AI image detection is unavailable/i.test(block.text), block.text);
  check("model-free partial says filtering still works", /Site and keyword filtering still work/i.test(block.text), block.text);

  const limited = state({ enabled: true, engine: MODEL_FREE, ruleMode: "redirect", ruleError: "1 rule refused" });
  check("model-free with limited rules is partial", limited.state === "partial" && limited.tone === "warn", JSON.stringify(limited));
  check("model-free limited rules names the limit", /some site rules are limited/i.test(limited.text), limited.text);

  const noRules = state({ enabled: true, engine: MODEL_FREE, ruleMode: "failed" });
  check("model-free with failed rules is rules_unavailable", noRules.state === "rules_unavailable", JSON.stringify(noRules));
  check("model-free failed rules says protection is not working", /not working/i.test(noRules.text), noRules.text);
  check("model-free failed rules does not claim AI checks pictures", !/AI still checks/i.test(noRules.text), noRules.text);

  const off = state({ enabled: false, engine: MODEL_FREE, ruleMode: "redirect" });
  check("model-free disabled still says off", off.state === "disabled" && /off/i.test(off.text), JSON.stringify(off));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
