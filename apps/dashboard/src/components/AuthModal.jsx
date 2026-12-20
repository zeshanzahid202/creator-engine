import React, { useState } from "react";
import { Sparkles, Mail, Lock, User, AlertCircle, X, LogIn, UserPlus } from "lucide-react";
import { Button } from "@unierax/ui";
import { useAuth } from "../contexts/AuthContext.jsx";

export function AuthModal() {
  const { authModalOpen, setAuthModalOpen, login, register } = useAuth();
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  if (!authModalOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      if (isRegister) {
        await register(email, password, fullName);
      } else {
        await login(email, password);
      }
      setAuthModalOpen(false);
      setEmail("");
      setPassword("");
      setFullName("");
    } catch (err) {
      setError(err.message || "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-md rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-6 sm:p-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-obsidian-accent/15 flex items-center justify-center text-obsidian-accent">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-pearl-text dark:text-white">
                {isRegister ? "Create UniEraX Account" : "Sign In to UniEraX"}
              </h3>
              <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted">
                FastAPI &amp; SQLAlchemy Multi-Tenant Auth
              </p>
            </div>
          </div>
          <button
            onClick={() => setAuthModalOpen(false)}
            className="p-1.5 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-white hover:bg-obsidian-elevated"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {isRegister && (
            <div>
              <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
                Full Name
              </label>
              <div className="relative">
                <User className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted absolute left-3 top-2.5" />
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Alex Morgan"
                  className="w-full pl-9 pr-3 py-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted absolute left-3 top-2.5" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="creator@studio.example"
                className="w-full pl-9 pr-3 py-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted absolute left-3 top-2.5" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full pl-9 pr-3 py-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
              />
            </div>
          </div>

          <Button type="submit" variant="ai" className="w-full justify-center" disabled={loading}>
            {isRegister ? (
              <>
                <UserPlus className="w-4 h-4 mr-1.5" />
                <span>{loading ? "Creating Account..." : "Create Account"}</span>
              </>
            ) : (
              <>
                <LogIn className="w-4 h-4 mr-1.5" />
                <span>{loading ? "Signing In..." : "Sign In"}</span>
              </>
            )}
          </Button>
        </form>

        <div className="mt-4 pt-4 border-t border-pearl-border dark:border-obsidian-border text-center">
          <button
            type="button"
            onClick={() => {
              setIsRegister(!isRegister);
              setError(null);
            }}
            className="text-xs text-obsidian-accent hover:underline"
          >
            {isRegister
              ? "Already have an account? Sign In"
              : "Don't have an account? Create one"}
          </button>
        </div>
      </div>
    </div>
  );
}
