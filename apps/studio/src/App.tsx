import React, { useEffect, useMemo, useState } from "react";
import { DEFAULT_WHITE_LABEL_CONFIG } from "@creator-engine/shared-contracts";
import { SCENE_ENGINE_SCHEMA_VERSION } from "@creator-engine/scene-engine";
import { BRAND_ENGINE_SCHEMA_VERSION, type BrandDNAV1 } from "@creator-engine/brand-engine";
import { CreatorEngineClient } from "@creator-engine/sdk";
import { DesignCanvasStudio } from "./components/DesignCanvasStudio";
import {
  AssetsAudioVideoPanel,
  BrandStudioPanel,
  CampaignFactoryPanel,
  ReviewApprovalPanel,
  WritingStudioPanel,
} from "./components/ProductionPanels";

type StudioTab = "overview" | "brands" | "design" | "campaigns" | "writing" | "assets" | "reviews";

const API_BASE =
  (typeof import.meta !== "undefined" && import.meta.env && import.meta.env.VITE_API_URL) ||
  "http://127.0.0.1:8000/api/v1";

const TOKEN_STORAGE_KEY = "ce_studio_access_token";

export function App(): React.ReactElement {
  const client = useMemo(() => new CreatorEngineClient({ baseUrl: API_BASE }), []);
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [token, setToken] = useState<string>(() => localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [userEmail, setUserEmail] = useState("");

  const [tab, setTab] = useState<StudioTab>("overview");
  const [notice, setNotice] = useState<{ msg: string; isError: boolean } | null>(null);

  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  const [aiStatus, setAiStatus] = useState<Record<string, Record<string, unknown>> | null>(null);
  const [workspaces, setWorkspaces] = useState<Array<{ id: string; name: string; role: string; plan_tier: string }>>([]);
  const [activeWorkspaceId, setActiveWorkspaceId] = useState("");
  const [projects, setProjects] = useState<Array<{ id: string; title: string; project_type: string; status: string }>>([]);
  const [activeProjectId, setActiveProjectId] = useState("");
  const [newProjectTitle, setNewProjectTitle] = useState("");

  const [brands, setBrands] = useState<Array<{ id: string; brand_kit_id: string; brand_name: string; version_no: number; contrast_ratio: number; dna: BrandDNAV1 }>>([]);
  const [activeBrandId, setActiveBrandId] = useState("");
  const [assets, setAssets] = useState<Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; status: string }>>([]);
  const [targetSceneId, setTargetSceneId] = useState<string>("");

  const notify = (msg: string, isError = false) => {
    setNotice({ msg, isError });
  };

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    client.setAccessToken(token || undefined);
    client
      .getHealth()
      .then((h) => setHealth(h))
      .catch(() => setHealth(null));
  }, [token]);

  const hydrateWorkspaceData = async (wsId: string) => {
    if (!wsId) return;
    const [pRes, bRes, aRes, aiRes] = await Promise.all([
      client.listProjects(wsId),
      client.listBrands(wsId),
      client.listMedia(wsId),
      client.getAiProviderStatus(),
    ]);
    setProjects(pRes.data || []);
    setBrands(bRes.data || []);
    setAssets(aRes.data || []);
    setAiStatus(aiRes.data || null);
    if (!activeProjectId && pRes.data?.length) setActiveProjectId(pRes.data[0].id);
    if (!activeBrandId && bRes.data?.length) setActiveBrandId(bRes.data[0].id);
  };

  useEffect(() => {
    if (!token) return;
    client.setAccessToken(token);
    client
      .me()
      .then(async (u) => {
        setUserEmail(u.data.email);
        const wsRes = await client.listWorkspaces();
        const wsList = wsRes.data || [];
        setWorkspaces(wsList);
        if (wsList.length > 0) {
          setActiveWorkspaceId(wsList[0].id);
          await hydrateWorkspaceData(wsList[0].id);
        }
      })
      .catch(() => {
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        setToken("");
      });
  }, [token]);

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res =
        authMode === "register"
          ? await client.register(email, password, fullName)
          : await client.login(email, password);
      const tok = res.data.access_token;
      localStorage.setItem(TOKEN_STORAGE_KEY, tok);
      client.setAccessToken(tok);
      setToken(tok);
      notify(`Authenticated as ${res.data.email}.`);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleLogout = async () => {
    try {
      await client.logout();
    } catch {
      // ignore if token already expired
    }
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    client.setAccessToken(undefined);
    setToken("");
    setUserEmail("");
    setWorkspaces([]);
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeWorkspaceId || !newProjectTitle.trim()) return;
    try {
      const res = await client.createProject(activeWorkspaceId, newProjectTitle.trim());
      setNewProjectTitle("");
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveProjectId(res.data.id);
      notify(`Project "${res.data.title}" persisted.`);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const activeBrandDna = brands.find((b) => b.id === activeBrandId)?.dna;

  if (!token) {
    return (
      <main style={{ maxWidth: 460, margin: "64px auto", padding: 20 }}>
        <div className="ce-card" style={{ display: "grid", gap: 14 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h1 style={{ margin: 0, fontSize: 20 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</h1>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </button>
          </div>
          <p style={{ margin: 0, fontSize: 13, color: "var(--ce-muted)" }}>
            Sign in with your Argon2id workspace credentials to unlock real BrandDNA, SceneGraph, Campaign Factory & Media pipelines.
          </p>
          {notice && <div className={notice.isError ? "ce-banner-err" : "ce-banner-ok"}>{notice.msg}</div>}
          <div style={{ display: "flex", gap: 8 }}>
            <button type="button" className={`ce-btn ${authMode === "login" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("login")}>
              Sign In
            </button>
            <button type="button" className={`ce-btn ${authMode === "register" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("register")}>
              Register
            </button>
          </div>
          <form onSubmit={handleAuthSubmit} style={{ display: "grid", gap: 10 }}>
            {authMode === "register" && (
              <div>
                <label className="ce-label">Full Name</label>
                <input className="ce-input" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
              </div>
            )}
            <div>
              <label className="ce-label">Email</label>
              <input className="ce-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div>
              <label className="ce-label">Password (min 8 chars)</label>
              <input className="ce-input" type="password" minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <button className="ce-btn ce-btn-primary" type="submit">
              {authMode === "login" ? "Sign In" : "Create Account"}
            </button>
          </form>
        </div>
      </main>
    );
  }

  return (
    <div className="ce-shell">
      <aside className="ce-sidebar">
        <div>
          <strong style={{ fontSize: 16 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</strong>
          <div style={{ fontSize: 11, color: "var(--ce-muted)", marginTop: 2 }}>
            SceneGraph {SCENE_ENGINE_SCHEMA_VERSION} · BrandDNA {BRAND_ENGINE_SCHEMA_VERSION}
          </div>
        </div>

        <nav style={{ display: "grid", gap: 4 }}>
          {(
            [
              ["overview", "Workspace Overview"],
              ["brands", "BrandDNA Studio"],
              ["design", "Design Studio"],
              ["campaigns", "Campaign Factory"],
              ["writing", "Writing Studio"],
              ["assets", "Assets & Audio Studio"],
              ["reviews", "Review & Approvals"],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={`ce-nav-btn ${tab === id ? "active" : ""}`}
              onClick={() => setTab(id)}
            >
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div style={{ marginTop: "auto", fontSize: 11, color: "var(--ce-muted)", borderTop: "1px solid var(--ce-border)", paddingTop: 12 }}>
          <div>Account: {userEmail}</div>
          <div style={{ marginTop: 6 }}>API Status: {health ? String(health.status) : "offline"}</div>
        </div>
      </aside>

      <div className="ce-main">
        <header className="ce-topbar">
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
            <select
              className="ce-select"
              style={{ width: 180 }}
              aria-label="Active Workspace"
              value={activeWorkspaceId}
              onChange={(e) => {
                setActiveWorkspaceId(e.target.value);
                hydrateWorkspaceData(e.target.value);
              }}
            >
              {workspaces.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name} ({w.role})
                </option>
              ))}
            </select>

            <select
              className="ce-select"
              style={{ width: 180 }}
              aria-label="Active Project"
              value={activeProjectId}
              onChange={(e) => setActiveProjectId(e.target.value)}
            >
              <option value="">-- Workspace Scope --</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </div>

          <div style={{ display: "flex", gap: 8 }}>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Theme" : "Dark Theme"}
            </button>
            <button type="button" className="ce-btn" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </header>

        <main className="ce-content">
          {notice && <div className={notice.isError ? "ce-banner-err" : "ce-banner-ok"}>{notice.msg}</div>}

          {tab === "overview" && (
            <div style={{ display: "grid", gap: 16 }}>
              <div className="ce-grid-3">
                <div className="ce-card">
                  <div className="ce-label">Persisted Projects</div>
                  <strong style={{ fontSize: 24 }}>{projects.length}</strong>
                </div>
                <div className="ce-card">
                  <div className="ce-label">BrandDNA Profiles</div>
                  <strong style={{ fontSize: 24 }}>{brands.length}</strong>
                </div>
                <div className="ce-card">
                  <div className="ce-label">Verified Media Assets</div>
                  <strong style={{ fontSize: 24 }}>{assets.length}</strong>
                </div>
              </div>

              <div className="ce-grid-2">
                <form className="ce-card" onSubmit={handleCreateProject} style={{ display: "grid", gap: 10 }}>
                  <h2 style={{ margin: 0, fontSize: 16 }}>Create Persistent Creative Project</h2>
                  <input
                    className="ce-input"
                    placeholder="New project title (e.g. Q2 Product Launch)"
                    value={newProjectTitle}
                    onChange={(e) => setNewProjectTitle(e.target.value)}
                    required
                  />
                  <button className="ce-btn ce-btn-primary" type="submit">
                    + Create Project
                  </button>
                </form>

                <div className="ce-card" style={{ display: "grid", gap: 8 }}>
                  <h2 style={{ margin: 0, fontSize: 16 }}>AI & Media Runtime Transparency</h2>
                  <div style={{ fontSize: 12 }}>
                    Deterministic Engine: <span className="ce-badge ce-badge-ok">Active (PKR 0)</span>
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Ollama Local:{" "}
                    <span className={`ce-badge ${aiStatus?.ollama_local?.available ? "ce-badge-ok" : "ce-badge-warn"}`}>
                      {aiStatus?.ollama_local?.available ? "Online" : "Offline / Not Pulled"}
                    </span>
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Media Runtime:{" "}
                    <span className="ce-badge">
                      {String((health?.media_runtime as Record<string, unknown> | undefined)?.license_posture || "checking")}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {tab === "brands" && (
            <BrandStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              brands={brands}
              activeBrandId={activeBrandId}
              onSelectBrand={setActiveBrandId}
              onRefreshBrands={() => hydrateWorkspaceData(activeWorkspaceId)}
              onNotify={notify}
            />
          )}

          {tab === "design" && (
            <DesignCanvasStudio
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              activeBrandDna={activeBrandDna}
              initialSceneId={targetSceneId}
              assets={assets}
              onNotify={notify}
            />
          )}

          {tab === "campaigns" && (
            <CampaignFactoryPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                setTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "writing" && (
            <WritingStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onNotify={notify}
            />
          )}

          {tab === "assets" && (
            <AssetsAudioVideoPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              assets={assets}
              onRefreshAssets={() => hydrateWorkspaceData(activeWorkspaceId)}
              onNotify={notify}
            />
          )}

          {tab === "reviews" && (
            <ReviewApprovalPanel client={client} workspaceId={activeWorkspaceId} onNotify={notify} />
          )}
        </main>
      </div>
    </div>
  );
}
