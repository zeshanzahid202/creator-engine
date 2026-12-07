import React, { useState } from "react";
import { Briefcase, Users, UserCheck, CheckSquare, Plus, ArrowRight, Shield, ExternalLink, Check, X } from "lucide-react";
import { Badge, Button, Card } from "@unierax/ui";

export function AgencyWorkspace() {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Briefcase className="w-6 h-6 text-obsidian-accent" />
            Agency Multi-Client Workspace
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Enterprise overview across all active client accounts, approval queues, and creative throughput.
          </p>
        </div>

        <Button variant="primary">+ Onboard New Client</Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          { name: "Acme Growth Media", projects: 12, clips: 84, status: "Active", spend: "$4,200/mo" },
          { name: "SaaS Scale Partners", projects: 8, clips: 48, status: "Active", spend: "$3,100/mo" },
          { name: "Apex Founder Series", projects: 5, clips: 30, status: "Review", spend: "$2,400/mo" }
        ].map((c, i) => (
          <Card key={i} className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-base font-bold text-pearl-text dark:text-white">{c.name}</h3>
              <Badge variant="primary" size="sm">{c.status}</Badge>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs font-mono">
              <div className="p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
                <span className="text-pearl-muted dark:text-obsidian-muted block text-[10px]">PROJECTS</span>
                <span className="font-bold text-pearl-text dark:text-white">{c.projects}</span>
              </div>
              <div className="p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
                <span className="text-pearl-muted dark:text-obsidian-muted block text-[10px]">TOTAL CLIPS</span>
                <span className="font-bold text-obsidian-accent">{c.clips}</span>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function ClientManagement() {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Users className="w-6 h-6 text-obsidian-accent" />
          Client Directory
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Manage brand kits, contracts, and shared review portals per client.
        </p>
      </div>

      <div className="rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface overflow-hidden">
        <table className="w-full text-left text-xs">
          <thead className="bg-pearl-elevated dark:bg-obsidian-elevated border-b border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted font-mono uppercase text-[10px]">
            <tr>
              <th className="p-4">Client Name</th>
              <th className="p-4">Brand Kit</th>
              <th className="p-4">Pending Approvals</th>
              <th className="p-4">Portal Link</th>
              <th className="p-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-pearl-border/60 dark:divide-obsidian-border/60">
            {[
              { name: "Acme Growth Media", kit: "Acme Neon Kit", pending: 2, link: "review.unierax.io/acme" },
              { name: "SaaS Scale Partners", kit: "SaaS Clean Slate", pending: 0, link: "review.unierax.io/saas" }
            ].map((cl, i) => (
              <tr key={i} className="hover:bg-pearl-elevated/40 dark:hover:bg-obsidian-elevated/40">
                <td className="p-4 font-bold text-pearl-text dark:text-white">{cl.name}</td>
                <td className="p-4 text-obsidian-accent">{cl.kit}</td>
                <td className="p-4 font-bold text-amber-400">{cl.pending} Clips</td>
                <td className="p-4 font-mono text-[11px] text-pearl-muted dark:text-obsidian-muted flex items-center gap-1">
                  <span>{cl.link}</span>
                  <ExternalLink className="w-3 h-3" />
                </td>
                <td className="p-4 text-right">
                  <Button size="sm" variant="secondary">Manage</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function TeamCollaboration() {
  const members = [
    { name: "Alex Morgan", role: "Owner & Lead Architect", email: "alex@studio.example", status: "Active" },
    { name: "Sarah Chen", role: "Senior Video Editor", email: "sarah@studio.example", status: "Active" },
    { name: "Marcus Miller", role: "Copywriter & Hook Strategist", email: "marcus@studio.example", status: "Active" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <UserCheck className="w-6 h-6 text-obsidian-accent" />
            Team Collaboration & Access Control
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Manage agency seat licenses, editor permissions, and role-based access.
          </p>
        </div>

        <Button variant="primary">+ Invite Team Member</Button>
      </div>

      <div className="rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface overflow-hidden">
        <table className="w-full text-left text-xs">
          <thead className="bg-pearl-elevated dark:bg-obsidian-elevated border-b border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted font-mono uppercase text-[10px]">
            <tr>
              <th className="p-4">Member</th>
              <th className="p-4">Role</th>
              <th className="p-4">Status</th>
              <th className="p-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-pearl-border/60 dark:divide-obsidian-border/60">
            {members.map((m, i) => (
              <tr key={i} className="hover:bg-pearl-elevated/40 dark:hover:bg-obsidian-elevated/40">
                <td className="p-4">
                  <div className="font-bold text-pearl-text dark:text-white">{m.name}</div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted font-mono">{m.email}</div>
                </td>
                <td className="p-4 font-mono text-obsidian-accent">{m.role}</td>
                <td className="p-4"><Badge variant="success" size="sm">{m.status}</Badge></td>
                <td className="p-4 text-right">
                  <Button size="sm" variant="ghost">Edit Role</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function ApprovalManagement() {
  const [items, setItems] = useState([
    { id: 1, title: "Viral Hook: The Zero-To-$100k Secret", client: "Acme Growth Media", duration: "0:42", status: "Pending Review" },
    { id: 2, title: "SaaS Scaling Bottleneck Explanation", client: "SaaS Scale Partners", duration: "0:56", status: "Pending Review" }
  ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <CheckSquare className="w-6 h-6 text-obsidian-accent" />
          Client Approval Queue
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Review, approve, or reject short-form deliverables before final scheduling.
        </p>
      </div>

      <div className="space-y-4">
        {items.map((it) => (
          <Card key={it.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <Badge variant="warning" size="sm">{it.status}</Badge>
                <span className="font-mono text-xs text-pearl-muted dark:text-obsidian-muted">{it.client}</span>
              </div>
              <h4 className="font-heading text-sm font-bold text-pearl-text dark:text-white mt-2">
                {it.title}
              </h4>
              <p className="text-xs font-mono text-pearl-muted dark:text-obsidian-muted mt-0.5">
                Duration: {it.duration} • 9:16 Vertical
              </p>
            </div>

            <div className="flex items-center gap-2">
              <Button size="sm" variant="secondary">
                Inspect Clip
              </Button>
              <Button size="sm" variant="primary">
                <Check className="w-3.5 h-3.5 mr-1" /> Approve Drop
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
