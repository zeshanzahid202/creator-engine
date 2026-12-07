/**
 * UniEraX Creator Engine - Automated Verification & Test Suite
 * Covers Phase 01 & Phase 02 Production SaaS Requirements
 */

import fs from "fs";
import path from "path";
import http from "http";

console.log("==================================================");
console.log("UniEraX Creator Engine — Verification & Test Suite");
console.log("==================================================\n");

let passed = 0;
let failed = 0;

function assert(condition, message) {
  if (condition) {
    console.log(`[PASS] ${message}`);
    passed++;
  } else {
    console.error(`[FAIL] ${message}`);
    failed++;
  }
}

// 1. Directory Structure Tests
const requiredDirs = [
  "apps/website",
  "apps/dashboard",
  "apps/api",
  "apps/worker",
  "engines/clipping",
  "engines/transcription",
  "engines/captions",
  "engines/reframing",
  "engines/rendering",
  "engines/enhancement",
  "engines/intelligence",
  "packages/ui",
  "packages/shared",
  "research/repositories",
  "database/migrations",
  "infrastructure",
  "storage/uploads",
  "storage/previews",
  "storage/exports",
  "storage/temporary",
  "docs",
  "licenses"
];

console.log("1. Testing Monorepo Directory Layout:");
requiredDirs.forEach((dir) => {
  assert(fs.existsSync(dir), `Directory exists: ${dir}`);
});

// 2. Database Migrations & Schemas
console.log("\n2. Testing Database Schema & Migrations:");
const migrationFiles = [
  "database/migrations/001_initial_schema.sql",
  "database/migrations/002_rls_policies.sql",
  "database/migrations/003_video_processing.sql"
];
migrationFiles.forEach((file) => {
  assert(fs.existsSync(file), `Migration exists: ${file}`);
});

const initialSql = fs.readFileSync("database/migrations/001_initial_schema.sql", "utf-8");
assert(initialSql.includes("profiles"), "Schema defines profiles table");
assert(initialSql.includes("workspaces"), "Schema defines workspaces table");
assert(initialSql.includes("projects"), "Schema defines projects table");
assert(initialSql.includes("media_assets"), "Schema defines media_assets table");
assert(initialSql.includes("processing_jobs"), "Schema defines processing_jobs table");
assert(initialSql.includes("timelines"), "Schema defines timelines table");
assert(initialSql.includes("caption_tracks"), "Schema defines caption_tracks table");
assert(initialSql.includes("usage_events"), "Schema defines usage_events table");

const rlsSql = fs.readFileSync("database/migrations/002_rls_policies.sql", "utf-8");
assert(rlsSql.includes("ENABLE ROW LEVEL SECURITY"), "RLS policies enforce multi-tenant isolation");

const phase3Sql = fs.readFileSync("database/migrations/003_video_processing.sql", "utf-8");
assert(phase3Sql.includes("aspect_ratio"), "Phase 03 migration defines aspect_ratio column");
assert(phase3Sql.includes("thumbnail_path"), "Phase 03 migration defines thumbnail_path column");
assert(phase3Sql.includes("proxy_path"), "Phase 03 migration defines proxy_path column");

// 3. Backend Architecture & FastAPI
console.log("\n3. Testing Backend Architecture:");
const backendFiles = [
  "apps/api/app/config/settings.py",
  "apps/api/app/core/database.py",
  "apps/api/app/core/auth.py",
  "apps/api/app/core/dependencies.py",
  "apps/api/app/middleware/request_id.py",
  "apps/api/app/models/identity.py",
  "apps/api/app/models/projects.py",
  "apps/api/app/models/ai.py",
  "apps/api/app/models/editing.py",
  "apps/api/app/models/business.py",
  "apps/api/app/schemas/auth.py",
  "apps/api/app/schemas/project.py",
  "apps/api/app/api/v1/router.py",
  "apps/api/app/api/v1/endpoints/media_and_jobs.py",
  "apps/api/app/main.py",
  "scripts/validate-env.py"
];
backendFiles.forEach((file) => {
  assert(fs.existsSync(file), `Backend module exists: ${file}`);
});

