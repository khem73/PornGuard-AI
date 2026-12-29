import type { Preferences } from "@pornguard/protection-core";

export type LocalActivityEntry = { id: string; label: string; detail: string; at: string };
export type LocalWorkspace = {
  prefs: Preferences;
  hosts: string[];
  words: string[];
  entries: LocalActivityEntry[];
};

const DATABASE_NAME = "pornguard-web";
const DATABASE_VERSION = 1;
const STORE_NAME = "workspace";
const RECORD_ID = "current";
const LEGACY_KEY = "pornguard.web.v1";

function openDatabase(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === "undefined") {
      reject(new Error("IndexedDB is unavailable in this browser."));
      return;
    }
    const request = indexedDB.open(DATABASE_NAME, DATABASE_VERSION);
    request.onupgradeneeded = () => {
      const database = request.result;
      if (!database.objectStoreNames.contains(STORE_NAME)) {
        database.createObjectStore(STORE_NAME, { keyPath: "id" });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error ?? new Error("Could not open local storage."));
    request.onblocked = () => reject(new Error("Local storage upgrade is blocked by another tab."));
  });
}

function readRecord(database: IDBDatabase): Promise<LocalWorkspace | null> {
  return new Promise((resolve, reject) => {
    const transaction = database.transaction(STORE_NAME, "readonly");
    const request = transaction.objectStore(STORE_NAME).get(RECORD_ID);
    request.onsuccess = () => {
      const record = request.result as ({ id: string } & LocalWorkspace) | undefined;
      resolve(record ? { prefs: record.prefs, hosts: record.hosts, words: record.words, entries: record.entries } : null);
    };
    request.onerror = () => reject(request.error ?? new Error("Could not read local settings."));
  });
}

export async function saveLocalWorkspace(workspace: LocalWorkspace): Promise<void> {
  const database = await openDatabase();
  try {
    await new Promise<void>((resolve, reject) => {
      const transaction = database.transaction(STORE_NAME, "readwrite");
      transaction.objectStore(STORE_NAME).put({ id: RECORD_ID, ...workspace });
      transaction.oncomplete = () => resolve();
      transaction.onerror = () => reject(transaction.error ?? new Error("Could not save local settings."));
      transaction.onabort = () => reject(transaction.error ?? new Error("Local settings save was cancelled."));
    });
  } finally {
    database.close();
  }
}

export async function loadLocalWorkspace(): Promise<LocalWorkspace | null> {
  const database = await openDatabase();
  try {
    const saved = await readRecord(database);
    if (saved) return saved;

    // One-time migration from the first web-app slice. The legacy key is removed
    // only after the IndexedDB write has completed successfully.
    if (typeof localStorage !== "undefined") {
      const raw = localStorage.getItem(LEGACY_KEY);
      if (raw) {
        try {
          const legacy = JSON.parse(raw) as Partial<LocalWorkspace>;
          const migrated = {
            prefs: legacy.prefs as Preferences,
            hosts: Array.isArray(legacy.hosts) ? legacy.hosts.filter((value): value is string => typeof value === "string") : [],
            words: Array.isArray(legacy.words) ? legacy.words.filter((value): value is string => typeof value === "string") : [],
            entries: Array.isArray(legacy.entries) ? legacy.entries.filter((value): value is LocalActivityEntry => Boolean(value && typeof value.id === "string" && typeof value.at === "string")).slice(0, 30) : [],
          };
          if (migrated.prefs?.localOnly === true) {
            await new Promise<void>((resolve, reject) => {
              const transaction = database.transaction(STORE_NAME, "readwrite");
              transaction.objectStore(STORE_NAME).put({ id: RECORD_ID, ...migrated });
              transaction.oncomplete = () => resolve();
              transaction.onerror = () => reject(transaction.error ?? new Error("Could not migrate local settings."));
              transaction.onabort = () => reject(transaction.error ?? new Error("Local settings migration was cancelled."));
            });
            localStorage.removeItem(LEGACY_KEY);
            return migrated;
          }
        } catch {
          // Keep the legacy value untouched if parsing or migration fails.
        }
      }
    }
    return null;
  } finally {
    database.close();
  }
}

export async function clearLocalWorkspace(): Promise<void> {
  const database = await openDatabase();
  try {
    await new Promise<void>((resolve, reject) => {
      const transaction = database.transaction(STORE_NAME, "readwrite");
      transaction.objectStore(STORE_NAME).delete(RECORD_ID);
      transaction.oncomplete = () => resolve();
      transaction.onerror = () => reject(transaction.error ?? new Error("Could not clear local data."));
      transaction.onabort = () => reject(transaction.error ?? new Error("Clearing local data was cancelled."));
    });
    if (typeof localStorage !== "undefined") localStorage.removeItem(LEGACY_KEY);
  } finally {
    database.close();
  }
}
