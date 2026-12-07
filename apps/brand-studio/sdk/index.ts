import { DatabaseSync, type SQLInputValue } from "node:sqlite";
import { drizzle, type SqliteRemoteDatabase } from "drizzle-orm/sqlite-proxy";
import fs from "node:fs";
import path from "node:path";
import { z } from "zod";

export { z };

export interface BlobStore {
  put(key: string, data: Uint8Array, opts?: { contentType?: string }): Promise<void>;
  getUrl(key: string): Promise<string>;
  delete(key: string): Promise<void>;
}

export interface Ctx {
  db<TSchema extends Record<string, unknown> = Record<string, never>>(): SqliteRemoteDatabase<TSchema>;
  invalidateQueries(keys?: unknown[]): void;
  blobs: BlobStore;
}

export interface ActionDefinition<
  TReq extends z.ZodTypeAny = z.ZodTypeAny,
  TRes extends z.ZodTypeAny = z.ZodTypeAny,
> {
  __brand: "@hatch/space-sdk/action/v1";
  description?: string;
  privileged?: boolean;
  request: TReq;
  response: TRes;
  handler: (ctx: Ctx, args: z.infer<TReq>) => Promise<z.infer<TRes>> | z.infer<TRes>;
}

export type ActionsModule = Record<string, ActionDefinition<any, any>>;

export function defineAction<
  TReq extends z.ZodTypeAny,
  TRes extends z.ZodTypeAny,
>(spec: {
  description?: string;
  privileged?: boolean;
  request: TReq;
  response: TRes;
  handler: (ctx: Ctx, args: z.infer<TReq>) => Promise<z.infer<TRes>> | z.infer<TRes>;
}): ActionDefinition<TReq, TRes> {
  return {
    __brand: "@hatch/space-sdk/action/v1",
    ...spec,
  };
}

function toSqlParams(params: unknown[]): SQLInputValue[] {
  return params.map((p) => {
    if (p === undefined || p === null) return null;
    if (typeof p === "boolean") return p ? 1 : 0;
    if (p instanceof Date) return p.getTime();
    return p as SQLInputValue;
  });
}

export function createSqliteDrizzle(dbPath: string) {
  fs.mkdirSync(path.dirname(dbPath), { recursive: true });
  const sqlite = new DatabaseSync(dbPath);
  sqlite.exec("PRAGMA journal_mode = WAL; PRAGMA foreign_keys = OFF;");

  const db = drizzle(async (sql, params, method) => {
    const stmt = sqlite.prepare(sql);
    const bound = toSqlParams(params);
    if (method === "run") {
      stmt.run(...bound);
      return { rows: [] };
    }
    stmt.setReturnArrays(true);
    if (method === "get") {
      const row = stmt.get(...bound) as unknown as any[] | undefined;
      return { rows: row as unknown as any[] };
    }
    const rows = stmt.all(...bound) as unknown as any[][];
    return { rows };
  });

  return { sqlite, db };
}

export function createLocalBlobStore(blobsDir: string): BlobStore {
  fs.mkdirSync(blobsDir, { recursive: true });
  return {
    async put(key: string, data: Uint8Array, opts?: { contentType?: string }) {
      const safeKey = key.replace(/[^a-zA-Z0-9._/-]/g, "_");
      const fullPath = path.resolve(blobsDir, safeKey);
      if (!fullPath.startsWith(path.resolve(blobsDir))) {
        throw new Error("Invalid blob key.");
      }
      fs.mkdirSync(path.dirname(fullPath), { recursive: true });
      fs.writeFileSync(fullPath, data);
      if (opts?.contentType) {
        fs.writeFileSync(fullPath + ".meta.json", JSON.stringify({ contentType: opts.contentType }));
      }
    },
    async getUrl(key: string) {
      const safeKey = key.replace(/[^a-zA-Z0-9._/-]/g, "_");
      return `/blobs/${safeKey}`;
    },
    async delete(key: string) {
      const safeKey = key.replace(/[^a-zA-Z0-9._/-]/g, "_");
      const fullPath = path.resolve(blobsDir, safeKey);
      if (fs.existsSync(fullPath)) fs.unlinkSync(fullPath);
      if (fs.existsSync(fullPath + ".meta.json")) fs.unlinkSync(fullPath + ".meta.json");
    },
  };
}
