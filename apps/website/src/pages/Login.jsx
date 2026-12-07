import React from "react";
import { Link } from "react-router-dom";
import { Sparkles, ArrowRight, ShieldCheck } from "lucide-react";
import { Button } from "@unierax/ui";

export function Login() {
  return (
    <div className="py-20 max-w-md mx-auto px-4 space-y-6">
      <div className="text-center">
        <div className="w-10 h-10 rounded-xl bg-obsidian-accent/15 text-obsidian-accent flex items-center justify-center mx-auto mb-3">
          <Sparkles className="w-6 h-6" />
        </div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white">
          Sign In to UniEraX Studio
        </h1>
        <p className="mt-1 text-xs text-pearl-muted dark:text-obsidian-muted">
          Access your local creative workspace or team agency dashboard.
        </p>
      </div>

      <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-xl space-y-4">
        <div>
          <label className="block text-xs font-medium mb-1">Email</label>
          <input
            type="email"
            defaultValue="creator@unierax.io"
            className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
          />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Password</label>
          <input
            type="password"
            defaultValue="••••••••••••"
            className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
          />
        </div>

        <a href="http://localhost:3001" className="block pt-2">
          <Button variant="ai" className="w-full">
            <span>Continue to Dashboard</span>
            <ArrowRight className="w-4 h-4 ml-1" />
          </Button>
        </a>

        <div className="pt-2 text-center text-xs text-pearl-muted dark:text-obsidian-muted">
          Don't have an account?{" "}
          <Link to="/signup" className="text-obsidian-accent font-semibold hover:underline">
            Create Free Account
          </Link>
        </div>
      </div>
    </div>
  );
}

export function Signup() {
  return (
    <div className="py-20 max-w-md mx-auto px-4 space-y-6">
      <div className="text-center">
        <div className="w-10 h-10 rounded-xl bg-obsidian-ai/15 text-obsidian-ai flex items-center justify-center mx-auto mb-3">
          <Sparkles className="w-6 h-6" />
        </div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white">
          Create Your Creator Account
        </h1>
        <p className="mt-1 text-xs text-pearl-muted dark:text-obsidian-muted">
          Get started with local AI clipping and Creator Canvas.
        </p>
      </div>

      <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-xl space-y-4">
        <div>
          <label className="block text-xs font-medium mb-1">Full Name</label>
          <input
            type="text"
            placeholder="Jane Creator"
            className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
          />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Work Email</label>
          <input
            type="email"
            placeholder="jane@studio.com"
            className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
          />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Choose Password</label>
          <input
            type="password"
            placeholder="At least 8 characters"
            className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border"
          />
        </div>

        <a href="http://localhost:3001" className="block pt-2">
          <Button variant="primary" className="w-full">
            <span>Create Studio Account</span>
            <ArrowRight className="w-4 h-4 ml-1" />
          </Button>
        </a>

        <div className="pt-2 text-center text-xs text-pearl-muted dark:text-obsidian-muted">
          Already registered?{" "}
          <Link to="/login" className="text-obsidian-accent font-semibold hover:underline">
            Sign In
          </Link>
        </div>
      </div>
    </div>
  );
}
