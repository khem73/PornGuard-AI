// Signed blocklist / rule-data update foundation.
//
// This is a DATA update mechanism only. It never downloads or executes remote
// JavaScript, executable code or model binaries. A trusted public key is the
// only thing that may live in the extension package; the private signing key
// is never shipped and is never stored in this repository.
//
// Status: foundation implemented and tested locally. Production activation is
// DISABLED until an approved endpoint and a real trusted public key are
// provisioned (see SIGNED_UPDATES_ENABLED in background.js).

// Limits keep a hostile or buggy update from exhausting memory or storage.
export const SIGNED_UPDATE_LIMITS = {
  maxManifestBytes: 256 * 1024,        // 256 KB total manifest
  maxDomains: 50000,
  maxDomainLength: 253,
  maxVersionSkewMs: 5 * 60 * 1000,     // issuedAt may be up to 5 min in the future
  minValidityMs: 60 * 1000,            // update must be valid for at least 1 minute
};

// Trusted public key (JWK). Empty until production provisioning supplies one.
// Tests inject their own key through verifySignedUpdate(manifest, { publicKeyJwk }).
export const TRUSTED_PUBLIC_KEY_JWK = null;

const ALGORITHM = { name: "ECDSA", namedCurve: "P-256" };
const SIGN_ALGORITHM = { name: "ECDSA", hash: "SHA-256" };

function b64ToBytes(b64) {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function bytesToB64(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin);
}

// Canonical bytes that get signed: a stable JSON serialization of the manifest
// without the signature field. Key order is fixed so both sides agree.
export function canonicalBytes(manifest) {
  const obj = {
    version: manifest.version,
    issuedAt: manifest.issuedAt,
    expiresAt: manifest.expiresAt,
    payload: manifest.payload,
  };
  // Also allow an optional nonce for replay protection beyond version/hash.
  if (manifest.nonce !== undefined) obj.nonce = manifest.nonce;
  return new TextEncoder().encode(JSON.stringify(obj));
}

