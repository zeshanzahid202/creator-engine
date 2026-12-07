import express from "express";
import cors from "cors";
import helmet from "helmet";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { eq } from "drizzle-orm";
import { Actions, HttpError } from "./actions";
import * as schema from "./schema";
import { createLocalBlobStore, createSqliteDrizzle, type AuthActor, type Ctx } from "../../sdk/index";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "../..");
const dbPath = path.resolve(rootDir, process.env.DATABASE_PATH || "./app.db");
const blobsDir = path.resolve(rootDir, process.env.BLOBS_DIR || "./storage/blobs");
const distDir = path.resolve(rootDir, "client/dist");

const INSECURE_SECRETS = new Set([
  "",
  "0123456789abcdef0123456789abcdef",
  "changeme",
  "secret",
  "dev-secret",
]);

function requireAuthSecret(): string {
  const secret = (process.env.BRAND_STUDIO_SECRET || process.env.SECRET_KEY || "").trim();
  if (INSECURE_SECRETS.has(secret) || secret.length < 32) {
    throw new HttpError(500, "Brand Studio authentication secret is not configured.");
  }
  return secret;
}

function base64UrlDecode(segment: string): Buffer {
  const norm = segment.replace(/-/g, "+").replace(/_/g, "/");
  const pad = norm.length % 4 === 0 ? "" : "=".repeat(4 - (norm.length % 4));
  return Buffer.from(norm + pad, "base64");
}

function verifyBearerJwt(authHeader: string | undefined): { memberId: number; workspaceId?: number } {
  if (!authHeader || !authHeader.startsWith("Bearer ")) {
    throw new HttpError(401, "Authentication required.");
  }
  const token = authHeader.slice(7).trim();
  const parts = token.split(".");
  if (parts.length !== 3) {
    throw new HttpError(401, "Invalid authentication token.");
  }

  let header: { alg?: unknown };
  let payload: { sub?: unknown; exp?: unknown; workspaceId?: unknown };
  try {
    header = JSON.parse(base64UrlDecode(parts[0]!).toString("utf8")) as { alg?: unknown };
    payload = JSON.parse(base64UrlDecode(parts[1]!).toString("utf8")) as {
      sub?: unknown;
      exp?: unknown;
      workspaceId?: unknown;
    };
  } catch {
    throw new HttpError(401, "Invalid authentication token.");
  }

  if (header.alg !== "HS256") {
    throw new HttpError(401, "Unsupported token algorithm.");
  }

  const secret = requireAuthSecret();
  const signingInput = `${parts[0]}.${parts[1]}`;
  const expectedSig = crypto.createHmac("sha256", secret).update(signingInput).digest();
  let actualSig: Buffer;
  try {
    actualSig = base64UrlDecode(parts[2]!);
  } catch {
    throw new HttpError(401, "Invalid authentication token.");
  }
  if (actualSig.length !== expectedSig.length || !crypto.timingSafeEqual(actualSig, expectedSig)) {
    throw new HttpError(401, "Invalid authentication token.");
  }

  const nowSec = Math.floor(Date.now() / 1000);
  if (typeof payload.exp !== "number" || payload.exp <= nowSec) {
    throw new HttpError(401, "Authentication token has expired.");
  }

  const memberId = Number(payload.sub);
  if (!Number.isInteger(memberId) || memberId <= 0) {
    throw new HttpError(401, "Invalid token subject.");
  }
  const workspaceId =
    payload.workspaceId != null && Number.isInteger(Number(payload.workspaceId))
      ? Number(payload.workspaceId)
      : undefined;
  return { memberId, workspaceId };
}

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

async function resolveAuthenticatedActor(req: express.Request): Promise<AuthActor> {
  const claims = verifyBearerJwt(req.headers.authorization);
  const member = (
    await db.select().from(schema.members).where(eq(schema.members.id, claims.memberId)).limit(1)
  )[0];
  if (!member) {
    throw new HttpError(401, "Authenticated member no longer exists.");
  }
  if (claims.workspaceId !== undefined && claims.workspaceId !== member.workspaceId) {
    throw new HttpError(403, "Workspace claim mismatch.");
  }
  return {
    memberId: member.id,
    workspaceId: member.workspaceId,
    role: member.role,
    name: member.name,
  };
}

const PUBLIC_REVIEW_ACTIONS = new Set([
  "getReviewByToken",
  "addReviewComment",
  "decideReview",
]);

