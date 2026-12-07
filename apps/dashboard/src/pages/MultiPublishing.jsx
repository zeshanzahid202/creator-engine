import React, { useState } from "react";
import { Share2, CheckCircle2, Clock, AlertCircle, Youtube, Instagram, Linkedin, Plus, Cpu, ArrowRight } from "lucide-react";
import { Badge, Button, Card } from "@unierax/ui";

export function MultiPublishing() {
  const accounts = [
    { platform: "YouTube Shorts", handle: "@ApexMediaTech", status: "Connected", icon: Youtube, color: "text-red-500" },
    { platform: "TikTok Business", handle: "@apex.creators", status: "Connected", icon: Share2, color: "text-cyan-400" },
    { platform: "Instagram Reels", handle: "@apex_growth_media", status: "Connected", icon: Instagram, color: "text-pink-500" },
    { platform: "LinkedIn Pages", handle: "Apex Media Enterprise", status: "Connected", icon: Linkedin, color: "text-blue-500" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Share2 className="w-6 h-6 text-obsidian-accent" />
            Multi-Platform Distribution
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Connect social accounts and automate native vertical exports directly to video queues.
          </p>
        </div>

        <Button variant="primary">+ Connect New Social Account</Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
        {accounts.map((acc, i) => {
          const Icon = acc.icon;
          return (
            <Card key={i} className="p-5 space-y-3">
              <div className="flex items-center justify-between">
                <Icon className={`w-6 h-6 ${acc.color}`} />
                <Badge variant="success" size="sm">Active</Badge>
              </div>
              <div>
                <h4 className="font-bold text-sm text-pearl-text dark:text-white">{acc.platform}</h4>
                <div className="font-mono text-xs text-pearl-muted dark:text-obsidian-muted mt-0.5">{acc.handle}</div>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

export function AutomationBuilder() {
  const [nodes, setNodes] = useState([
    { id: 1, type: "TRIGGER", title: "New 4K Video in ./storage/uploads", desc: "Watches directory for incoming MP4/MOV recordings", icon: "📁" },
    { id: 2, type: "AI ACTION", title: "Faster-Whisper Transcription", desc: "Extracts word-level timestamps on local CPU", icon: "🎙️" },
    { id: 3, type: "AI ACTION", title: "ClipsAI Hook Detection & 9:16 Reframe", desc: "Segments 3 top moments and applies MediaPipe centering", icon: "✂️" },
    { id: 4, type: "APPROVAL", title: "Client Approval Notification", desc: "Generates private preview link for agency client review", icon: "🛡️" },
    { id: 5, type: "PUBLISH", title: "Dispatch to YouTube Shorts & TikTok", desc: "Publishes video at scheduled peak audience hour", icon: "🚀" }
  ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Cpu className="w-6 h-6 text-obsidian-accent" />
            Automation Workflow Canvas
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Build node-based autonomous video pipelines from ingestion to social distribution.
          </p>
        </div>

        <Button variant="ai">+ Add Pipeline Node</Button>
      </div>

      {/* Visual Workflow Nodes Flow */}
      <div className="p-8 rounded-2xl bg-zinc-950 border border-pearl-border dark:border-obsidian-border shadow-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-zinc-800 text-xs font-mono text-zinc-400">
          <span>PIPELINE: Auto_Podcast_To_Shorts_Workflow</span>
          <span className="text-emerald-400 font-bold">STATUS: RUNNING</span>
        </div>

        <div className="flex flex-col lg:flex-row items-center justify-between gap-4 py-4 overflow-x-auto">
          {nodes.map((node, i) => (
            <React.Fragment key={node.id}>
              <div className="w-64 p-4 rounded-xl bg-obsidian-surface border border-obsidian-border shadow-xl space-y-2 shrink-0">
                <div className="flex items-center justify-between">
                  <span className="text-xl">{node.icon}</span>
                  <span className="text-[9px] font-mono font-bold px-2 py-0.5 rounded bg-obsidian-accent/15 text-obsidian-accent">
                    {node.type}
                  </span>
                </div>
                <h4 className="font-heading text-xs font-bold text-white">{node.title}</h4>
                <p className="text-[10px] text-zinc-400 leading-tight">{node.desc}</p>
              </div>

              {i < nodes.length - 1 && (
                <ArrowRight className="w-5 h-5 text-obsidian-ai shrink-0 hidden lg:block" />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
}