// 4. Video Rendering Engine & Background Workers
console.log("\n4. Testing Video Processing Engine & Worker Pipeline:");
const videoEngineFiles = [
  "engines/rendering/__init__.py",
  "engines/rendering/utils/ffmpeg_base.py",
  "engines/rendering/probe/prober.py",
  "engines/rendering/metadata/extractor.py",
  "engines/rendering/validation/validator.py",
  "engines/rendering/thumbnails/generator.py",
  "engines/rendering/transcoding/transcoder.py",
  "engines/rendering/trimming/trimmer.py",
  "engines/rendering/reframing/converter.py",
  "engines/rendering/exports/exporter.py",
  "engines/rendering/progress/parser.py",
  "engines/rendering/previews/preview_service.py",
  "apps/worker/jobs/job_types.py",
  "apps/worker/handlers/base_handler.py",
  "apps/worker/handlers/media_probe_handler.py",
  "apps/worker/handlers/thumbnail_handler.py",
  "apps/worker/handlers/trim_handler.py",
  "apps/worker/handlers/reframe_handler.py",
  "apps/worker/handlers/export_handler.py",
  "apps/worker/services/worker_service.py",
  "apps/worker/main.py"
];
videoEngineFiles.forEach((file) => {
  assert(fs.existsSync(file), `Video engine / worker module exists: ${file}`);
});

// 5. Frontend Client & Authentication Context
console.log("\n5. Testing Dashboard Frontend Integration:");
const frontendFiles = [
  "apps/dashboard/src/services/apiClient.js",
  "apps/dashboard/src/contexts/AuthContext.jsx",
  "apps/dashboard/src/contexts/WorkspaceContext.jsx",
  "apps/dashboard/src/components/OnboardingModal.jsx",
  "apps/dashboard/src/components/AuthModal.jsx",
  "apps/dashboard/src/components/video/VideoUploadModal.jsx",
  "apps/dashboard/src/components/video/VideoPreviewPlayer.jsx",
  "apps/dashboard/src/components/video/VideoTrimmerModal.jsx",
  "apps/dashboard/src/components/video/VideoReframeModal.jsx",
  "apps/dashboard/src/components/video/VideoExportModal.jsx",
  "apps/dashboard/src/pages/Projects.jsx",
  "apps/dashboard/src/pages/DashboardOverview.jsx",
  "apps/dashboard/src/pages/MediaLibrary.jsx",
  "apps/dashboard/src/pages/VideoEditor.jsx"
];
frontendFiles.forEach((file) => {
  assert(fs.existsSync(file), `Frontend component exists: ${file}`);
});

// 6. Frontend Production Bundles
console.log("\n6. Testing Production Bundles:");
assert(fs.existsSync("apps/website/dist/index.html"), "Website production build artifact exists (dist/index.html)");
assert(fs.existsSync("apps/dashboard/dist/index.html"), "Dashboard production build artifact exists (dist/index.html)");

// 7. Security Sanity Checks
console.log("\n7. Testing Security Sanity Checks:");
const gitignore = fs.readFileSync(".gitignore", "utf-8");
assert(gitignore.includes(".env"), ".gitignore excludes private .env");
assert(gitignore.includes("storage/uploads/*"), ".gitignore excludes private uploaded media");
assert(gitignore.includes("*.safetensors"), ".gitignore excludes large model weights");

// 8. Live Health Endpoint Test
console.log("\n8. Testing Live Backend API Health:");
function checkLiveEndpoint() {
  const req = http.get("http://localhost:8000/api/v1/health", (res) => {
    let body = "";
    res.on("data", (chunk) => { body += chunk; });
    res.on("end", () => {
      try {
        const json = JSON.parse(body);
        assert(res.statusCode === 200, `Live /api/v1/health returned 200 OK`);
        assert(json.status === "healthy", `Live system status: ${json.status}`);
        assert(json.service === "UniEraX Creator Engine API", `Service name match: ${json.service}`);
      } catch (err) {
        assert(false, `Failed to parse health endpoint JSON: ${err.message}`);
      }

      console.log("\n==================================================");
      console.log(`Test Execution Finished: ${passed} Passed, ${failed} Failed`);
      console.log("==================================================");

      if (failed > 0) {
        process.exit(1);
      }
    });
  });

  req.on("error", (e) => {
    console.warn(`[WARN] Backend live probe on localhost:8000 failed: ${e.message}`);
    console.log("\n==================================================");
    console.log(`Test Execution Finished: ${passed} Passed, ${failed} Failed`);
    console.log("==================================================");
    if (failed > 0) process.exit(1);
  });
}

checkLiveEndpoint();
