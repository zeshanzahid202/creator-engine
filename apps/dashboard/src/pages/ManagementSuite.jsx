import React, { useState } from "react";
import {
  CreditCard,
  Bell,
  ShieldAlert,
  Settings as SettingsIcon,
  CheckCircle2,
  HardDrive,
  Cpu,
  Activity,
  Sliders,
  Lock,
  RefreshCw,
  Terminal,
  Shield
} from "lucide-react";
import { Badge, Button, Card } from "@unierax/ui";
import { useDashboardStore } from "../stores/useDashboardStore.js";

export function BillingSubscriptions() {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <CreditCard className="w-6 h-6 text-obsidian-accent" />
          Subscription & Billing
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Manage agency plan tiers, payment methods, and invoice records.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="p-6 space-y-4 border-2 border-obsidian-accent relative">
          <div className="absolute top-4 right-4">
            <Badge variant="primary" size="sm">Active Plan</Badge>
          </div>
          <div>
            <span className="font-mono text-xs uppercase text-obsidian-accent">Enterprise Tier</span>
            <h3 className="font-heading text-xl font-bold mt-1">Agency Suite</h3>
            <div className="mt-3 flex items-baseline gap-1">
              <span className="text-3xl font-bold font-mono">$99</span>
              <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ month (proposed)</span>
            </div>
          </div>
          <ul className="text-xs space-y-2 text-pearl-muted dark:text-obsidian-muted pt-2 border-t border-pearl-border/60 dark:border-obsidian-border/60">
            <li className="flex items-center gap-2"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Unlimited local AI transcription</li>
            <li className="flex items-center gap-2"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Multi-client workspace routing</li>
            <li className="flex items-center gap-2"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Client approval portals</li>
          </ul>
        </Card>
      </div>
    </div>
  );
}

export function NotificationsCenter() {
  const notifications = [
    { title: "AI Clipping Render Finished", time: "10 mins ago", type: "success" },
    { title: "New Client Approval: Acme Growth approved 2 clips", time: "1 hour ago", type: "info" },
    { title: "Faster-Whisper Model Loaded (INT8 quantized)", time: "3 hours ago", type: "success" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Bell className="w-6 h-6 text-obsidian-accent" />
          Notifications & Activity Log
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          System events, export completions, and collaborative client notifications.
        </p>
      </div>

      <div className="space-y-3">
        {notifications.map((n, i) => (
          <Card key={i} className="p-4 flex items-center justify-between text-xs">
            <div className="flex items-center gap-3">
              <div className="w-2 h-2 rounded-full bg-obsidian-ai" />
              <span className="font-medium text-pearl-text dark:text-white">{n.title}</span>
            </div>
            <span className="font-mono text-pearl-muted dark:text-obsidian-muted">{n.time}</span>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function SuperAdmin() {
  const { localAiStatus } = useDashboardStore();

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <ShieldAlert className="w-6 h-6 text-red-500" />
          Super Admin Console
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Hardware health, security boundary monitors, and local AI model diagnostics.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="p-6 space-y-4">
          <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-obsidian-accent" /> Local Engine Stack
          </h3>
          <div className="space-y-2 text-xs font-mono">
            <div className="p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated flex justify-between">
              <span>Whisper ASR:</span>
              <span className="text-emerald-400 font-bold">CTranslate2 (INT8 CPU)</span>
            </div>
            <div className="p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated flex justify-between">
              <span>Scene Cuts:</span>
              <span className="text-emerald-400 font-bold">PySceneDetect ContentAware</span>
            </div>
            <div className="p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated flex justify-between">
              <span>Visual Tracking:</span>
              <span className="text-emerald-400 font-bold">MediaPipe Pose / Mesh</span>
            </div>
            <div className="p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated flex justify-between">
              <span>Ollama Daemon:</span>
              <span className="text-amber-400">Optional (Offline fallback)</span>
            </div>
          </div>
        </Card>

        <Card className="p-6 space-y-4">
          <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Shield className="w-4 h-4 text-emerald-400" /> Security & Privacy Guardrails
          </h3>
          <ul className="text-xs space-y-2 text-pearl-muted dark:text-obsidian-muted">
            <li className="flex items-center gap-2">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Zero unauthorized media upload endpoints
            </li>
            <li className="flex items-center gap-2">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Workspace-isolated local storage directories
            </li>
            <li className="flex items-center gap-2">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Secrets restricted to backend environment files
            </li>
          </ul>
        </Card>
      </div>
    </div>
  );
}

export function Settings() {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <SettingsIcon className="w-6 h-6 text-obsidian-accent" />
          Studio OS Settings
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Configure default export codecs, timeline frame rates, and hardware allocation.
        </p>
      </div>

      <Card className="p-6 space-y-4 max-w-xl">
        <div>
          <label className="text-xs font-medium block mb-1">Default Video Codec</label>
          <select className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white">
            <option>H.264 / AVC (Highest Compatibility)</option>
            <option>H.265 / HEVC (Compact Size)</option>
            <option>VP9 / WebM</option>
          </select>
        </div>

        <div>
          <label className="text-xs font-medium block mb-1">Timeline FPS</label>
          <select className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white">
            <option>60 FPS (Silky Smooth)</option>
            <option>30 FPS (Standard)</option>
            <option>24 FPS (Cinematic)</option>
          </select>
        </div>

        <Button variant="primary">Save Configuration</Button>
      </Card>
    </div>
  );
}
