// Local model loading helper. Keeps model bytes in IndexedDB.
// No remote download, no upload, no telemetry.

const DB_NAME = "pornguard-local-models";
const STORE = "models";
const KEY = "notsosafety-nano";

export async function sha256Hex(bytes) {
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function openDb() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE)) db.createObjectStore(STORE);
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function storeModelBytes(bytes, sha256, metadata = {}) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, "readwrite");
    tx.objectStore(STORE).put({ bytes, sha256, storedAt: Date.now(), revision: metadata.revision || null, version: metadata.version || null, size: bytes.length }, KEY);
    tx.oncomplete = () => { db.close(); resolve(true); };
    tx.onerror = () => { db.close(); reject(tx.error); };
  });
}

export async function loadModelBytes() {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, "readonly");
    const req = tx.objectStore(STORE).get(KEY);
    req.onsuccess = () => { db.close(); resolve(req.result || null); };
    req.onerror = () => { db.close(); reject(req.error); };
  });
}

export async function verifyAndStore(file, expectedSha256) {
  if (!expectedSha256) throw new Error("expected-hash-required");
  const buf = await file.arrayBuffer();
  const bytes = new Uint8Array(buf);
  const actual = await sha256Hex(bytes);
  if (actual.toLowerCase() !== String(expectedSha256).toLowerCase()) {
    throw new Error("model-sha-mismatch");
  }
  await storeModelBytes(bytes, actual, { revision: "2b91a4a71e722fd2029d9a6d06f63022a8750fe5", version: "v0.10-preview" });
  return { sha256: actual, size: bytes.length, revision: "2b91a4a71e722fd2029d9a6d06f63022a8750fe5", version: "v0.10-preview" };
}

export async function clearModel() {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, "readwrite");
    tx.objectStore(STORE).delete(KEY);
    tx.oncomplete = () => { db.close(); resolve(true); };
    tx.onerror = () => { db.close(); reject(tx.error); };
  });
}