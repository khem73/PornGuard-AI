// Signed update foundation tests.
// Run from guardian/: "$FREEBUFF_BUN" tools/signed_update_test.mjs

import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { pathToFileURL } from "node:url";

const BASE = join(dirname(fileURLToPath(import.meta.url)), "..");
const MOD = await import(pathToFileURL(join(BASE, "extension", "signed_update.js")).href);

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

// Generate an ECDSA P-256 keypair for test signing.
const keypair = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
const publicJwk = await crypto.subtle.exportKey("jwk", keypair.publicKey);
const privateKey = keypair.privateKey;

async function signManifest(manifest) {
  const bytes = MOD.canonicalBytes(manifest);
  const sig = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, privateKey, bytes);
  return { ...manifest, signature: btoa(String.fromCharCode(...new Uint8Array(sig))) };
}

function makeManifest(overrides = {}) {
  const now = Date.now();
  return {
    version: 1,
    issuedAt: now,
    expiresAt: now + 60 * 60 * 1000,
    payload: { domains: ["evil.example", "bad.test"] },
    ...overrides,
  };
}

// 1. Valid manifest verifies.
{
  const m = await signManifest(makeManifest());
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("valid manifest verifies", r.ok === true, r.reason);
  check("payload returned", Array.isArray(r.payload && r.payload.domains));
}

// 2. Tampered payload fails.
{
  const m = await signManifest(makeManifest());
  m.payload.domains.push("tampered.example");
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("tampered payload rejected", r.ok === false);
}

// 3. Bad signature fails.
{
  const m = await signManifest(makeManifest());
  m.signature = btoa("not-a-real-signature-padding-xxxxxxxxxxxxxxxx");
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("bad signature rejected", r.ok === false);
}

// 4. Unsigned (no signature) fails.
{
  const m = makeManifest();
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("unsigned rejected", r.ok === false);
}

// 5. Expired fails.
{
  const m = await signManifest(makeManifest({ expiresAt: Date.now() - 1000 }));
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("expired rejected", r.ok === false);
}

// 6. Rollback (older/equal version) fails.
{
  const m = await signManifest(makeManifest({ version: 1 }));
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 1, lastHash: null } });
  check("rollback version rejected", r.ok === false);
}

// 7. Replay (same hash) fails.
{
  const m = await signManifest(makeManifest({ version: 2 }));
  const r1 = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  const r2 = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 1, lastHash: r1.hash } });
  check("replay duplicate rejected", r2.ok === false);
}

// 8. Malformed manifest fails.
{
  const r = await MOD.verifySignedUpdate({ version: "x" }, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("malformed rejected", r.ok === false);
}

// 9. Unexpected fields fail.
{
  const m = await signManifest({ ...makeManifest(), evil: "x" });
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("unexpected field rejected", r.ok === false);
}

// 10. Payload unexpected field fails.
{
  const m = await signManifest(makeManifest({ payload: { domains: ["a.com"], extra: 1 } }));
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("unexpected payload field rejected", r.ok === false);
}

// 11. Bad domain (with slash) fails.
{
  const m = await signManifest(makeManifest({ payload: { domains: ["evil.com/path"] } }));
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("bad domain rejected", r.ok === false);
}

// 12. No trusted key fails.
{
  const m = await signManifest(makeManifest());
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: null, state: { lastVersion: 0, lastHash: null } });
  check("no trusted key rejected", r.ok === false);
}

// 13. Wrong key fails.
{
  const other = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
  const otherJwk = await crypto.subtle.exportKey("jwk", other.publicKey);
  const m = await signManifest(makeManifest());
  const r = await MOD.verifySignedUpdate(m, { publicKeyJwk: otherJwk, state: { lastVersion: 0, lastHash: null } });
  check("wrong key rejected", r.ok === false);
}

// 14. applySignedUpdate success + atomic (state persisted).
{
  const store = {};
  globalThis.chrome = { storage: { local: { async get(k){ return { ...k, ...store }; }, async set(v){ Object.assign(store, v); } } } };
  const m = await signManifest(makeManifest({ version: 5 }));
  const r = await MOD.applySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 0, lastHash: null } });
  check("apply succeeds", r.applied === true, r.reason);
  check("state persisted", store.signedUpdateState && store.signedUpdateState.lastVersion === 5);
  check("domains persisted", Array.isArray(store.remoteBlocklist) && store.remoteBlocklist.length === 2);
}

// 15. applySignedUpdate failure preserves previous (invalid sig).
{
  const store = { signedUpdateState: { lastVersion: 3, lastHash: "abc" }, remoteBlocklist: ["keep.com"] };
  globalThis.chrome = { storage: { local: { async get(k){ return { ...k, ...store }; }, async set(v){ Object.assign(store, v); } } } };
  const m = await signManifest(makeManifest({ version: 4 }));
  m.signature = btoa("bad");
  const r = await MOD.applySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 3, lastHash: "abc" } });
  check("invalid apply fails", r.applied === false);
  check("previous domains preserved", store.remoteBlocklist && store.remoteBlocklist[0] === "keep.com");
}

// 16. Storage failure keeps the previous state and list untouched.
{
  const store = { signedUpdateState: { lastVersion: 3, lastHash: "abc" }, remoteBlocklist: ["keep.com"] };
  globalThis.chrome = { storage: { local: { async get(k){ return { ...k, ...store }; }, async set(){ throw new Error("storage-write-failed"); } } } };
  const m = await signManifest(makeManifest({ version: 4 }));
  const r = await MOD.applySignedUpdate(m, { publicKeyJwk: publicJwk, state: { lastVersion: 3, lastHash: "abc" } });
  check("storage failure fails apply", r.applied === false);
  check("storage failure keeps previous version", store.signedUpdateState.lastVersion === 3);
  check("storage failure keeps previous list", store.remoteBlocklist[0] === "keep.com");
}

// 17. Retry after a failed apply can succeed with a fresh manifest.
{
  const store = { signedUpdateState: { lastVersion: 3, lastHash: "abc" }, remoteBlocklist: ["keep.com"] };
  globalThis.chrome = { storage: { local: { async get(k){ return { ...k, ...store }; }, async set(v){ Object.assign(store, v); } } } };
  const bad = await signManifest(makeManifest({ version: 4 }));
  bad.signature = btoa("bad");
  await MOD.applySignedUpdate(bad, { publicKeyJwk: publicJwk, state: { lastVersion: 3, lastHash: "abc" } });
  const good = await signManifest(makeManifest({ version: 4 }));
  const r = await MOD.applySignedUpdate(good, { publicKeyJwk: publicJwk, state: { lastVersion: 3, lastHash: "abc" } });
  check("retry after failure succeeds", r.applied === true, r.reason);
  check("retry persists new state", store.signedUpdateState.lastVersion === 4);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
