import type { InstalledFontEntry, LicensePayload } from "./fontTypes";

const DB_NAME = "creator-engine-offline-fonts-v1";
const DB_VERSION = 1;
const STORE_FILES = "fontFiles";
const STORE_LICENSES = "licenses";
const STORE_REGISTRY = "registry";

let dbPromise: Promise<IDBDatabase | null> | null = null;

function openDb(): Promise<IDBDatabase | null> {
  if (typeof indexedDB === "undefined") return Promise.resolve(null);
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve) => {
    try {
      const req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains(STORE_FILES)) {
          db.createObjectStore(STORE_FILES, { keyPath: "key" });
        }
        if (!db.objectStoreNames.contains(STORE_LICENSES)) {
          db.createObjectStore(STORE_LICENSES, { keyPath: "slug" });
        }
        if (!db.objectStoreNames.contains(STORE_REGISTRY)) {
          db.createObjectStore(STORE_REGISTRY, { keyPath: "slug" });
        }
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => resolve(null);
    } catch {
      resolve(null);
    }
  });
  return dbPromise;
}

function fileKey(slug: string, filename: string): string {
  return `${slug}::${filename}`;
}

export async function cacheFontBinary(
  slug: string,
  filename: string,
  buffer: ArrayBuffer,
  meta: Record<string, unknown> = {}
): Promise<void> {
  const db = await openDb();
  if (!db) return;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_FILES, "readwrite");
    tx.objectStore(STORE_FILES).put({
      key: fileKey(slug, filename),
      slug,
      filename,
      buffer,
      meta,
      cachedAt: Date.now(),
    });
    tx.oncomplete = () => resolve();
    tx.onerror = () => resolve();
  });
}

export async function getCachedFontBinary(slug: string, filename: string): Promise<ArrayBuffer | null> {
  const db = await openDb();
  if (!db) return null;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_FILES, "readonly");
    const req = tx.objectStore(STORE_FILES).get(fileKey(slug, filename));
    req.onsuccess = () => resolve((req.result?.buffer as ArrayBuffer) || null);
    req.onerror = () => resolve(null);
  });
}

export async function cacheRegistryEntry(entry: InstalledFontEntry): Promise<void> {
  const db = await openDb();
  if (!db) return;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_REGISTRY, "readwrite");
    tx.objectStore(STORE_REGISTRY).put({ ...entry, cachedAt: Date.now() });
    tx.oncomplete = () => resolve();
    tx.onerror = () => resolve();
  });
}

export async function getAllCachedRegistryEntries(): Promise<InstalledFontEntry[]> {
  const db = await openDb();
  if (!db) return [];
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_REGISTRY, "readonly");
    const req = tx.objectStore(STORE_REGISTRY).getAll();
    req.onsuccess = () => resolve((req.result as InstalledFontEntry[]) || []);
    req.onerror = () => resolve([]);
  });
}

export async function removeCachedFamily(slug: string): Promise<void> {
  const db = await openDb();
  if (!db) return;
  return new Promise((resolve) => {
    const tx = db.transaction([STORE_FILES, STORE_LICENSES, STORE_REGISTRY], "readwrite");
    const fileStore = tx.objectStore(STORE_FILES);
    const cursorReq = fileStore.openCursor();
    cursorReq.onsuccess = (e) => {
      const cursor = (e.target as IDBRequest<IDBCursorWithValue | null>).result;
      if (cursor) {
        if (cursor.value?.slug === slug) cursor.delete();
        cursor.continue();
      }
    };
    tx.objectStore(STORE_LICENSES).delete(slug);
    tx.objectStore(STORE_REGISTRY).delete(slug);
    tx.oncomplete = () => resolve();
    tx.onerror = () => resolve();
  });
}

export async function removeCachedFile(slug: string, filename: string): Promise<void> {
  const db = await openDb();
  if (!db) return;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_FILES, "readwrite");
    tx.objectStore(STORE_FILES).delete(fileKey(slug, filename));
    tx.oncomplete = () => resolve();
    tx.onerror = () => resolve();
  });
}

export async function cacheLicenseText(slug: string, payload: LicensePayload): Promise<void> {
  const db = await openDb();
  if (!db) return;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_LICENSES, "readwrite");
    tx.objectStore(STORE_LICENSES).put({ ...payload, slug, cachedAt: Date.now() });
    tx.oncomplete = () => resolve();
    tx.onerror = () => resolve();
  });
}

export async function getCachedLicenseText(slug: string): Promise<LicensePayload | null> {
  const db = await openDb();
  if (!db) return null;
  return new Promise((resolve) => {
    const tx = db.transaction(STORE_LICENSES, "readonly");
    const req = tx.objectStore(STORE_LICENSES).get(slug);
    req.onsuccess = () => resolve((req.result as LicensePayload) || null);
    req.onerror = () => resolve(null);
  });
}
