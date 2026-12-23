import { createEnv, loadContentScript, flush } from "./fake_dom.mjs";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const code = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "..", "extension", "content.js"), "utf8");

let pass=0, fail=0;
function check(name, ok, extra=""){ if(ok){pass++;console.log("  ok   "+name);} else {fail++;console.log("  FAIL "+name+(extra?" -> "+extra:"")); } }

async function run(storage={}, handler){ const env=createEnv({ storage, media:[{tag:"IMG", url:"https://example.com/a.jpg", width:400,height:400}] }); if(handler) env.setMessageHandler(handler); loadContentScript(code, env); await flush(80); return env; }

// 1 fresh install no consent
{
  const env = await run({ settings: { enabled: true, blockAdult: true } });
  check("fresh: no interval", env.intervalCount() === 0, env.intervalCount());
  check("fresh: no workload write", !("pageWorkload" in env.storage));
  check("fresh: no observer observe", env.instrumentation.mutationObserve.length === 0, env.instrumentation.mutationObserve.length);
  check("fresh: no storage writes", env.instrumentation.storageSetKeys.length === 0, env.instrumentation.storageSetKeys.join(","));
  check("fresh: no messages", env.messages.length === 0, env.messages.length);
}

// 5 accept via storage change
{
  const env = await run({ settings: { enabled: true, blockAdult: true } });
  env.changeStorage({ onboarding: { privacyDisclosure: { version: 1, accepted: true, acceptedAt: 1, reviewedAt: 1 } } });
  await flush(80);
  check("accept: interval starts", env.intervalCount() === 1, env.intervalCount());
}

// decline keeps no interval
{
  const env = await run({ settings: { enabled: true, blockAdult: true } });
  env.changeStorage({ onboarding: { privacyDisclosure: { version: 1, accepted: false, acceptedAt: null, reviewedAt: 1 } } });
  await flush(80);
  check("decline: no interval", env.intervalCount() === 0, env.intervalCount());
}

// revoke stops interval
{
  const env = await run({ settings: { enabled: true, blockAdult: true }, onboarding: { privacyDisclosure: { version: 1, accepted: true, acceptedAt: 1, reviewedAt: 1 } } });
  check("pre: interval", env.intervalCount() === 1, env.intervalCount());
  env.changeStorage({ onboarding: { privacyDisclosure: { version: 1, accepted: false, acceptedAt: null, reviewedAt: 2 } } });
  await flush(80);
  check("revoke: interval stopped", env.intervalCount() === 0, env.intervalCount());
}

// re-accept no duplicate
{
  const env = await run({ settings: { enabled: true, blockAdult: true }, onboarding: { privacyDisclosure: { version: 1, accepted: true, acceptedAt: 1, reviewedAt: 1 } } });
  env.changeStorage({ onboarding: { privacyDisclosure: { version: 1, accepted: false, acceptedAt: null, reviewedAt: 2 } } });
  await flush(40);
  env.changeStorage({ onboarding: { privacyDisclosure: { version: 1, accepted: true, acceptedAt: 3, reviewedAt: 3 } } });
  await flush(80);
  check("re-accept: single interval", env.intervalCount() === 1, env.intervalCount());
}

console.log(`passed=${pass} failed=${fail}`);
if (fail) process.exit(1);