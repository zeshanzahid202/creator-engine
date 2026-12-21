/**
 * Creator Engine — Electron Main Process (`apps/desktop/src/main.cjs`)
 * Security Posture:
 * - contextIsolation: true, nodeIntegration: false, sandbox: true
 * - Isolated userData SQLite DB + storage paths (never modifies protected repository DBs)
 * - Auto-managed FastAPI sidecar lifecycle with clean shutdown
 */

const { app, BrowserWindow, Menu, dialog, ipcMain } = require("electron");
const crypto = require("crypto");
const fs = require("fs");
const http = require("http");
const net = require("net");
const path = require("path");
const { spawn, execFileSync } = require("child_process");

const isDev = !app.isPackaged;
if (process.env.CREATOR_DESKTOP_USER_DATA) {
  app.setPath("userData", process.env.CREATOR_DESKTOP_USER_DATA);
}
const REPO_ROOT = isDev ? path.resolve(__dirname, "..", "..", "..") : path.join(process.resourcesPath, "backend");

let mainWindow = null;
let splashWindow = null;
let apiProcess = null;
let apiPort = 8000;
let exportDirectory = "";

function getOrCreateSecretKey(userDir) {
  const keyFile = path.join(userDir, "desktop-secret.key");
  if (fs.existsSync(keyFile)) {
    const existing = fs.readFileSync(keyFile, "utf8").trim();
    if (existing.length >= 32) return existing;
  }
  const generated = crypto.randomBytes(48).toString("base64url");
  fs.mkdirSync(userDir, { recursive: true });
  fs.writeFileSync(keyFile, generated, "utf8");
  return generated;
}

function findFreePort(preferred = 18080) {
  return new Promise((resolve) => {
    const srv = net.createServer();
    srv.unref();
    srv.on("error", () => {
      const srv2 = net.createServer();
      srv2.listen(0, "127.0.0.1", () => {
        const port = srv2.address().port;
        srv2.close(() => resolve(port));
      });
    });
    srv.listen(preferred, "127.0.0.1", () => {
      const port = srv.address().port;
      srv.close(() => resolve(port));
    });
  });
}

function waitForHealth(port, timeoutMs = 60000) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    const check = () => {
      const req = http.get(`http://127.0.0.1:${port}/api/v1/health`, (res) => {
        res.resume();
        if (res.statusCode === 200) {
          resolve(true);
        } else if (Date.now() - start > timeoutMs) {
          reject(new Error(`API returned status ${res.statusCode}`));
        } else {
          setTimeout(check, 350);
        }
      });
      req.on("error", () => {
        if (Date.now() - start > timeoutMs) {
          reject(new Error("Timed out waiting for local FastAPI engine."));
        } else {
          setTimeout(check, 350);
        }
      });
    };
    check();
  });
}

async function startBackendSidecar() {
  if (process.env.CREATOR_DESKTOP_EXTERNAL_API_PORT) {
    apiPort = Number(process.env.CREATOR_DESKTOP_EXTERNAL_API_PORT);
    await waitForHealth(apiPort, 8000);
    return;
  }

  apiPort = await findFreePort(18080);
  const dataRoot = path.join(app.getPath("userData"), "workspace_runtime");
  const storageRoot = path.join(dataRoot, "storage");
  for (const sub of ["uploads", "previews", "exports", "temporary"]) {
    fs.mkdirSync(path.join(storageRoot, sub), { recursive: true });
  }
  exportDirectory = path.join(storageRoot, "exports");

  const secretKey = getOrCreateSecretKey(dataRoot);
  const apiDir = path.join(REPO_ROOT, "apps", "api");
  const pythonPath = [REPO_ROOT, apiDir].join(path.delimiter);
  const pythonExe = process.env.CREATOR_PYTHON_PATH || "python";

  const env = {
    ...process.env,
    APP_ENV: "desktop",
    SECRET_KEY: secretKey,
    BRAND_STUDIO_SECRET: secretKey,
    DATABASE_URL: `sqlite+aiosqlite:///${path.join(dataRoot, "creator_desktop.db").replace(/\\/g, "/")}`,
    MEDIA_STORAGE_ROOT: storageRoot,
    STORAGE_UPLOADS: path.join(storageRoot, "uploads"),
    STORAGE_PREVIEWS: path.join(storageRoot, "previews"),
    STORAGE_EXPORTS: path.join(storageRoot, "exports"),
    STORAGE_TEMPORARY: path.join(storageRoot, "temporary"),
    ALLOWED_ORIGINS: "http://127.0.0.1:3002,http://localhost:3002,null,file://",
    PYTHONPATH: pythonPath,
  };

  apiProcess = spawn(
    pythonExe,
    ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", String(apiPort)],
    { cwd: REPO_ROOT, env, windowsHide: true, stdio: "pipe" }
  );

  apiProcess.on("exit", (code) => {
    if (code !== 0 && code !== null) {
      console.error(`[CreatorEngineSidecar] exited with code ${code}`);
    }
  });

  await waitForHealth(apiPort, 28000);
}