const ALLOWED_ORIGINS = new Set(
  (process.env.ALLOWED_ORIGINS ||
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4003,http://127.0.0.1:4003")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean),
);

const app = express();
app.use(helmet({ contentSecurityPolicy: false }));
app.use(
  cors({
    origin: (origin, cb) => {
      if (!origin || ALLOWED_ORIGINS.has(origin)) {
        cb(null, true);
      } else {
        cb(new Error("Origin not allowed"));
      }
    },
  }),
);
app.use(express.json({ limit: "25mb" }));

app.get("/api/health", (_req, res) => {
  res.json({
    status: "ok",
    app: "UniEraX Creator Engine (Brand Studio)",
    isolation: "local-only-authenticated",
    database: path.basename(dbPath),
  });
});

// Secure authenticated or scoped-review-token blob access (replaces public express.static("/blobs"))
app.get(/^\/(?:api\/)?blobs\/(.+)$/, async (req, res) => {
  try {
    const rawKey = (req.params[0] || "").replace(/\\/g, "/").replace(/^\/+/, "");
    const segments = rawKey.split("/").filter(Boolean);
    if (
      !rawKey ||
      rawKey.includes("\0") ||
      segments.some((s) => s === "." || s === ".." || s.endsWith(".meta.json"))
    ) {
      res.status(403).json({ ok: false, error: "Forbidden blob path." });
      return;
    }

    const safeKey = segments.map((s) => s.replace(/[^a-zA-Z0-9._-]/g, "_")).join("/");
    const realRoot = path.resolve(blobsDir);
    const fullPath = path.resolve(realRoot, safeKey);
    if (!(fullPath === realRoot || fullPath.startsWith(realRoot + path.sep))) {
      res.status(403).json({ ok: false, error: "Forbidden blob path." });
      return;
    }

    let authorized = false;
    const reviewToken = typeof req.query.reviewToken === "string" ? req.query.reviewToken.trim() : "";

    if (req.headers.authorization) {
      const actor = await resolveAuthenticatedActor(req);
      const assetRows = await db
        .select()
        .from(schema.assets)
        .where(eq(schema.assets.workspaceId, actor.workspaceId));
      if (assetRows.some((a) => a.blobKey === safeKey || a.thumbBlobKey === safeKey)) {
        authorized = true;
      } else if (safeKey.startsWith(`renders/job-`) && safeKey.endsWith(".png")) {
        const jobId = Number(safeKey.slice("renders/job-".length, -".png".length));
        if (Number.isInteger(jobId) && jobId > 0) {
          const job = (
            await db.select().from(schema.renderJobs).where(eq(schema.renderJobs.id, jobId)).limit(1)
          )[0];
          if (job) {
            const rev = (
              await db.select().from(schema.revisions).where(eq(schema.revisions.id, job.revisionId)).limit(1)
            )[0];
            if (rev) {
              const deliv = (
                await db.select().from(schema.deliverables).where(eq(schema.deliverables.id, rev.deliverableId)).limit(1)
              )[0];
              if (deliv) {
                const camp = (
                  await db.select().from(schema.campaigns).where(eq(schema.campaigns.id, deliv.campaignId)).limit(1)
                )[0];
                if (camp && camp.workspaceId === actor.workspaceId) {
                  authorized = true;
                }
              }
            }
          }
        }
      }
      if (!authorized) {
        res.status(403).json({ ok: false, error: "Access denied for this workspace blob." });
        return;
      }
    } else if (reviewToken) {
      const review = (
        await db.select().from(schema.reviews).where(eq(schema.reviews.token, reviewToken)).limit(1)
      )[0];
      if (!review || (!review.decision && review.expiresAt.getTime() < Date.now())) {
        res.status(403).json({ ok: false, error: "Invalid or expired review token." });
        return;
      }
      const jobRows = await db
        .select()
        .from(schema.renderJobs)
        .where(eq(schema.renderJobs.revisionId, review.revisionId));
      if (jobRows.some((j) => j.blobKey === safeKey)) {
        authorized = true;
      } else {
        res.status(403).json({ ok: false, error: "Blob is outside the scope of this review." });
        return;
      }
    } else {
      res.status(401).json({ ok: false, error: "Authentication required." });
      return;
    }

    if (!fs.existsSync(fullPath) || !fs.statSync(fullPath).isFile()) {
      res.status(404).json({ ok: false, error: "Blob not found." });
      return;
    }

    let contentType = "application/octet-stream";
    if (fs.existsSync(fullPath + ".meta.json")) {
      try {
        const meta = JSON.parse(fs.readFileSync(fullPath + ".meta.json", "utf8")) as { contentType?: string };
        if (meta.contentType) contentType = meta.contentType;
      } catch {
        // Keep safe default
      }
    }
    res.setHeader("Content-Type", contentType);
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("Cache-Control", "private, max-age=300");
    res.sendFile(fullPath);
  } catch (err) {
    if (err instanceof HttpError) {
      res.status(err.statusCode).json({ ok: false, error: err.message });
      return;
    }
    res.status(401).json({ ok: false, error: "Authentication required." });
  }
});

app.post("/actions", async (req, res) => {
  const { action, args } = (req.body ?? {}) as { action?: string; args?: unknown };
  if (!action || !(action in Actions)) {
    res.status(404).json({ ok: false, error: `Unknown action: ${String(action)}` });
    return;
  }

  let actor: AuthActor | undefined;
  if (!PUBLIC_REVIEW_ACTIONS.has(action)) {
    try {
      actor = await resolveAuthenticatedActor(req);
    } catch (err) {
      const code = err instanceof HttpError ? err.statusCode : 401;
      const msg = err instanceof HttpError ? err.message : "Authentication required.";
      res.status(code).json({ ok: false, error: msg });
      return;
    }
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
    actor,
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
    if (err instanceof HttpError) {
      res.status(err.statusCode).json({ ok: false, error: err.message });
      return;
    }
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
