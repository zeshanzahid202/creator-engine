import React, { useState } from "react";
import { Badge, Button } from "@unierax/ui";
import { Mail, MessageSquare, Send, CheckCircle2 } from "lucide-react";

export function Contact() {
  const [submitted, setSubmitted] = useState(false);

  return (
    <div className="py-20 max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div className="text-center">
        <Badge variant="default" className="mb-3">Exclusive Buyout Inquiry</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          Request a Private Demo
        </h1>
        <p className="mt-2 text-sm text-pearl-muted dark:text-obsidian-muted">
          Creator Engine is available for exclusive one-buyer evaluation. UniEraX and other UniEraX products are not included in the deal.
        </p>
      </div>

      <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-xl">
        {submitted ? (
          <div className="text-center py-8 space-y-3">
            <CheckCircle2 className="w-12 h-12 text-pearl-sienna dark:text-obsidian-sand mx-auto" />
            <h3 className="font-heading text-xl font-bold">Inquiry Captured Locally</h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted">
              Note: this local preview form does not send email or call a backend server yet.
            </p>
          </div>
        ) : (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setSubmitted(true);
            }}
            className="space-y-4"
          >
            <div>
              <label className="block text-xs font-medium mb-1">Your Name</label>
              <input
                required
                type="text"
                placeholder="Jane Doe"
                className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Email Address</label>
              <input
                required
                type="email"
                placeholder="creator@example.com"
                className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Inquiry Type</label>
              <select className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent">
                <option>Technical Architecture & Hardware Question</option>
                <option>Agency Multi-Client Workspace Deployment</option>
                <option>Feature Request / Feedback</option>
                <option>Commercial Licensing Question</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Message</label>
              <textarea
                required
                rows={4}
                placeholder="How can we help your content workflow?"
                className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
              />
            </div>
            <Button type="submit" variant="ai" className="w-full">
              <Send className="w-4 h-4 mr-1.5" /> Request a Private Demo
            </Button>
            <p className="text-[11px] text-center text-pearl-muted dark:text-obsidian-muted leading-relaxed pt-1">
              Static local preview only — submitting this form does not transmit, store, or process
              your message, and no account is created.
            </p>
          </form>
        )}
      </div>
    </div>
  );
}
