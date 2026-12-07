import express from "express";
import cors from "cors";
import helmet from "helmet";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Actions } from "./actions";
import { createLocalBlobStore, createSqliteDrizzle, type Ctx } from "../../sdk/index";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "../..");
const dbPath = path.resolve(rootDir, process.env.DATABASE_PATH || "./app.db");
const blobsDir = path.resolve(rootDir, process.env.BLOBS_DIR || "./storage/blobs");
const distDir = path.resolve(rootDir, "client/dist");

const { sqlite, db } = createSqliteDrizzle(dbPath);
const blobs = createLocalBlobStore(blobsDir);

const tables = sqlite
  .prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='workspaces'")
  .all();
if (tables.length === 0) {
  const drizzleDir = path.resolve(rootDir, "drizzle");
  if (fs.existsSync(drizzleDir)) {
    const sqlFiles = fs
      .readdirSync(drizzleDir)
      .filter((f) => f.endsWith(".sql"))
      .sort();
    for (const f of sqlFiles) {
      const sqlText = fs.readFileSync(path.join(drizzleDir, f), "utf8");
      for (const stmt of sqlText.split("--> statement-breakpoint")) {
        const trimmed = stmt.trim();
        if (trimmed) sqlite.exec(trimmed);
      }
    }
  }
}

const app = express();
app.use(helmet({ contentSecurityPolicy: false }));
app.use(cors());
app.use(express.json({ limit: "25mb" }));

app.get("/api/health", (_req, res) => {
  res.json({ status: "ok", app: "UniEraX Creator Engine (Brand Studio)", database: path.basename(dbPath) });
});

app.use("/blobs", express.static(blobsDir));

app.post("/actions", async (req, res) => {
  const { action, args } = (req.body ?? {}) as { action?: string; args?: unknown };
  if (!action || !(action in Actions)) {
    res.status(404).json({ ok: false, error: `Unknown action: ${String(action)}` });
    return;
  }

  const def = Actions[action as keyof typeof Actions];
  const parsed = def.request.safeParse(args ?? {});
  if (!parsed.success) {
    res.status(400).json({
      ok: false,
      error: parsed.error.issues.map((i: { message: string }) => i.message).join("; ") || "Invalid request arguments",
    });
    return;
  }

  let invalidated = false;
  const ctx: Ctx = {
    db: () => db as any,
    invalidateQueries: () => {
      invalidated = true;
    },
    blobs,
  };

  try {
    const result = await def.handler(ctx, parsed.data as any);
    const out = def.response.safeParse(result);
    if (!out.success) {
      res.status(500).json({ ok: false, error: `Action "${action}" response schema mismatch.` });
      return;
    }
    res.json({ ok: true, result: out.data, invalidated });
  } catch (err) {
    const message = err instanceof Error ? err.message : "Action execution failed";
    res.status(400).json({ ok: false, error: message });
  }
});

if (fs.existsSync(distDir)) {
  app.use(express.static(distDir));
  app.get(/^(?!\/(actions|api|blobs)).*/, (_req, res) => {
    res.sendFile(path.join(distDir, "index.html"));
  });
}

const port = Number(process.env.PORT || 4003);
const host = process.env.HOST || "127.0.0.1";
app.listen(port, host, () => {
  console.log(`Creator Engine Brand Studio API running on http://${host}:${port}`);
});
