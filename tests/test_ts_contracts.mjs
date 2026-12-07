import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { build } from "esbuild";

const rootDir = process.cwd();
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "ce-ts-contracts-"));
const outBundle = path.join(tmpDir, "contracts.mjs");

try {
  const entryTs = path.join(tmpDir, "entry.ts");
  fs.writeFileSync(
    entryTs,
    [
      `export * from ${JSON.stringify(path.join(rootDir, "packages/scene-engine/src/index.ts"))};`,
      `export * from ${JSON.stringify(path.join(rootDir, "packages/brand-engine/src/index.ts"))};`,
      `export * from ${JSON.stringify(path.join(rootDir, "packages/shared-contracts/src/index.ts"))};`,
    ].join("\n"),
    "utf8"
  );

  await build({
    entryPoints: [entryTs],
    bundle: true,
    format: "esm",
    platform: "node",
    outfile: outBundle,
  });

  const mod = await import(pathToFileURL(outBundle).href);

  const validScene = mod.validateSceneGraph(structuredClone(mod.SYNTHETIC_SCENE_GRAPH_FIXTURE));
  assert.equal(validScene.schemaVersion, "1.0.0");

  // Reject invalid schema version
  const badVer = structuredClone(mod.SYNTHETIC_SCENE_GRAPH_FIXTURE);
  badVer.schemaVersion = "9.9.9";
  assert.throws(() => mod.validateSceneGraph(badVer), mod.SceneGraphValidationError);

  // Reject invalid node type
  const badType = structuredClone(mod.SYNTHETIC_SCENE_GRAPH_FIXTURE);
  badType.layers[1].type = "unknown_node";
  assert.throws(() => mod.validateSceneGraph(badType), mod.SceneGraphValidationError);

  // Reject circular parent ref
  const badCycle = structuredClone(mod.SYNTHETIC_SCENE_GRAPH_FIXTURE);
  badCycle.layers[0].parentId = "lyr_headline";
  assert.throws(() => mod.validateSceneGraph(badCycle), mod.SceneGraphValidationError);

  // Reject malformed assetId
  const badAsset = structuredClone(mod.SYNTHETIC_SCENE_GRAPH_FIXTURE);
  badAsset.layers[1].content.assetId = "../../secret.png";
  assert.throws(() => mod.validateSceneGraph(badAsset), mod.SceneGraphValidationError);

  // BrandDNA validation
  const validBrand = mod.validateBrandDNA(structuredClone(mod.SYNTHETIC_BRAND_DNA_FIXTURE));
  assert.equal(validBrand.deterministicRules.enforcementMode, "deterministic");
  assert.equal(validBrand.advisoryGuidance.enforcementMode, "advisory_non_deterministic");
  assert.ok(mod.contrastRatio("#F0F0F6", "#101116") > 12.0);
  assert.deepEqual(mod.findRestrictedTerms("Get guaranteed wins", ["guaranteed"]), ["guaranteed"]);

  const badHexBrand = structuredClone(mod.SYNTHETIC_BRAND_DNA_FIXTURE);
  badHexBrand.deterministicRules.palette.accent = "not-a-hex";
  assert.throws(() => mod.validateBrandDNA(badHexBrand), mod.BrandDNAValidationError);

  console.log("TS Contract Verification Passed: SceneGraph v1.0 & BrandDNA v1.0");
} finally {
  fs.rmSync(tmpDir, { recursive: true, force: true });
}