function isSafeDomain(value) {
  if (typeof value !== "string") return false;
  if (value.length === 0 || value.length > SIGNED_UPDATE_LIMITS.maxDomainLength) return false;
  // Reject anything that looks like code, paths or URLs.
  if (/[\/\\<>\"'`\s]/.test(value)) return false;
  if (!/^[a-z0-9.-]+$/i.test(value)) return false;
  return true;
}

function validatePayload(payload) {
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) return "payload must be an object";
  if (!Array.isArray(payload.domains)) return "payload.domains must be an array";
  if (payload.domains.length > SIGNED_UPDATE_LIMITS.maxDomains) return "too many domains";
  for (const d of payload.domains) {
    if (!isSafeDomain(d)) return "invalid domain: " + String(d).slice(0, 40);
  }
  // Reject unexpected fields.
  const allowed = new Set(["domains"]);
  for (const k of Object.keys(payload)) {
    if (!allowed.has(k)) return "unexpected payload field: " + k;
  }
  return null;
}

function validateManifestShape(manifest) {
  if (!manifest || typeof manifest !== "object" || Array.isArray(manifest)) return "manifest must be an object";
  const allowed = new Set(["version", "issuedAt", "expiresAt", "payload", "signature", "nonce"]);
  for (const k of Object.keys(manifest)) {
    if (!allowed.has(k)) return "unexpected manifest field: " + k;
  }
  if (typeof manifest.version !== "number" || !Number.isInteger(manifest.version) || manifest.version < 0) return "bad version";
  if (typeof manifest.issuedAt !== "number" || !Number.isFinite(manifest.issuedAt)) return "bad issuedAt";
  if (typeof manifest.expiresAt !== "number" || !Number.isFinite(manifest.expiresAt)) return "bad expiresAt";
  if (typeof manifest.signature !== "string" || manifest.signature.length === 0) return "bad signature";
  if (manifest.nonce !== undefined && (typeof manifest.nonce !== "string" || manifest.nonce.length === 0 || manifest.nonce.length > 128)) return "bad nonce";
  const payloadErr = validatePayload(manifest.payload);
  if (payloadErr) return payloadErr;
  return null;
}

async function importPublicKey(jwk) {
  if (!jwk) return null;
  try {
    return await crypto.subtle.importKey("jwk", jwk, ALGORITHM, false, ["verify"]);
  } catch (err) {
    return null;
  }
}

// Verify a signed update manifest. Returns { ok, reason, payload }.
// Does NOT apply it. Rollback/replay checks require storage state passed in
// via `state` ({ lastVersion, lastHash }).
export async function verifySignedUpdate(manifest, options = {}) {
  const now = (options.now != null) ? options.now : Date.now();
  const publicKeyJwk = options.publicKeyJwk != null ? options.publicKeyJwk : TRUSTED_PUBLIC_KEY_JWK;
  const state = options.state || { lastVersion: -1, lastHash: null };

  const shapeErr = validateManifestShape(manifest);
  if (shapeErr) return { ok: false, reason: "shape: " + shapeErr, payload: null };

  // Size bound (approximate, via serialized length).
  let serialized;
  try { serialized = JSON.stringify(manifest); } catch (e) { return { ok: false, reason: "serialize-failed", payload: null }; }
  if (serialized.length > SIGNED_UPDATE_LIMITS.maxManifestBytes) return { ok: false, reason: "manifest too large", payload: null };

  // Time checks.
  if (manifest.expiresAt <= now) return { ok: false, reason: "expired", payload: null };
  if (manifest.expiresAt - manifest.issuedAt < SIGNED_UPDATE_LIMITS.minValidityMs) return { ok: false, reason: "validity too short", payload: null };
  if (manifest.issuedAt > now + SIGNED_UPDATE_LIMITS.maxVersionSkewMs) return { ok: false, reason: "issued in the future", payload: null };

  // Rollback protection.
  if (typeof state.lastVersion === "number" && manifest.version <= state.lastVersion) {
    return { ok: false, reason: "rollback: version not newer", payload: null };
  }

  // Replay protection: same manifest hash cannot be applied twice.
  const hash = await sha256Hex(serialized);
  if (state.lastHash && state.lastHash === hash) {
    return { ok: false, reason: "replay: duplicate manifest", payload: null };
  }

  // Cryptographic verification.
  const publicKey = await importPublicKey(publicKeyJwk);
  if (!publicKey) return { ok: false, reason: "no trusted public key", payload: null };

  let signatureBytes;
  try { signatureBytes = b64ToBytes(manifest.signature); } catch (e) { return { ok: false, reason: "bad signature encoding", payload: null }; }

  let okSig = false;
  try {
    okSig = await crypto.subtle.verify(SIGN_ALGORITHM, publicKey, signatureBytes, canonicalBytes(manifest));
  } catch (e) {
    okSig = false;
  }
  if (!okSig) return { ok: false, reason: "invalid signature", payload: null };

  return { ok: true, reason: "ok", payload: manifest.payload, hash };
}

async function sha256Hex(text) {
  const bytes = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  const arr = new Uint8Array(digest);
  let hex = "";
  for (let i = 0; i < arr.length; i++) hex += arr[i].toString(16).padStart(2, "0");
  return hex;
}

// Apply a verified update atomically: validate first, then swap. On any failure
// the previous valid rules are preserved.
export async function applySignedUpdate(manifest, options = {}) {
  const state = options.state || await loadState();
  const verification = await verifySignedUpdate(manifest, { ...options, state });
  if (!verification.ok) {
    return { applied: false, reason: verification.reason };
  }

  // Atomic apply: build new list first, then commit both state and domains in
  // one storage write. A failure in that write leaves the previous state and
  // list untouched.
  const domains = verification.payload.domains;
  try {
    const newState = {
      lastVersion: manifest.version,
      lastHash: verification.hash,
      lastAppliedAt: Date.now(),
    };
    await persistUpdate(newState, domains);
    return { applied: true, reason: "ok", count: domains.length, version: manifest.version };
  } catch (err) {
    // Preserve previous state on failure.
    return { applied: false, reason: "apply-failed: " + String(err && err.message ? err.message : err) };
  }
}

// Storage helpers. Indirected so tests can override.
export async function loadState() {
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
    const got = await chrome.storage.local.get({ signedUpdateState: null });
    return got.signedUpdateState || { lastVersion: -1, lastHash: null };
  }
  return { lastVersion: -1, lastHash: null };
}

export async function persistState(state) {
  // Backwards-compatible single-state write. New code uses persistUpdate.
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
    await chrome.storage.local.set({ signedUpdateState: state });
  }
}

export async function persistDomains(domains) {
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
    await chrome.storage.local.set({ remoteBlocklist: domains, remoteStatus: { ok: true, reason: "signed-update", at: Date.now(), kept: domains.length } });
  }
}

// Persist update state and the domain list in one storage operation. Chrome's
// storage.local.set is the atomic unit available to extensions; splitting it
// can advance the version without applying the new list.
export async function persistUpdate(state, domains) {
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
    await chrome.storage.local.set({
      signedUpdateState: state,
      remoteBlocklist: domains,
      remoteStatus: { ok: true, reason: "signed-update", at: Date.now(), kept: domains.length },
    });
  }
}

export { bytesToB64, b64ToBytes };
