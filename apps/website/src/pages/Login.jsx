import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, Settings, ShieldCheck } from "lucide-react";

const API_BASE = "http://127.0.0.1:8000/api/v1";
const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

function AuthAccountCard({ initialMode }) {
  const [mode, setMode] = useState(initialMode);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [account, setAccount] = useState(null);
  const [offlinePref, setOfflinePref] = useState(() => localStorage.getItem("ce_web_offline_pref") === "true");

  useEffect(() => {
    const saved = localStorage.getItem("ce_studio_access_token");
    if (!saved) return;
    fetch(`${API_BASE}/auth/me`, { headers: { Authorization: `Bearer ${saved}` } })
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => {
        if (json?.data?.email) setAccount(json.data);
      })
      .catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setStatusMsg("");
    try {
      const endpoint = mode === "register" ? "/auth/register" : "/auth/login";
      const body = mode === "register" ? { email, password, full_name: fullName } : { email, password };
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const parsed = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(parsed.detail || `Authentication failed (HTTP ${res.status})`);
      if (parsed?.data?.access_token) {
        localStorage.setItem("ce_studio_access_token", parsed.data.access_token);
        setAccount({ email: parsed.data.email, full_name: fullName || parsed.data.email });
        setStatusMsg("Authenticated cleanly. You can now launch the local Studio session.");
      }
    } catch (err) {
      setErrorMsg(err.message || "Unable to reach local FastAPI authentication server on 127.0.0.1:8000.");
    }
  };

  return (
    <div className="py-16 max-w-md mx-auto px-4 space-y-6">
      <div className="text-center space-y-2">
        <div className="w-10 h-10 rounded-xl bg-pearl-accent text-white font-serif font-bold text-xl flex items-center justify-center mx-auto">
          A
        </div>
        <h1 className="font-serif text-3xl font-bold text-pearl-text dark:text-white">
          {account ? "Workspace Account & Settings" : mode === "register" ? "Create Workspace Account" : "Sign In to Creator Engine"}
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted">
          Argon2id-secured authentication against your local FastAPI backend (<code className="font-mono">127.0.0.1:8000</code>).
        </p>
      </div>

      {account ? (
        <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-xl space-y-4">
          <div className="flex items-center gap-2 text-pearl-sienna dark:text-obsidian-sand text-xs font-mono">
            <CheckCircle2 className="w-4 h-4" /> Signed in as {account.email}
          </div>

          <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 font-semibold"><Settings className="w-3.5 h-3.5" /> Prefer Offline Studio Launch</span>
              <button
                type="button"
                onClick={() => {
                  const next = !offlinePref;
                  setOfflinePref(next);
                  localStorage.setItem("ce_web_offline_pref", String(next));
                }}
                className={`px-2.5 py-1 rounded font-mono ${offlinePref ? "bg-pearl-accent text-white" : "border border-pearl-border dark:border-obsidian-border"}`}
              >
                {offlinePref ? "ON" : "OFF"}
              </button>
            </div>
            <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted">
              Full provider API vault, desktop recovery &amp; reduced-motion settings are also configurable inside Studio Settings.
            </p>
          </div>

          <a
            href={STUDIO_WEB_URL}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white"
          >
            <span>Open Studio Workspace</span>
            <ArrowRight className="w-4 h-4" />
          </a>

          <button
            type="button"
            onClick={() => {
              localStorage.removeItem("ce_studio_access_token");
              setAccount(null);
            }}
            className="w-full px-4 py-2 rounded-lg text-xs font-semibold border border-pearl-border dark:border-obsidian-border"
          >
            Sign Out Session
          </button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-xl space-y-4">
          {errorMsg && <div className="p-3 rounded-lg text-xs border border-red-500/40 bg-red-500/10">{errorMsg}</div>}
          {statusMsg && <div className="p-3 rounded-lg text-xs border border-obsidian-sienna/45 bg-obsidian-sienna/12">{statusMsg}</div>}

          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium mb-1">Full Name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Atelier Director"
                className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
              />
            </div>
          )}

          <div>
            <label className="block text-xs font-medium mb-1">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="operator@studio.local"
              className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
            />
          </div>

          <div>
            <label className="block text-xs font-medium mb-1">Password (min 8 characters)</label>
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
            />
          </div>

          <button
            type="submit"
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white"
          >
            <span>{mode === "register" ? "Create Workspace Account" : "Sign In"}</span>
            <ArrowRight className="w-4 h-4" />
          </button>

          <div className="pt-1 flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span className="inline-flex items-center gap-1"><ShieldCheck className="w-3.5 h-3.5 text-pearl-sienna dark:text-obsidian-sand" /> Local SQLite Auth</span>
            {mode === "login" ? (
              <Link to="/signup" onClick={() => setMode("register")} className="text-pearl-accent dark:text-obsidian-sand font-semibold hover:underline">
                Create Account
              </Link>
            ) : (
              <Link to="/login" onClick={() => setMode("login")} className="text-pearl-accent dark:text-obsidian-sand font-semibold hover:underline">
                Sign In Instead
              </Link>
            )}
          </div>
        </form>
      )}
    </div>
  );
}

export function Login() {
  return <AuthAccountCard initialMode="login" />;
}

export function Signup() {
  return <AuthAccountCard initialMode="register" />;
}
