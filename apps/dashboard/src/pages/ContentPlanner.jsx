import React, { useState } from "react";
import { Calendar, ChevronLeft, ChevronRight, Clock, Plus, Share2, TrendingUp, BarChart3, ArrowUpRight } from "lucide-react";
import { Badge, Button, Card } from "@unierax/ui";
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, BarChart, Bar } from "recharts";

export function ContentPlanner() {
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const scheduledItems = [
    { day: "Tue", title: "Hormozi 9:16 Hook Clip", platform: "TikTok", time: "18:00" },
    { day: "Wed", title: "SaaS Secrets Short", platform: "YouTube Shorts", time: "12:30" },
    { day: "Fri", title: "AI Multi-Agent Breakdown", platform: "Reels", time: "19:00" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Calendar className="w-6 h-6 text-obsidian-accent" />
            Content Planner & Schedule
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Map out weekly short-form distribution drops across all social channels.
          </p>
        </div>

        <Button variant="ai">
          <Plus className="w-4 h-4 mr-1.5" /> Schedule New Drop
        </Button>
      </div>

      {/* Week Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-7 gap-3">
        {days.map((d, i) => (
          <div key={d} className="p-4 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border min-h-[220px] flex flex-col justify-between">
            <div className="flex items-center justify-between border-b border-pearl-border/60 dark:border-obsidian-border/60 pb-2">
              <span className="font-mono text-xs font-bold">{d}</span>
              <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">{21 + i} Nov</span>
            </div>
            <div className="space-y-2 my-auto">
              {scheduledItems.filter(item => item.day === d).map((post, idx) => (
                <div key={idx} className="p-2 rounded-xl bg-obsidian-accent/15 border border-obsidian-accent/30 text-xs">
                  <div className="font-bold text-[11px] text-pearl-text dark:text-white truncate">{post.title}</div>
                  <div className="text-[9px] font-mono text-obsidian-accent mt-0.5">{post.platform} • {post.time}</div>
                </div>
              ))}
            </div>
            <button className="text-[10px] text-pearl-muted dark:text-obsidian-muted hover:text-obsidian-accent text-center pt-2 border-t border-pearl-border/40 dark:border-obsidian-border/40">
              + Add
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

export function TrendIntelligence() {
  const trends = [
    { title: "Contrarian Advice Openers", momentum: "+148%", platform: "TikTok / Reels", category: "Hook Dynamics" },
    { title: "Bouncy Karaoke Subtitles (Black Bar)", momentum: "+92%", platform: "Shorts", category: "Visual Formatting" },
    { title: "Multi-Agent Coding Workflows", momentum: "+210%", platform: "Tech Twitter / YouTube", category: "Niche Audio" },
    { title: "Zero-To-$100k Solo SaaS Breakdowns", momentum: "+76%", platform: "LinkedIn / Shorts", category: "Topic Signals" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <TrendingUp className="w-6 h-6 text-obsidian-accent" />
          Trend Intelligence Radar
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Detect viral audio, hook patterns, and formatting shifts across major video recommendation algorithms.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {trends.map((t, idx) => (
          <Card key={idx} hover className="p-6 space-y-3">
            <div className="flex items-center justify-between">
              <Badge variant="ai">{t.category}</Badge>
              <span className="font-mono text-xs font-bold text-emerald-400 flex items-center gap-1">
                <ArrowUpRight className="w-3.5 h-3.5" /> {t.momentum}
              </span>
            </div>
            <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">{t.title}</h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted">Active Platform Vector: {t.platform}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function ContentAnalytics() {
  const chartData = [
    { day: "Mon", views: 42000, retention: 78 },
    { day: "Tue", views: 68000, retention: 84 },
    { day: "Wed", views: 95000, retention: 88 },
    { day: "Thu", views: 110000, retention: 91 },
    { day: "Fri", views: 145000, retention: 94 },
    { day: "Sat", views: 130000, retention: 89 },
    { day: "Sun", views: 160000, retention: 96 }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-obsidian-accent" />
          Content Performance Analytics
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Track video retention curves, audience velocity, and platform distribution impact.
        </p>
      </div>

      <Card className="p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
            Weekly Aggregate Views (Sample Demonstration Data)
          </h3>
          <span className="font-mono text-xs text-emerald-400 font-bold">+34% vs last week</span>
        </div>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="colorViews" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#A18AFF" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#A18AFF" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <XAxis dataKey="day" stroke="#9698AF" fontSize={11} />
              <YAxis stroke="#9698AF" fontSize={11} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#191B24",
                  borderColor: "#2B2E39",
                  borderRadius: "12px",
                  fontSize: "12px",
                  color: "#fff"
                }}
              />
              <Area type="monotone" dataKey="views" stroke="#A18AFF" strokeWidth={2} fillOpacity={1} fill="url(#colorViews)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}