function buildNativeMenu() {
  const sendAction = (action) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("desktop:menu-action", action);
    }
  };

  const template = [
    {
      label: "File",
      submenu: [
        { label: "New Project", accelerator: "CmdOrCtrl+N", click: () => sendAction("new-project") },
        { label: "Open .ceproj...", accelerator: "CmdOrCtrl+O", click: () => sendAction("open-project") },
        { label: "Save Project Snapshot", accelerator: "CmdOrCtrl+S", click: () => sendAction("save-project") },
        { label: "Save Project As...", accelerator: "CmdOrCtrl+Shift+S", click: () => sendAction("save-project-as") },
        { type: "separator" },
        { label: "Select Export Folder...", click: () => sendAction("select-export-folder") },
        { type: "separator" },
        { role: "quit" },
      ],
    },
    {
      label: "Edit",
      submenu: [{ role: "undo" }, { role: "redo" }, { type: "separator" }, { role: "cut" }, { role: "copy" }, { role: "paste" }],
    },
    {
      label: "View",
      submenu: [
        { label: "Command Palette", accelerator: "CmdOrCtrl+K", click: () => sendAction("command-palette") },
        { label: "Keyboard Shortcuts", accelerator: "CmdOrCtrl+/", click: () => sendAction("open-shortcuts") },
        { label: "Settings & Offline Posture", click: () => sendAction("open-settings") },
        { type: "separator" },
        { label: "Toggle Light / Dark Theme", click: () => sendAction("toggle-theme") },
        { role: "togglefullscreen", accelerator: "F11" },
        { role: "reload" },
      ],
    },
    {
      label: "Studio",
      submenu: [
        { label: "Project Launcher", click: () => sendAction("tab:overview") },
        { type: "separator" },
        { label: "1. Design Studio", click: () => sendAction("tab:design") },
        { label: "2. Image Studio", click: () => sendAction("tab:images") },
        { label: "3. Video Studio", click: () => sendAction("tab:video") },
        { label: "4. AI Video Studio", click: () => sendAction("tab:video-gen") },
        { label: "5. Audio Studio", click: () => sendAction("tab:audio") },
        { label: "6. Writing Studio", click: () => sendAction("tab:writing") },
        { label: "7. Animation Studio", click: () => sendAction("tab:animation") },
        { type: "separator" },
        { label: "8. BrandDNA Studio", click: () => sendAction("tab:brands") },
        { label: "9. Campaign Factory", click: () => sendAction("tab:campaigns") },
        { label: "10. Asset Library", click: () => sendAction("tab:assets") },
        { label: "11. Clipping Studio", click: () => sendAction("tab:clipping") },
        { label: "12. Publishing Studio", click: () => sendAction("tab:publishing") },
        { label: "13. Analytics Studio", click: () => sendAction("tab:analytics") },
        { label: "14. Automation Studio", click: () => sendAction("tab:workflows") },
        { label: "15. Review & Collaboration Studio", click: () => sendAction("tab:reviews") },
        { type: "separator" },
        { label: "AI Assistant", click: () => sendAction("toggle-assistant") },
      ],
    },
    {
      label: "Help",
      submenu: [
        {
          label: "About Creator Engine",
          click: () => {
            dialog.showMessageBox(mainWindow, {
              type: "info",
              title: "About Creator Engine Desktop",
              message: "Creator Engine v1.1.0-RC.3",
              detail: `Local Sidecar API: http://127.0.0.1:${apiPort}\nClean-Room Architecture · MIT/BSD OSS Notices Preserved`,
            });
          },
        },
      ],
    },
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

function registerIpcHandlers() {
  ipcMain.handle("desktop:get-info", async () => ({
    version: app.getVersion(),
    apiBaseUrl: `http://127.0.0.1:${apiPort}/api/v1`,
    exportDirectory,
    platform: process.platform,
    isPackaged: app.isPackaged,
  }));

  function recordRecentProject(filePath, title) {
    try {
      const recFile = path.join(app.getPath("userData"), "workspace_runtime", "recent_projects.json");
      fs.mkdirSync(path.dirname(recFile), { recursive: true });
      const existing = fs.existsSync(recFile) ? JSON.parse(fs.readFileSync(recFile, "utf8")) : [];
      const cleaned = Array.isArray(existing) ? existing.filter((x) => x && x.filePath !== filePath) : [];
      const entry = {
        filePath,
        title: title || path.basename(filePath, path.extname(filePath)),
        updatedAt: new Date().toISOString(),
      };
      const updated = [entry, ...cleaned].slice(0, 10);
      fs.writeFileSync(recFile, JSON.stringify(updated, null, 2), "utf8");
    } catch {}
  }

  ipcMain.handle("desktop:open-project", async () => {
    const res = await dialog.showOpenDialog(mainWindow, {
      title: "Open Creator Engine Project (.ceproj / .json)",
      properties: ["openFile"],
      filters: [{ name: "Creator Engine Project", extensions: ["ceproj", "json"] }],
    });
    if (res.canceled || res.filePaths.length === 0) return { canceled: true };
    const raw = fs.readFileSync(res.filePaths[0], "utf8");
    const parsed = JSON.parse(raw);
    recordRecentProject(res.filePaths[0], parsed.projectTitle || parsed.activeProjectId || path.basename(res.filePaths[0]));
    return { canceled: false, filePath: res.filePaths[0], data: parsed };
  });

  ipcMain.handle("desktop:save-project-as", async (_evt, payload) => {
    if (!payload || typeof payload !== "object") throw new Error("Invalid project payload");
    const res = await dialog.showSaveDialog(mainWindow, {
      title: "Save Creator Engine Project Snapshot",
      defaultPath: path.join(exportDirectory || app.getPath("documents"), "creator_project.ceproj"),
      filters: [{ name: "Creator Engine Project", extensions: ["ceproj", "json"] }],
    });
    if (res.canceled || !res.filePath) return { canceled: true };
    fs.writeFileSync(res.filePath, JSON.stringify(payload, null, 2), "utf8");
    recordRecentProject(res.filePath, payload.projectTitle || payload.activeProjectId || path.basename(res.filePath));
    return { canceled: false, filePath: res.filePath };
  });

  ipcMain.handle("desktop:get-recent-projects", async () => {
    const recFile = path.join(app.getPath("userData"), "workspace_runtime", "recent_projects.json");
    if (!fs.existsSync(recFile)) return [];
    const list = JSON.parse(fs.readFileSync(recFile, "utf8"));
    return Array.isArray(list) ? list.filter((item) => item && typeof item.filePath === "string" && fs.existsSync(item.filePath)) : [];
  });

  ipcMain.handle("desktop:open-recent-project", async (_evt, filePath) => {
    if (typeof filePath !== "string" || !fs.existsSync(filePath)) {
      return { canceled: true };
    }
    const recFile = path.join(app.getPath("userData"), "workspace_runtime", "recent_projects.json");
    const list = fs.existsSync(recFile) ? JSON.parse(fs.readFileSync(recFile, "utf8")) : [];
    const allowed = Array.isArray(list) && list.some((item) => item && item.filePath === filePath);
    if (!allowed) throw new Error("Path is not in verified recent projects history.");
    const parsed = JSON.parse(fs.readFileSync(filePath, "utf8"));
    recordRecentProject(filePath, parsed.projectTitle || parsed.activeProjectId || path.basename(filePath));
    return { canceled: false, filePath, data: parsed };
  });

  ipcMain.handle("desktop:window-action", async (_evt, action) => {
    if (!mainWindow) return { isMaximized: false };
    if (action === "minimize") mainWindow.minimize();
    else if (action === "maximize") {
      if (mainWindow.isMaximized()) mainWindow.unmaximize();
      else mainWindow.maximize();
    } else if (action === "close") {
      mainWindow.close();
    }
    return { isMaximized: mainWindow.isMaximized() };
  });

  ipcMain.handle("desktop:select-export-folder", async () => {
    const res = await dialog.showOpenDialog(mainWindow, {
      title: "Select Default Export Directory",
      properties: ["openDirectory", "createDirectory"],
    });
    if (res.canceled || res.filePaths.length === 0) return { canceled: true };
    exportDirectory = res.filePaths[0];
    return { canceled: false, exportDirectory };
  });

  ipcMain.handle("desktop:select-asset-files", async () => {
    const res = await dialog.showOpenDialog(mainWindow, {
      title: "Import Local Media Assets",
      properties: ["openFile", "multiSelections"],
      filters: [{ name: "Creative Media", extensions: ["png", "jpg", "jpeg", "webp", "wav", "mp3", "ogg", "webm", "mp4"] }],
    });
    return { canceled: res.canceled, filePaths: res.filePaths };
  });

  ipcMain.handle("desktop:write-recovery", async (_evt, payload) => {
    const recPath = path.join(app.getPath("userData"), "workspace_runtime", "recovery_snapshot.json");
    fs.mkdirSync(path.dirname(recPath), { recursive: true });
    fs.writeFileSync(recPath, JSON.stringify({ savedAt: new Date().toISOString(), ...payload }, null, 2), "utf8");
    return { ok: true, recPath };
  });

  ipcMain.handle("desktop:read-recovery", async () => {
    const recPath = path.join(app.getPath("userData"), "workspace_runtime", "recovery_snapshot.json");
    if (!fs.existsSync(recPath)) return null;
    return JSON.parse(fs.readFileSync(recPath, "utf8"));
  });

  ipcMain.handle("desktop:toggle-fullscreen", async () => {
    if (!mainWindow) return false;
    const next = !mainWindow.isFullScreen();
    mainWindow.setFullScreen(next);
    return next;
  });
}

async function createWindows() {
  const iconPath = path.join(__dirname, "..", "assets", "icon.png");
  splashWindow = new BrowserWindow({
    width: 440,
    height: 300,
    frame: false,
    transparent: false,
    resizable: false,
    alwaysOnTop: true,
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    backgroundColor: "#111110",
  });
  await splashWindow.loadFile(path.join(__dirname, "splash.html"));

  try {
    await startBackendSidecar();
  } catch (err) {
    if (splashWindow && !splashWindow.isDestroyed()) splashWindow.close();
    console.error("[CreatorEngineDesktopStartupError]", err);
    if (process.env.CREATOR_DESKTOP_SMOKE_EXIT !== "1") {
      dialog.showErrorBox("Creator Engine Startup Error", String(err.message || err));
    }
    app.exit(1);
    return;
  }

  registerIpcHandlers();
  buildNativeMenu();

  mainWindow = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1024,
    minHeight: 700,
    show: false,
    title: "Creator Engine",
    backgroundColor: "#111110",
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      preload: path.join(__dirname, "preload.cjs"),
    },
  });

  const studioIndex = isDev
    ? path.join(REPO_ROOT, "apps", "studio", "dist", "index.html")
    : path.join(process.resourcesPath, "studio-dist", "index.html");

  const apiParam = encodeURIComponent(`http://127.0.0.1:${apiPort}/api/v1`);
  await mainWindow.loadFile(studioIndex, { search: `apiBase=${apiParam}` });

  mainWindow.once("ready-to-show", () => {
    if (splashWindow && !splashWindow.isDestroyed()) splashWindow.close();
    mainWindow.show();
    if (process.env.CREATOR_DESKTOP_SMOKE_EXIT === "1") {
      setTimeout(() => app.quit(), 1500);
    }
  });
}

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on("second-instance", () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(createWindows);

  function stopBackendSidecar() {
    if (!apiProcess) return;
    const pid = apiProcess.pid;
    try {
      if (!apiProcess.killed) apiProcess.kill();
    } catch {}
    if (process.platform === "win32" && pid) {
      try {
        execFileSync("taskkill", ["/PID", String(pid), "/T", "/F"], { stdio: "ignore", windowsHide: true });
      } catch {}
    }
    apiProcess = null;
  }

  app.on("before-quit", stopBackendSidecar);
  app.on("will-quit", stopBackendSidecar);

  app.on("window-all-closed", () => {
    if (process.platform !== "darwin") app.quit();
  });
}
