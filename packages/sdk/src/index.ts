/**
 * Clean-room Headless Creator Engine SDK (`@creator-engine/sdk`).
 * Independently authored REST client connecting applications to Creator Engine v1 APIs.
 */

import type { BrandConfigContract } from "@creator-engine/shared-contracts";
import type { SceneGraphV1 } from "@creator-engine/scene-engine";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";

export interface CreatorEngineClientOptions {
  baseUrl: string;
  accessToken?: string;
}

export interface ApiEnvelope<T = unknown> {
  success: boolean;
  data: T;
  message?: string | null;
}

export class CreatorEngineApiError extends Error {
  readonly status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "CreatorEngineApiError";
    this.status = status;
  }
}

export class CreatorEngineClient {
  private readonly baseUrl: string;
  private accessToken?: string;

  constructor(options: CreatorEngineClientOptions) {
    this.baseUrl = options.baseUrl.replace(/\/+$/, "");
    this.accessToken = options.accessToken;
  }

  setAccessToken(token?: string): void {
    this.accessToken = token;
  }

  getAccessToken(): string | undefined {
    return this.accessToken;
  }

  async request<T = unknown>(path: string, init: RequestInit = {}): Promise<ApiEnvelope<T>> {
    const headers = new Headers(init.headers);
    if (this.accessToken) {
      headers.set("Authorization", `Bearer ${this.accessToken}`);
    }
    if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    const res = await fetch(`${this.baseUrl}${path}`, { ...init, headers });
    const text = await res.text();
    let parsed: Record<string, unknown> = {};
    try {
      parsed = text ? (JSON.parse(text) as Record<string, unknown>) : {};
    } catch {
      parsed = {};
    }

    if (!res.ok) {
      const errObj = parsed.error as Record<string, unknown> | undefined;
      const msg =
        (typeof parsed.detail === "string" ? parsed.detail : undefined) ||
        (errObj && typeof errObj.message === "string" ? errObj.message : undefined) ||
        `HTTP ${res.status}`;
      throw new CreatorEngineApiError(msg, res.status);
    }

    return parsed as unknown as ApiEnvelope<T>;
  }

  async fetchBinary(pathOrUrl: string): Promise<Blob> {
    const fullUrl = pathOrUrl.startsWith("http")
      ? pathOrUrl
      : pathOrUrl.startsWith("/api/v1")
      ? `${this.baseUrl.replace(/\/api\/v1$/, "")}${pathOrUrl}`
      : `${this.baseUrl}${pathOrUrl}`;
    const headers: Record<string, string> = {};
    if (this.accessToken) {
      headers.Authorization = `Bearer ${this.accessToken}`;
    }
    const res = await fetch(fullUrl, { headers });
    if (!res.ok) {
      throw new CreatorEngineApiError(`Download failed (HTTP ${res.status})`, res.status);
    }
    return await res.blob();
  }

  async getHealth(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/health`);
    if (!res.ok) {
      throw new CreatorEngineApiError(`Health request failed (HTTP ${res.status})`, res.status);
    }
    return (await res.json()) as Record<string, unknown>;
  }

  async getModuleManifest(): Promise<{ version: string; modules: Array<Record<string, unknown>> }> {
    const res = await fetch(`${this.baseUrl}/modules/manifest`);
    if (!res.ok) {
      throw new CreatorEngineApiError(`Module manifest request failed (HTTP ${res.status})`, res.status);
    }
    return (await res.json()) as { version: string; modules: Array<Record<string, unknown>> };
  }

  listJobs(workspaceId: string, projectId?: string) {
    const qs = new URLSearchParams({ workspace_id: workspaceId });
    if (projectId) qs.set("project_id", projectId);
    return this.request<Array<Record<string, unknown>>>(`/jobs/?${qs.toString()}`);
  }

  getJob(jobId: string) {
    return this.request<Record<string, unknown>>(`/jobs/${encodeURIComponent(jobId)}`);
  }

  cancelJob(jobId: string) {
    return this.request<{ job_id: string; status: string }>(`/jobs/${encodeURIComponent(jobId)}/cancel`, {
      method: "POST",
    });
  }

  retryJob(jobId: string) {
    return this.request<Record<string, unknown>>(`/jobs/${encodeURIComponent(jobId)}/retry`, {
      method: "POST",
    });
  }

  recoverStaleJobs(workspaceId: string) {
    return this.request<{ recovered_count: number; job_ids: string[] }>(
      `/jobs/recover-stale?workspace_id=${encodeURIComponent(workspaceId)}`,
      { method: "POST" }
    );
  }

  // Auth
  login(email: string, password: string) {
    return this.request<{ access_token: string; user_id: string; email: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  }

  register(email: string, password: string, fullName?: string) {
    return this.request<{ access_token: string; user_id: string; email: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
  }

  me() {
    return this.request<{ id: string; email: string; full_name?: string }>("/auth/me");
  }

  logout() {
    return this.request("/auth/logout", { method: "POST" });
  }

  // Workspaces & Projects
  listWorkspaces() {
    return this.request<Array<{ id: string; name: string; role: string; plan_tier: string }>>("/workspaces/");
  }

  getWorkspaceSettings(workspaceId: string) {
    return this.request<{
      theme: string;
      reduced_motion: boolean;
      autosave_enabled: boolean;
      autosave_interval_sec: number;
      default_aspect: string;
      default_caption_style: string;
      active_brand_version_id?: string | null;
      last_project_id?: string | null;
      editor_preferences?: Record<string, unknown>;
    }>(`/workspaces/${encodeURIComponent(workspaceId)}/settings`);
  }

  updateWorkspaceSettings(workspaceId: string, settings: Record<string, unknown>) {
    return this.request<Record<string, unknown>>(`/workspaces/${encodeURIComponent(workspaceId)}/settings`, {
      method: "PUT",
      body: JSON.stringify(settings),
    });
  }

  listWorkspaceMembers(workspaceId: string) {
    return this.request<Array<{ id: string; workspace_id: string; user_id: string; email: string; full_name?: string; role: string; created_at: string }>>(
      `/workspaces/${encodeURIComponent(workspaceId)}/members`
    );
  }

  addWorkspaceMember(workspaceId: string, email: string, role: string) {
    return this.request<{ id: string; email: string; role: string }>(
      `/workspaces/${encodeURIComponent(workspaceId)}/members`,
      { method: "POST", body: JSON.stringify({ email, role }) }
    );
  }

  listProjects(workspaceId: string, statusFilter?: string, search?: string) {
    const qs = new URLSearchParams({ workspace_id: workspaceId });
    if (statusFilter) qs.set("status", statusFilter);
    if (search) qs.set("search", search);
    return this.request<Array<{ id: string; title: string; description?: string; project_type: string; status: string; updated_at?: string; settings?: Record<string, unknown> }>>(
      `/projects/?${qs.toString()}`
    );
  }

  createProject(workspaceId: string, title: string, projectType = "campaign", description = "") {
    return this.request<{ id: string; title: string }>("/projects/", {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId, title, project_type: projectType, description }),
    });
  }

  updateProject(projectId: string, payload: { title?: string; description?: string; status?: string }) {
    return this.request<{ id: string; title: string; description?: string; status: string }>(
      `/projects/${encodeURIComponent(projectId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  deleteProject(projectId: string) {
    return this.request<{ deleted_id: string }>(`/projects/${encodeURIComponent(projectId)}`, {
      method: "DELETE",
    });
  }

  duplicateProject(projectId: string) {
    return this.request<{ id: string; title: string; status: string }>(
      `/projects/${encodeURIComponent(projectId)}/duplicate`,
      { method: "POST" }
    );
  }

  archiveProject(projectId: string) {
    return this.request<{ id: string; title: string; status: string }>(
      `/projects/${encodeURIComponent(projectId)}/archive`,
      { method: "POST" }
    );
  }

  restoreProject(projectId: string) {
    return this.request<{ id: string; title: string; status: string }>(
      `/projects/${encodeURIComponent(projectId)}/restore`,
      { method: "POST" }
    );
  }

  updateProjectSettings(projectId: string, settings: Record<string, unknown>) {
    return this.request<Record<string, unknown>>(`/projects/${encodeURIComponent(projectId)}/settings`, {
      method: "PUT",
      body: JSON.stringify(settings),
    });
  }

  exportProjectBundle(projectId: string, format: "ceproj" | "zip" = "ceproj") {
    return this.fetchBinary(`/projects/${encodeURIComponent(projectId)}/export?format=${format}`);
  }

  importProjectBundle(workspaceId: string, bundle: Record<string, unknown>, titleOverride?: string) {
    return this.request<{ id: string; title: string; status: string }>("/projects/import", {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId, bundle, title_override: titleOverride }),
    });
  }

  // BrandDNA
  listBrands(workspaceId: string) {
    return this.request<Array<{ id: string; brand_kit_id: string; brand_name: string; version_no: number; contrast_ratio: number; dna: BrandDNAV1 }>>(
      `/brands/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  createBrand(payload: Record<string, unknown>) {
    return this.request<{ id: string; brand_kit_id: string; brand_name: string; dna: BrandDNAV1 }>("/brands/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  createBrandVersion(brandKitId: string, payload: Record<string, unknown>) {
    return this.request<{ id: string; brand_kit_id: string; brand_name: string; version_no: number; contrast_ratio: number; dna: BrandDNAV1 }>(
      `/brands/${encodeURIComponent(brandKitId)}/versions`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  validateBrandContent(brandVersionId: string, payload: Record<string, unknown>) {
    return this.request<{ compliant: boolean; blocking_count: number; warning_count: number; measured_contrast?: number; issues: Array<{ rule: string; severity: string; message: string }> }>(
      `/brands/${encodeURIComponent(brandVersionId)}/validate-content`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  // Scenes
  listSceneTemplates() {
    return this.request<Array<{ templateId: string; name: string; category: string; description: string; scene: SceneGraphV1 }>>(
      "/scenes/templates"
    );
  }

  listScenes(workspaceId: string, projectId?: string) {
    const q = projectId ? `&project_id=${encodeURIComponent(projectId)}` : "";
    return this.request<Array<{ id: string; title: string; current_version_no: number; quality_score?: number; scene: SceneGraphV1; brand_version_id?: string; project_id?: string }>>(
      `/scenes/?workspace_id=${encodeURIComponent(workspaceId)}${q}`
    );
  }

  createScene(payload: { workspace_id: string; project_id?: string; brand_version_id?: string; title: string; template_id?: string; scene?: SceneGraphV1 }) {
    return this.request<{ id: string; title: string; scene: SceneGraphV1; quality_gate: Record<string, unknown> }>(
      "/scenes/",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  getScene(sceneId: string) {
    return this.request<{ id: string; title: string; current_version_no: number; brand_version_id?: string; scene: SceneGraphV1; quality_gate: Record<string, unknown> }>(
      `/scenes/${encodeURIComponent(sceneId)}`
    );
  }

  updateScene(sceneId: string, scene: SceneGraphV1, changeSummary = "Edited composition", title?: string) {
    return this.request<{ id: string; current_version_no: number; scene: SceneGraphV1; quality_gate: Record<string, unknown> }>(
      `/scenes/${encodeURIComponent(sceneId)}`,
      { method: "PUT", body: JSON.stringify({ scene, change_summary: changeSummary, title }) }
    );
  }

  listSceneRevisions(sceneId: string) {
    return this.request<Array<{ id: string; version_no: number; content_hash: string; change_summary: string; created_at: string }>>(
      `/scenes/${encodeURIComponent(sceneId)}/revisions`
    );
  }

  restoreSceneRevision(sceneId: string, versionNo: number) {
    return this.request<{ id: string; current_version_no: number; scene: SceneGraphV1; quality_gate: Record<string, unknown> }>(
      `/scenes/${encodeURIComponent(sceneId)}/restore/${versionNo}`,
      { method: "POST" }
    );
  }

  reflowScene(sceneId: string, targetAspect: string) {
    return this.request<{ id: string; current_version_no: number; scene: SceneGraphV1; quality_gate: Record<string, unknown> }>(
      `/scenes/${encodeURIComponent(sceneId)}/reflow`,
      { method: "POST", body: JSON.stringify({ target_aspect: targetAspect, persist: true }) }
    );
  }

  exportScene(sceneId: string, formats: string[], includeZip = false, pageIndex?: number) {
    return this.request<{ scene_id: string; artifacts: Array<{ export_id: string; format: string; file_name: string; file_size_bytes: number; sha256: string; download_url: string }> }>(
      `/scenes/${encodeURIComponent(sceneId)}/export`,
      { method: "POST", body: JSON.stringify({ formats, include_zip: includeZip, page_index: pageIndex }) }
    );
  }

  getPaletteHarmony(baseHex: string, scheme: "complementary" | "analogous" | "triadic" | "monochrome" = "analogous") {
    return this.request<{ base: string; scheme: string; swatches: Array<{ hex: string; best_text: string; contrast_on_white: number; contrast_on_dark: number; wcag_aa: boolean }>; suggested_brand_palette: Record<string, string> }>(
      `/scenes/palette-harmony?base_hex=${encodeURIComponent(baseHex)}&scheme=${encodeURIComponent(scheme)}`
    );
  }

  importSvgScene(payload: { workspace_id: string; svg_markup: string; title: string; width?: number; height?: number; project_id?: string; brand_version_id?: string }) {
    return this.request<{ id: string; title: string; current_version_no: number; scene: SceneGraphV1 }>(
      "/scenes/import-svg",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  traceRasterScene(workspaceId: string, options: { title?: string; file?: File; mediaAssetId?: string; projectId?: string }) {
    const fd = new FormData();
    fd.append("workspace_id", workspaceId);
    fd.append("title", options.title || "Traced Vector Artwork");
    if (options.projectId) fd.append("project_id", options.projectId);
    if (options.file) fd.append("file", options.file);
    if (options.mediaAssetId) fd.append("media_asset_id", options.mediaAssetId);
    return this.request<{ id: string; title: string; current_version_no: number; scene: SceneGraphV1 }>(
      "/scenes/trace-image",
      { method: "POST", body: fd }
    );
  }

  deleteScene(sceneId: string) {
    return this.request<{ deleted_id: string }>(`/scenes/${encodeURIComponent(sceneId)}`, {
      method: "DELETE",
    });
  }

  // Writing & AI Provider
  getAiProviderStatus() {
    return this.request<Record<string, Record<string, unknown>>>("/writing/providers/status");
  }

  listCopyDocs(workspaceId: string) {
    return this.request<Array<{ id: string; title: string; doc_type: string; body: string; hooks: string[]; hashtags: string[]; generation_mode: string; compliance: Record<string, unknown> }>>(
      `/writing/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  generateCopy(payload: Record<string, unknown>) {
    return this.request<{ id: string; title: string; body: string; hooks: string[]; hashtags: string[]; generation_mode: string; compliance: Record<string, unknown> }>(
      "/writing/generate",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  updateCopyDoc(copyId: string, payload: { title?: string; body?: string; hooks?: string[]; hashtags?: string[] }) {
    return this.request<{ id: string; title: string; doc_type: string; body: string; hooks: string[]; hashtags: string[]; compliance: Record<string, unknown> }>(
      `/writing/${encodeURIComponent(copyId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  async streamCopy(payload: Record<string, unknown>, onEvent: (ev: Record<string, unknown>) => void, signal?: AbortSignal) {
    const res = await fetch(`${this.baseUrl}/writing/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify(payload),
      signal,
    });
    if (!res.ok || !res.body) {
      throw new CreatorEngineApiError(`Stream failed (HTTP ${res.status})`, res.status);
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const parts = buf.split("\n\n");
      buf = parts.pop() || "";
      for (const chunk of parts) {
        const line = chunk.trim();
        if (line.startsWith("data:")) {
          try {
            onEvent(JSON.parse(line.slice(5).trim()));
          } catch {
            // ignore partial SSE event
          }
        }
      }
    }
  }

  // Campaigns
  listCampaigns(workspaceId: string) {
    return this.request<Array<{ id: string; name: string; status: string; channels: string[]; deliverables: Array<{ id: string; channel: string; aspect_ratio: string; scene_id?: string; quality_score: number; quality_passed: boolean; headline: string; caption: string; cta?: string }> }>>(
      `/campaigns/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  createCampaign(payload: Record<string, unknown>) {
    return this.request<{ id: string; name: string; deliverables: Array<Record<string, unknown>> }>("/campaigns/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  exportCampaignZip(campaignId: string, options?: { include_project_media?: boolean; media_asset_ids?: string[] }) {
    const qs = new URLSearchParams();
    if (options?.include_project_media) qs.set("include_project_media", "true");
    if (options?.media_asset_ids) {
      for (const id of options.media_asset_ids) qs.append("media_asset_ids", id);
    }
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return this.request<{ export_id: string; file_name: string; file_size_bytes: number; sha256: string; download_url: string }>(
      `/campaigns/${encodeURIComponent(campaignId)}/export-zip${suffix}`,
      { method: "POST" }
    );
  }

  // Media, Audio & Reviews
  listMedia(workspaceId: string) {
    return this.request<Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; width?: number; height?: number; duration_seconds?: number; status: string; stream_url: string; thumbnail_url: string }>>(
      `/media/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  uploadCreativeAsset(workspaceId: string, file: File, projectId?: string) {
    const fd = new FormData();
    fd.append("workspace_id", workspaceId);
    if (projectId) fd.append("project_id", projectId);
    fd.append("file", file);
    return this.request<{ id: string; file_name: string; mime_type: string }>("/media/assets/upload", {
      method: "POST",
      body: fd,
    });
  }

  uploadVideo(workspaceId: string, file: File, projectId?: string) {
    const fd = new FormData();
    fd.append("workspace_id", workspaceId);
    if (projectId) fd.append("project_id", projectId);
    fd.append("rights_confirmed", "true");
    fd.append("file", file);
    return this.request<{ id: string; file_name: string; mime_type: string }>("/media/upload", {
      method: "POST",
      body: fd,
    });
  }

  deleteMediaAsset(assetId: string, force = false) {
    return this.request<{ status?: string; deleted_id?: string }>(
      `/media/${encodeURIComponent(assetId)}?force=${force ? "true" : "false"}`,
      { method: "DELETE" }
    );
  }

  // Starter Packs (Step 23)
  listStarterPacks() {
    return this.request<
      Array<{
        pack_id: string;
        name: string;
        description: string;
        license: string;
        installed: boolean;
        verified: boolean;
        disk_bytes: number;
        items: Array<{
          item_id: string;
          title: string;
          kind: string;
          mime_type: string;
          file_name: string;
          duration_seconds?: number;
          license: string;
          file_size_bytes?: number;
          sha256?: string;
        }>;
      }>
    >("/stock/packs");
  }

  installStarterPack(packId: string) {
    return this.request<{ pack_id: string; installed: boolean; verified: boolean; disk_bytes: number }>(
      `/stock/packs/${encodeURIComponent(packId)}/install`,
      { method: "POST" }
    );
  }

  verifyStarterPack(packId: string) {
    return this.request<{ pack_id: string; installed: boolean; verified: boolean; errors: string[] }>(
      `/stock/packs/${encodeURIComponent(packId)}/verify`
    );
  }

  removeStarterPack(packId: string) {
    return this.request<{ pack_id: string; installed: boolean; removed: boolean }>(
      `/stock/packs/${encodeURIComponent(packId)}`,
      { method: "DELETE" }
    );
  }

  importStarterPackItem(packId: string, itemId: string, workspaceId: string, projectId?: string) {
    return this.request<{ id: string; file_name: string; mime_type: string }>(
      `/stock/packs/${encodeURIComponent(packId)}/items/${encodeURIComponent(itemId)}/import`,
      { method: "POST", body: JSON.stringify({ workspace_id: workspaceId, project_id: projectId }) }
    );
  }

  processAudioWav(payload: Record<string, unknown>) {
    return this.request<{ export_id: string; file_name: string; download_url: string; duration_seconds: number; sample_rate: number; file_size_bytes: number }>(
      "/audio/process-wav",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  mixAudioWav(payload: {
    workspace_id: string;
    primary_asset_id: string;
    background_asset_id: string;
    primary_volume?: number;
    background_volume?: number;
    save_to_assets?: boolean;
  }) {
    return this.request<{ export_id: string; asset_id?: string | null; file_name: string; download_url: string; duration_seconds: number; sample_rate: number; file_size_bytes: number }>(
      "/audio/mix-wav",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listLocalTtsVoices() {
    return this.request<{ available: boolean; engine: string; voices: Array<{ name: string; culture: string; gender: string }> }>(
      "/audio/tts-local/voices"
    );
  }

  synthesizeLocalTts(payload: {
    workspace_id: string;
    project_id?: string;
    text: string;
    voice_name?: string;
    rate?: number;
    volume?: number;
    output_name?: string;
    save_to_assets?: boolean;
  }) {
    return this.request<{
      export_id: string;
      asset_id?: string | null;
      file_name: string;
      download_url: string;
      voice_name: string;
      duration_seconds: number;
      sample_rate: number;
      file_size_bytes: number;
    }>("/audio/tts-local", { method: "POST", body: JSON.stringify(payload) });
  }

  transcribeAudioMedia(payload: { workspace_id: string; media_asset_id: string; language?: string }) {
    return this.request<{
      media_asset_id: string;
      language: string;
      duration_seconds: number;
      segments: Array<{ start: number; end: number; text: string }>;
      srt: string;
      ass: string;
    }>("/audio/transcribe", { method: "POST", body: JSON.stringify(payload) });
  }

  extractAudioWav(workspaceId: string, assetId: string) {
    return this.request<{ export_id: string; file_name: string; download_url: string; duration_seconds: number; sample_rate: number; file_size_bytes: number }>(
      `/audio/extract-wav?workspace_id=${encodeURIComponent(workspaceId)}&media_asset_id=${encodeURIComponent(assetId)}`,
      { method: "POST" }
    );
  }

  listReviews(workspaceId: string) {
    return this.request<Array<{ id: string; title: string; token_prefix: string; decision?: string; decided_by_name?: string; comments: Array<{ id: string; author_name: string; body: string }> }>>(
      `/reviews/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  createReview(payload: Record<string, unknown>) {
    return this.request<{ id: string; title: string; share_token_once?: string }>("/reviews/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  addReviewComment(reviewId: string, body: string) {
    return this.request(`/reviews/${encodeURIComponent(reviewId)}/comments`, {
      method: "POST",
      body: JSON.stringify({ body }),
    });
  }

  decideReview(reviewId: string, decision: "approved" | "changes_requested") {
    return this.request(`/reviews/${encodeURIComponent(reviewId)}/decide`, {
      method: "POST",
      body: JSON.stringify({ decision }),
    });
  }

  // Day 6: Scene Ops, Workflows, Batch Automation, Audio Waveform & Video Timeline
  duplicateScene(sceneId: string) {
    return this.request<{ id: string; title: string; current_version_no: number; scene: SceneGraphV1 }>(
      `/scenes/${encodeURIComponent(sceneId)}/duplicate`,
      { method: "POST" }
    );
  }

  fixSceneQuality(sceneId: string) {
    return this.request<{ scene: { id: string; scene: SceneGraphV1; current_version_no: number }; before: Record<string, unknown>; after: Record<string, unknown>; fixes_applied: string[] }>(
      `/scenes/${encodeURIComponent(sceneId)}/fix-quality`,
      { method: "POST" }
    );
  }

  applySceneOp(
    sceneId: string,
    payload: {
      op: "group" | "ungroup" | "align" | "add_page" | "update_page" | "delete_page" | "reorder_pages" | "reorder_z" | "boolean_op" | "recolor";
      layer_ids?: string[];
      group_id?: string;
      align_mode?: string;
      direction?: "front" | "back" | "forward" | "backward";
      boolean_mode?: "union" | "subtract" | "intersect" | "exclude";
      page_id?: string;
      page_ids?: string[];
      page_name?: string;
      page_notes?: string;
      page_layers?: Array<Record<string, unknown>>;
      sync_primary?: boolean;
      color_map?: Record<string, string>;
      persist?: boolean;
    }
  ) {
    return this.request<{ scene: { id: string; scene: SceneGraphV1; current_version_no: number }; quality_gate: Record<string, unknown> }>(
      `/scenes/${encodeURIComponent(sceneId)}/ops`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  getAudioWaveform(assetId: string, bins = 120) {
    return this.request<{ media_asset_id: string; duration_seconds: number; sample_rate: number; peaks: number[]; rms: number[]; peak_dbfs: number }>(
      `/audio/waveform/${encodeURIComponent(assetId)}?bins=${bins}`
    );
  }

  composeVideoTimeline(payload: Record<string, unknown>) {
    return this.request<{ export_id: string; file_name: string; download_url: string; duration_seconds: number; width: number; height: number; aspect_ratio: string; container: string; video_codec: string; file_size_bytes: number }>(
      "/media/compose-timeline",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listWorkflows(workspaceId: string) {
    return this.request<Array<{ id: string; campaign_name: string; status: string; quality_score?: number; output_scene_id?: string; zip_export_id?: string; download_url?: string; steps: Array<Record<string, unknown>>; created_at: string }>>(
      `/workflows/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  executeWorkflow(payload: Record<string, unknown>) {
    return this.request<{ id: string; campaign_name: string; status: string; quality_score?: number; output_scene_id?: string; zip_export_id?: string; download_url?: string; steps: Array<Record<string, unknown>> }>(
      "/workflows/execute",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  retryWorkflow(workflowId: string, fromStep?: string) {
    return this.request<{ id: string; status: string; steps: Array<Record<string, unknown>>; download_url?: string }>(
      `/workflows/${encodeURIComponent(workflowId)}/retry`,
      { method: "POST", body: JSON.stringify({ from_step: fromStep, clear_simulated_failure: true }) }
    );
  }

  cancelWorkflow(workflowId: string) {
    return this.request<{ id: string; status: string }>(
      `/workflows/${encodeURIComponent(workflowId)}/cancel`,
      { method: "POST" }
    );
  }

  getWorkflowDagDefinition() {
    return this.request<Array<{ id: string; label: string; depends_on: string[]; description?: string }>>(
      "/workflows/dag-definition"
    );
  }

  listWorkflowRecipes() {
    return this.request<Array<{ recipe_id: string; name: string; description: string; campaign_name: string; offer: string; aspect_ratio: string }>>(
      "/workflows/recipes"
    );
  }

  validateWorkflowDag(payload: { nodes: Array<{ id: string; type: string; label?: string; config?: Record<string, unknown> }>; edges: Array<{ source: string; target: string }> }) {
    return this.request<{ valid: boolean; errors: string[]; topological_order: string[]; node_count: number; edge_count: number }>(
      "/workflows/validate-dag",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  previewBatchCsv(csvText: string, namingPattern = "{batch}_{index}_{slug}_{aspect}") {
    return this.request<{ valid: boolean; total_rows: number; errors: string[]; preview_rows: Array<{ row_index: number; slug: string; aspect_ratio: string; output_name: string }>; concurrency_limit: number; memory_budget_mb: number }>(
      "/batch/preview-csv",
      { method: "POST", body: JSON.stringify({ csv_text: csvText, naming_pattern: namingPattern }) }
    );
  }

  cancelBatchJob(batchId: string) {
    return this.request<{ id: string; status: string }>(
      `/batch/${encodeURIComponent(batchId)}/cancel`,
      { method: "POST" }
    );
  }

  // Developer Platform: Webhooks, Extensions & OpenAPI Coverage (Step 27)
  listWebhooks(workspaceId: string) {
    return this.request<Array<{ id: string; url: string; events: string[]; secret_prefix: string }>>(
      `/developer/webhooks?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  registerWebhook(workspaceId: string, url: string, events?: string[]) {
    return this.request<{ id: string; url: string; secret_prefix: string; signing_secret_once: string }>(
      "/developer/webhooks",
      { method: "POST", body: JSON.stringify({ workspace_id: workspaceId, url, events }) }
    );
  }

  revokeWebhook(hookId: string) {
    return this.request<{ id: string; revoked: boolean }>(
      `/developer/webhooks/${encodeURIComponent(hookId)}`,
      { method: "DELETE" }
    );
  }

  validateExtensionManifest(manifest: Record<string, unknown>) {
    return this.request<{ valid: boolean; errors: string[]; allowed_capabilities: string[] }>(
      "/developer/extensions/validate",
      { method: "POST", body: JSON.stringify(manifest) }
    );
  }

  listBatches(workspaceId: string) {
    return this.request<Array<{ id: string; name: string; status: string; total_items: number; succeeded_items: number; failed_items: number; zip_download_url?: string; items: Array<Record<string, unknown>>; created_at: string }>>(
      `/batch/?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  executeBatch(payload: Record<string, unknown>) {
    return this.request<{ id: string; name: string; status: string; total_items: number; succeeded_items: number; failed_items: number; zip_download_url?: string; items: Array<Record<string, unknown>> }>(
      "/batch/execute",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  retryBatchItem(batchId: string, itemId: string, overrideVars?: Record<string, unknown>) {
    return this.request<{ id: string; status: string; succeeded_items: number; failed_items: number; zip_download_url?: string; items: Array<Record<string, unknown>> }>(
      `/batch/${encodeURIComponent(batchId)}/items/${encodeURIComponent(itemId)}/retry`,
      { method: "POST", body: JSON.stringify({ override_vars: overrideVars }) }
    );
  }

  // RC.2: AI Provider Config & Structured Generators
  configureAiProviders(payload: Record<string, unknown>) {
    return this.request<Record<string, unknown>>("/writing/providers/config", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  testAiProvider(workspaceId: string, provider: string) {
    return this.request<{ provider: string; reachable: boolean; configured: boolean; models: string[]; latency_ms: number; error_class?: string; detail: string }>(
      "/writing/providers/test",
      { method: "POST", body: JSON.stringify({ workspace_id: workspaceId, provider }) }
    );
  }

  generateCreativeBrief(payload: Record<string, unknown>) {
    return this.request<{ campaign_name: string; offer: string; objective: string; audience: string; key_messages: string[]; recommended_channels: string[]; generation_mode: string; ai_generated: boolean; fallback_used: boolean }>(
      "/writing/brief",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  generateBrandVoice(payload: Record<string, unknown>) {
    return this.request<{ voice_tone: string; voice_principles: string[]; sample_tagline: string; suggested_restricted_words: string[]; generation_mode: string; ai_generated: boolean }>(
      "/writing/brand-voice",
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  // RC.2: Image Studio
  listImageAssets(workspaceId: string, projectId?: string) {
    const q = projectId ? `&project_id=${encodeURIComponent(projectId)}` : "";
    return this.request<Array<{ id: string; file_name: string; mime_type: string; width?: number; height?: number; aspect_ratio?: string; file_size_bytes: number; stream_url: string }>>(
      `/images/assets?workspace_id=${encodeURIComponent(workspaceId)}${q}`
    );
  }

  uploadImageAsset(workspaceId: string, file: File, projectId?: string) {
    const fd = new FormData();
    fd.append("workspace_id", workspaceId);
    if (projectId) fd.append("project_id", projectId);
    fd.append("rights_confirmed", "true");
    fd.append("file", file);
    return this.request<{ id: string; file_name: string; mime_type: string; metadata: Record<string, unknown>; stream_url: string }>("/images/upload", {
      method: "POST",
      body: fd,
    });
  }

  getWorkspaceGenome(workspaceId: string) {
    return this.request<Record<string, unknown>>(
      `/intelligence/genome?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  synthesizeWorkspaceGenome(workspaceId: string) {
    return this.request<Record<string, unknown>>(
      `/intelligence/genome/synthesize`,
      { method: "POST", body: JSON.stringify({ workspace_id: workspaceId }) }
    );
  }

  getImageMetadata(assetId: string) {
    return this.request<{ width: number; height: number; channels: number; has_alpha: boolean; aspect_label: string; mean_luminance: number; mean_rgb: number[] }>(
      `/images/${encodeURIComponent(assetId)}/metadata`
    );
  }

  processImageAsset(assetId: string, payload: Record<string, unknown>) {
    return this.request<{ export_id: string; saved_asset_id?: string; format: string; width: number; height: number; file_size_bytes: number; download_url: string; sha256: string }>(
      `/images/${encodeURIComponent(assetId)}/process`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  insertImageToScene(assetId: string, sceneId: string) {
    return this.request<{ scene_id: string; asset_id: string; version_no: number }>(
      `/images/${encodeURIComponent(assetId)}/insert-to-scene/${encodeURIComponent(sceneId)}`,
      { method: "POST" }
    );
  }

  // RC.2: Animation Studio MVP
  listAnimationPresets() {
    return this.request<Array<{ presetId: string; name: string; durationMs: number; tracks: Array<Record<string, unknown>> }>>(
      "/scenes/animations/presets"
    );
  }

  applyAnimationPreset(sceneId: string, presetId: string, durationMs = 2000) {
    return this.request<{ id: string; current_version_no: number; scene: SceneGraphV1 }>(
      `/scenes/${encodeURIComponent(sceneId)}/animate-preset`,
      { method: "POST", body: JSON.stringify({ preset_id: presetId, duration_ms: durationMs }) }
    );
  }

  exportAnimatedScene(sceneId: string, durationMs = 2000, fps = 15) {
    return this.request<{ export_id: string; file_name: string; download_url: string; width: number; height: number; frame_count: number; fps: number; file_size_bytes: number; video_codec: string }>(
      `/scenes/${encodeURIComponent(sceneId)}/animate-export`,
      { method: "POST", body: JSON.stringify({ duration_ms: durationMs, fps, format: "webm" }) }
    );
  }

  // RC.2: Smart Clipping & AI Video Gen Infrastructure
  async inspectVideoScenes(mediaAssetId: string, runTranscription = true) {
    const res = await fetch(`${this.baseUrl}/clipping/inspect-scenes`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify({ media_asset_id: mediaAssetId, run_transcription: runTranscription }),
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as {
      media_asset_id: string;
      file_name: string;
      duration_seconds: number;
      scenes: Array<{ scene_index: number; start_time: number; end_time: number }>;
      transcript_status: string;
      transcript_note: string;
      segments?: Array<{ start: number; end: number; text: string }>;
    };
  }

  async batchExportClips(payload: Record<string, unknown>) {
    const res = await fetch(`${this.baseUrl}/clipping/batch-export`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify(payload),
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { export_id: string; zip_name: string; zip_size_bytes: number; clips_count: number; download_url: string; clips: Array<Record<string, unknown>> };
  }

  async startClippingAnalyze(payload: {
    media_asset_id: string;
    workspace_id?: string;
    language?: string;
    max_clips?: number;
    target_platform?: string;
    min_clip_duration?: number;
    max_clip_duration?: number;
  }) {
    const res = await fetch(`${this.baseUrl}/clipping/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify(payload),
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { job_id: string; status: string; message?: string };
  }

  async getClippingJobStatus(jobId: string) {
    const res = await fetch(`${this.baseUrl}/clipping/status/${encodeURIComponent(jobId)}`, {
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { job_id: string; status: string; progress_percentage: number; current_stage?: string; error_message?: string };
  }

  async getClippingTranscript(mediaAssetId: string) {
    const res = await fetch(`${this.baseUrl}/clipping/transcript/${encodeURIComponent(mediaAssetId)}`, {
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { id: string; language: string; full_text: string; segments: Array<{ id: string; start_time: number; end_time: number; text: string; is_user_edited?: boolean }> };
  }

  async updateTranscriptSegment(segmentId: string, text: string) {
    const res = await fetch(`${this.baseUrl}/clipping/transcript/segments/${encodeURIComponent(segmentId)}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify({ text }),
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { status: string; id: string; text: string };
  }

  async getClipCandidates(mediaAssetId: string) {
    const res = await fetch(`${this.baseUrl}/clipping/candidates/${encodeURIComponent(mediaAssetId)}`, {
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as Array<{
      id: string;
      title: string;
      viral_score: number;
      start_time: number;
      end_time: number;
      duration_seconds: number;
      hook_text?: string;
      topic_summary?: string;
      reasoning?: string;
      suggested_hashtags?: string[];
      status: string;
      has_preview: boolean;
    }>;
  }

  async updateClipCandidate(candidateId: string, payload: { start_time?: number; end_time?: number; title?: string; hook_text?: string; status?: string }) {
    const res = await fetch(`${this.baseUrl}/clipping/candidates/${encodeURIComponent(candidateId)}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify(payload),
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as Record<string, unknown>;
  }

  async approveClipCandidate(candidateId: string) {
    const res = await fetch(`${this.baseUrl}/clipping/candidates/${encodeURIComponent(candidateId)}/approve`, {
      method: "POST",
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { status: string; clip_id: string; candidate_id: string };
  }

  async rejectClipCandidate(candidateId: string) {
    const res = await fetch(`${this.baseUrl}/clipping/candidates/${encodeURIComponent(candidateId)}/reject`, {
      method: "POST",
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    const parsed = await res.json();
    if (!res.ok) throw new CreatorEngineApiError(parsed.detail || `HTTP ${res.status}`, res.status);
    return parsed as { status: string; candidate_id: string };
  }

  getVideoGenStatus() {
    return this.request<{ providers: Array<Record<string, unknown>>; any_ready: boolean; honesty_notice: string }>("/video-gen/providers/status");
  }

  listVideoGenJobs(workspaceId: string) {
    return this.request<Array<Record<string, unknown>>>(`/video-gen/jobs?workspace_id=${encodeURIComponent(workspaceId)}`);
  }

  submitVideoGenJob(payload: Record<string, unknown>) {
    return this.request<Record<string, unknown>>("/video-gen/jobs", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  cancelVideoGenJob(jobId: string, workspaceId: string) {
    return this.request<Record<string, unknown>>(
      `/video-gen/jobs/${encodeURIComponent(jobId)}/cancel?workspace_id=${encodeURIComponent(workspaceId)}`,
      { method: "POST" }
    );
  }

  // RC.2: Creator Analytics & Social Publishing
  getCreatorAnalytics(workspaceId: string, days = 30, projectId?: string) {
    const pq = projectId ? `&project_id=${encodeURIComponent(projectId)}` : "";
    return this.request<{
      summary: Record<string, number>;
      export_formats: Record<string, { count: number; bytes: number }>;
      ai_requests_by_mode: Record<string, number>;
      daily_activity: Array<Record<string, unknown>>;
      failures: Array<{ source: string; error: string }>;
      integrity_note: string;
    }>(`/usage/analytics?workspace_id=${encodeURIComponent(workspaceId)}&days=${days}${pq}`);
  }

  listSocialProviders(workspaceId: string) {
    return this.request<Array<{ platform: string; name: string; oauth_app_configured: boolean; account_connected: boolean; connection_status: string; recommended_aspects: string[]; max_caption_chars: number }>>(
      `/publishing/providers?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  listPublishingPosts(workspaceId: string) {
    return this.request<Array<{ id: string; platform: string; title: string; caption: string; aspect_ratio: string; scheduled_at?: string; status: string; validation: { valid: boolean; warnings: string[]; errors: string[] } }>>(
      `/publishing/posts?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  createPublishingPost(payload: Record<string, unknown>) {
    return this.request<Record<string, unknown>>("/publishing/posts", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  updatePublishingPost(postId: string, payload: Record<string, unknown>) {
    return this.request<Record<string, unknown>>(`/publishing/posts/${encodeURIComponent(postId)}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  }

  deletePublishingPost(postId: string) {
    return this.request<{ deleted_id: string }>(`/publishing/posts/${encodeURIComponent(postId)}`, {
      method: "DELETE",
    });
  }

  publishPostLive(postId: string) {
    return this.request<Record<string, unknown>>(`/publishing/posts/${encodeURIComponent(postId)}/publish`, {
      method: "POST",
    });
  }

  // RC.3: Centralized Creative AI Assistant
  askAssistant(payload: {
    workspace_id: string;
    prompt: string;
    project_id?: string;
    brand_version_id?: string;
    scene_id?: string;
    confirmed?: boolean;
    studio_context?: string;
    use_live_ai?: boolean;
    provider_id?: string;
    messages?: Array<{ role: "user" | "assistant"; content: string }>;
  }) {
    return this.request<{
      intent: string;
      status: string;
      requires_confirmation: boolean;
      summary: string;
      reply?: string;
      studio_context?: string;
      capabilities_used?: string[];
      pending_action?: Record<string, unknown> | null;
      result?: Record<string, unknown>;
      warnings?: string[];
    }>("/writing/assistant", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  // Clean-Room Built-In Stock Media Library
  listStockMedia(kind: "all" | "image" | "svg" | "audio" = "all", query = "") {
    return this.request<
      Array<{
        id: string;
        title: string;
        kind: "image" | "svg" | "audio";
        category: string;
        mime_type: string;
        file_name: string;
        width?: number;
        height?: number;
        duration_seconds?: number;
        aspect_ratio?: string;
        license: string;
        tags: string[];
        preview_url: string;
      }>
    >(`/stock?kind=${encodeURIComponent(kind)}&q=${encodeURIComponent(query)}`);
  }

  getStockPreviewUrl(stockId: string): string {
    return `${this.baseUrl}/stock/${encodeURIComponent(stockId)}/preview`;
  }

  importStockMedia(stockId: string, workspaceId: string, projectId?: string) {
    return this.request<{
      id: string;
      workspace_id: string;
      project_id: string;
      file_name: string;
      mime_type: string;
      file_size_bytes: number;
      status: string;
      stream_url: string;
      stock_license: string;
    }>(`/stock/${encodeURIComponent(stockId)}/import`, {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId, project_id: projectId || undefined }),
    });
  }

  getLibraryLicenseManifest(workspaceId: string) {
    return this.request<Record<string, unknown>>(
      `/library/license-manifest?workspace_id=${encodeURIComponent(workspaceId)}`
    );
  }

  // Curated Offline Google Fonts Library (On-Demand + Preserved Licenses)
  listFonts(params?: { category?: string; script?: string; license?: string; q?: string }) {
    const qs = new URLSearchParams();
    if (params?.category) qs.set("category", params.category);
    if (params?.script) qs.set("script", params.script);
    if (params?.license) qs.set("license", params.license);
    if (params?.q) qs.set("q", params.q);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return this.request<{
      schemaVersion: number;
      sourceRepo: string;
      sourceBranch: string;
      fontCount: number;
      totalCatalogCount: number;
      categories: string[];
      licenses: string[];
      fonts: Array<Record<string, unknown>>;
    }>(`/fonts${suffix}`);
  }

  listInstalledFonts() {
    return this.request<{
      familyCount: number;
      fileCount: number;
      totalBytes: number;
      fonts: Array<Record<string, unknown>>;
    }>("/fonts/installed");
  }

  getFontFileUrl(licenseDir: string, slug: string, filename: string): string {
    return `${this.baseUrl}/fonts/file/${encodeURIComponent(licenseDir)}/${encodeURIComponent(slug)}/${encodeURIComponent(filename)}`;
  }

  getFontLicense(slug: string, licenseDir?: string, licenseFile?: string) {
    const qs = new URLSearchParams();
    if (licenseDir) qs.set("licenseDir", licenseDir);
    if (licenseFile) qs.set("licenseFile", licenseFile);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return this.request<{
      slug: string;
      licenseDir: string;
      licenseFile: string;
      license: string;
      source: string;
      upstreamUrl: string;
      localCached: boolean;
      text: string;
    }>(`/fonts/license/${encodeURIComponent(slug)}${suffix}`);
  }

  downloadFont(payload: Record<string, unknown>) {
    return this.request<{
      entry: Record<string, unknown>;
      downloadedCount: number;
      summary: {
        familyCount: number;
        fileCount: number;
        totalBytes: number;
        fonts: Array<Record<string, unknown>>;
      };
    }>("/fonts/download", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  removeFont(slug: string, filename?: string) {
    const qs = filename ? `?filename=${encodeURIComponent(filename)}` : "";
    return this.request<{
      ok: boolean;
      summary: {
        familyCount: number;
        fileCount: number;
        totalBytes: number;
        fonts: Array<Record<string, unknown>>;
      };
    }>(`/fonts/remove/${encodeURIComponent(slug)}${qs}`, { method: "DELETE" });
  }

  lookupFontFromGitHub(query: string) {
    return this.request<{ ok: boolean; font: Record<string, unknown> }>("/fonts/lookup", {
      method: "POST",
      body: JSON.stringify({ query }),
    });
  }

  exportFontManifest() {
    return this.request<{
      generatedAt: string;
      sourceRepo: string;
      registry: Record<string, unknown>;
      markdown: string;
    }>("/fonts/export-manifest");
  }

  getFontPreferences() {
    return this.request<{
      favorites: string[];
      customFonts: Array<Record<string, unknown>>;
      updatedAt?: string;
    }>("/fonts/preferences");
  }

  saveFontPreferences(prefs: { favorites: string[]; customFonts: Array<Record<string, unknown>> }) {
    return this.request<{ ok: boolean; prefs: Record<string, unknown> }>("/fonts/preferences", {
      method: "PUT",
      body: JSON.stringify(prefs),
    });
  }

  // External Provider Registry & Live Discovery
  listExternalProviders(workspaceId?: string) {
    const qs = workspaceId ? `?workspace_id=${encodeURIComponent(workspaceId)}` : "";
    return this.request<{
      providers: Array<Record<string, unknown>>;
      settings: {
        offline_mode: boolean;
        free_only_mode: boolean;
        ollama_base_url?: string;
        active_ai_provider?: string;
        ai_fallback_order: string[];
        selected_models: Record<string, string>;
        disabled_providers: string[];
      };
    }>(`/providers/${qs}`);
  }

  updateExternalProviderSettings(payload: {
    workspace_id: string;
    offline_mode?: boolean;
    free_only_mode?: boolean;
    ollama_base_url?: string;
    active_ai_provider?: string;
    ai_fallback_order?: string[];
    selected_models?: Record<string, string>;
  }) {
    return this.request<{ settings: Record<string, unknown> }>("/providers/settings", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  saveExternalCredential(providerId: string, workspaceId: string, apiKey: string) {
    return this.request<Record<string, unknown>>(`/providers/${encodeURIComponent(providerId)}/credential`, {
      method: "PUT",
      body: JSON.stringify({ workspace_id: workspaceId, api_key: apiKey }),
    });
  }

  deleteExternalCredential(providerId: string, workspaceId: string) {
    return this.request<Record<string, unknown>>(
      `/providers/${encodeURIComponent(providerId)}/credential?workspace_id=${encodeURIComponent(workspaceId)}`,
      { method: "DELETE" }
    );
  }

  testExternalProvider(providerId: string, workspaceId: string, signal?: AbortSignal) {
    return this.request<Record<string, unknown>>(
      `/providers/${encodeURIComponent(providerId)}/test?workspace_id=${encodeURIComponent(workspaceId)}`,
      { method: "POST", signal }
    );
  }

  discoverProviderModels(providerId: string, workspaceId: string, freeOnly?: boolean, signal?: AbortSignal) {
    const fo = freeOnly === undefined ? "" : `&free_only=${String(freeOnly)}`;
    return this.request<{
      provider_id: string;
      status: string;
      free_only: boolean;
      total_count: number;
      models: Array<{
        id: string;
        name: string;
        is_free: boolean;
        pricing_label: string;
        capabilities?: string[];
        context_length?: number;
        size_mb?: number;
      }>;
      error?: string;
    }>(`/providers/${encodeURIComponent(providerId)}/models?workspace_id=${encodeURIComponent(workspaceId)}${fo}`, { signal });
  }

  generateLiveAI(
    payload: {
      workspace_id: string;
      prompt: string;
      system_prompt?: string;
      provider_id?: string | null;
      model?: string | null;
      temperature?: number;
      max_tokens?: number;
      json_mode?: boolean;
      required_capability?: string | null;
      request_id?: string;
    },
    signal?: AbortSignal
  ) {
    return this.request<{
      request_id?: string;
      provider: string;
      provider_name: string;
      model: string;
      local: boolean;
      capabilities?: string[];
      text: string;
      latency_ms: number;
      retries_used?: number;
      quota?: { label: string; used: string; limit: string; cost: string };
      attempts: Array<{ provider: string; error: string; error_class?: string }>;
    }>("/providers/ai/generate", {
      method: "POST",
      body: JSON.stringify(payload),
      signal,
    });
  }

  cancelProviderRequest(requestId: string) {
    return this.request<{ request_id: string; cancelled: boolean }>(
      `/providers/requests/${encodeURIComponent(requestId)}/cancel`,
      { method: "POST" }
    );
  }

  runProviderDiagnostics(workspaceId: string, providerId?: string, signal?: AbortSignal) {
    const path = providerId
      ? `/providers/${encodeURIComponent(providerId)}/diagnose?workspace_id=${encodeURIComponent(workspaceId)}`
      : `/providers/diagnostics?workspace_id=${encodeURIComponent(workspaceId)}`;
    return this.request<Record<string, unknown>>(path, { method: "POST", signal });
  }

  getProviderUsage(workspaceId?: string) {
    const qs = workspaceId ? `?workspace_id=${encodeURIComponent(workspaceId)}` : "";
    return this.request<{
      providers: Array<Record<string, unknown>>;
      active_requests: string[];
    }>(`/providers/usage${qs}`);
  }

  searchGoogleFontsLive(q = "", limit = 25, workspaceId?: string) {
    const qs = new URLSearchParams({ q, limit: String(limit) });
    if (workspaceId) qs.set("workspace_id", workspaceId);
    return this.request<{
      source: string;
      live_api: boolean;
      reason?: string | null;
      total_count: number;
      items: Array<Record<string, unknown>>;
    }>(`/providers/google-fonts/live?${qs.toString()}`);
  }

  listElevenLabsVoices(workspaceId: string) {
    return this.request<{
      voices: Array<{ voice_id: string; name: string; category?: string; preview_url?: string }>;
      count: number;
    }>(`/providers/elevenlabs/voices?workspace_id=${encodeURIComponent(workspaceId)}`);
  }

  synthesizeElevenLabsTts(payload: {
    workspace_id: string;
    project_id?: string;
    voice_id: string;
    text: string;
    model_id?: string;
  }) {
    return this.request<{
      id: string;
      provider: string;
      model_id: string;
      voice_id: string;
      file_size_bytes: number;
      latency_ms: number;
      stream_url: string;
    }>("/providers/elevenlabs/tts", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  searchExternalAssets(params: {
    q: string;
    asset_type?: string;
    source?: string;
    commercial_only?: boolean;
    page?: number;
    page_size?: number;
    workspace_id?: string;
  }) {
    const qs = new URLSearchParams({
      q: params.q || "studio",
      asset_type: params.asset_type || "all",
      source: params.source || "all",
      commercial_only: String(params.commercial_only ?? true),
      page: String(params.page || 1),
      page_size: String(params.page_size || 12),
    });
    if (params.workspace_id) qs.set("workspace_id", params.workspace_id);
    return this.request<{
      query: string;
      offline_mode: boolean;
      results: Array<Record<string, unknown>>;
      source_status: Record<string, { status: string; count: number; message: string; cached?: boolean }>;
    }>(`/assets/external/search?${qs.toString()}`);
  }

  trackUnsplashDownload(workspaceId: string, downloadLocation: string) {
    return this.request<{ tracked: boolean; status_code: number; url?: string }>("/assets/external/unsplash/download", {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId, download_location: downloadLocation }),
    });
  }

  importExternalAsset(workspaceId: string, asset: Record<string, unknown>, projectId?: string) {
    return this.request<{
      id: string;
      file_name: string;
      mime_type: string;
      file_size_bytes: number;
      stream_url: string;
      source?: string;
      license?: string;
      attribution_text?: string;
    }>("/assets/external/import", {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId, project_id: projectId || undefined, asset }),
    });
  }

  getSdkMetadata(brand?: Partial<BrandConfigContract>): { sdkVersion: string; productName: string } {
    return {
      sdkVersion: "1.0.0",
      productName: brand?.productName || "Creator Engine",
    };
  }
}
