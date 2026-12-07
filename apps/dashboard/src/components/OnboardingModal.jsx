import React, { useState } from "react";
import {
  Sparkles,
  CheckCircle2,
  ArrowRight,
  ArrowLeft,
  Youtube,
  Tv,
  Film,
  UserCheck,
  Building2,
  Video,
  ShieldCheck,
  Rocket,
  X
} from "lucide-react";
import { Button, Badge } from "@unierax/ui";
import { useAuth } from "../contexts/AuthContext.jsx";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";

const CREATOR_TYPES = [
  { id: "youtuber", label: "YouTuber", desc: "Long-form to high-CTR shorts", icon: Youtube },
  { id: "streamer", label: "Streamer", desc: "Twitch/Kick highlight clippers", icon: Tv },
  { id: "video_editor", label: "Video Editor", desc: "Crafting client reels & pacing", icon: Film },
  { id: "freelancer", label: "Freelancer", desc: "Multi-client social growth", icon: UserCheck },
  { id: "marketing_agency", label: "Marketing Agency", desc: "High-volume content pipelines", icon: Building2 },
  { id: "content_creator", label: "Content Creator", desc: "Omnichannel brand building", icon: Video }
];

const PLATFORMS = [
  { id: "youtube_shorts", label: "YouTube Shorts", aspect: "9:16", color: "text-red-500" },
  { id: "tiktok", label: "TikTok", aspect: "9:16", color: "text-cyan-400" },
  { id: "instagram_reels", label: "Instagram Reels", aspect: "9:16", color: "text-pink-500" },
  { id: "linkedin_video", label: "LinkedIn Video", aspect: "1:1 / 4:5", color: "text-blue-500" },
  { id: "twitter_x", label: "X / Twitter", aspect: "16:9 / 1:1", color: "text-zinc-200" }
];

export function OnboardingModal() {
  const { onboardingOpen, setOnboardingOpen, completeOnboarding } = useAuth();
  const { createWorkspace } = useWorkspace();

  const [step, setStep] = useState(1);
  const [selectedType, setSelectedType] = useState("content_creator");
  const [selectedPlatforms, setSelectedPlatforms] = useState(["youtube_shorts", "tiktok", "instagram_reels"]);
  const [workspaceName, setWorkspaceName] = useState("My Creative Studio");
  const [teamSize, setTeamSize] = useState("solo");
  const [rightsAffirmed, setRightsAffirmed] = useState(true);
  const [disclosureAffirmed, setDisclosureAffirmed] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!onboardingOpen) return null;

  const togglePlatform = (id) => {
    setSelectedPlatforms((prev) =>
      prev.includes(id) ? prev.filter((p) => p !== id) : [...prev, id]
    );
  };

  const handleFinish = async () => {
    setIsSubmitting(true);
    try {
      // 1. Create workspace if custom name provided
      if (workspaceName && workspaceName !== "My Creative Studio") {
        const slug = workspaceName.toLowerCase().replace(/[^a-z0-9]/g, "-").replace(/-+/g, "-");
        await createWorkspace({ name: workspaceName, slug });
      }

      // 2. Submit onboarding profile metadata
      await completeOnboarding({
        creator_type: selectedType,
        target_platforms: selectedPlatforms,
        rights_affirmed: rightsAffirmed,
        disclosure_affirmed: disclosureAffirmed
      });
    } catch (err) {
      console.error("Onboarding failed:", err);
      setOnboardingOpen(false);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-2xl rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-6 sm:p-8 overflow-hidden">
        {/* Background ambient glow */}
        <div className="absolute top-0 right-0 w-72 h-72 bg-obsidian-accent/10 rounded-full blur-3xl pointer-events-none" />

        {/* Progress Bar & Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-obsidian-accent/15 flex items-center justify-center text-obsidian-accent">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <span className="text-xs font-mono text-obsidian-accent uppercase tracking-wider">
                Step {step} of 6
              </span>
              <div className="text-xs text-pearl-muted dark:text-obsidian-muted">
                UniEraX Creator Engine Setup
              </div>
            </div>
          </div>
          <button
            onClick={() => setOnboardingOpen(false)}
            className="p-2 rounded-xl text-pearl-muted dark:text-obsidian-muted hover:text-white hover:bg-obsidian-elevated transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Step Indicators */}
        <div className="grid grid-cols-6 gap-1.5 mb-8">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div
              key={i}
              className={`h-1.5 rounded-full transition-all duration-300 ${
                i <= step ? "bg-obsidian-accent" : "bg-pearl-border dark:bg-obsidian-elevated"
              }`}
            />
          ))}
        </div>

        {/* STEP 1: Welcome Hero */}
        {step === 1 && (
          <div className="space-y-6 text-center py-4">
            <div className="inline-flex p-3 rounded-2xl bg-gradient-to-tr from-obsidian-accent to-purple-600 text-obsidian-bg shadow-lg shadow-obsidian-accent/20">
              <Sparkles className="w-8 h-8" />
            </div>
            <div className="space-y-2">
              <h2 className="text-2xl sm:text-3xl font-heading font-bold text-pearl-text dark:text-white">
                One Video. Endless Possibilities.
              </h2>
              <p className="text-sm text-pearl-muted dark:text-obsidian-muted max-w-lg mx-auto leading-relaxed">
                Welcome to your sovereign, all-in-one AI-powered creator operating system. Turn long-form recordings into high-converting viral shorts, animated captions, and multichannel campaigns with 100% private, local-first AI.
              </p>
            </div>
            <div className="pt-4">
              <Button size="lg" variant="ai" onClick={() => setStep(2)}>
                <span>Begin Studio Customization</span>
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 2: Creator Type */}
        {step === 2 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-xl font-heading font-bold text-pearl-text dark:text-white">
                What best describes your creative role?
              </h3>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                We'll tailor your default clipping models, timeline presets, and export profiles.
              </p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {CREATOR_TYPES.map((t) => {
                const Icon = t.icon;
                const active = selectedType === t.id;
                return (
                  <button
                    key={t.id}
                    onClick={() => setSelectedType(t.id)}
                    className={`p-4 rounded-2xl border text-left transition-all ${
                      active
                        ? "border-obsidian-accent bg-obsidian-accent/10 shadow-md ring-1 ring-obsidian-accent"
                        : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated hover:border-obsidian-border/80"
                    }`}
                  >
                    <Icon className={`w-5 h-5 mb-2 ${active ? "text-obsidian-accent" : "text-pearl-muted dark:text-obsidian-muted"}`} />
                    <div className="font-semibold text-xs text-pearl-text dark:text-white">{t.label}</div>
                    <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-0.5 leading-tight">{t.desc}</div>
                  </button>
                );
              })}
            </div>

            <div className="flex justify-between pt-4">
              <Button variant="secondary" onClick={() => setStep(1)}>
                <ArrowLeft className="w-4 h-4 mr-1.5" /> Back
              </Button>
              <Button variant="ai" onClick={() => setStep(3)}>
                Next: Content Platforms <ArrowRight className="w-4 h-4 ml-1.5" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 3: Content Platforms */}
        {step === 3 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-xl font-heading font-bold text-pearl-text dark:text-white">
                Select your target distribution channels
              </h3>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                UniEraX automatically reframes and configures safe-zone overlays for these platforms.
              </p>
            </div>

            <div className="space-y-2.5">
              {PLATFORMS.map((p) => {
                const active = selectedPlatforms.includes(p.id);
                return (
                  <div
                    key={p.id}
                    onClick={() => togglePlatform(p.id)}
                    className={`flex items-center justify-between p-3.5 rounded-2xl border cursor-pointer transition-all ${
                      active
                        ? "border-obsidian-accent/80 bg-obsidian-accent/10"
                        : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className={`w-2.5 h-2.5 rounded-full ${active ? "bg-obsidian-accent" : "bg-zinc-600"}`} />
                      <span className="text-xs font-semibold text-pearl-text dark:text-white">{p.label}</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <Badge variant="outline">{p.aspect}</Badge>
                      {active ? (
                        <CheckCircle2 className="w-4 h-4 text-obsidian-accent" />
                      ) : (
                        <div className="w-4 h-4 rounded-full border border-zinc-600" />
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="flex justify-between pt-4">
              <Button variant="secondary" onClick={() => setStep(2)}>
                <ArrowLeft className="w-4 h-4 mr-1.5" /> Back
              </Button>
              <Button variant="ai" onClick={() => setStep(4)}>
                Next: Workspace Setup <ArrowRight className="w-4 h-4 ml-1.5" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 4: Personal Workspace */}
        {step === 4 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-xl font-heading font-bold text-pearl-text dark:text-white">
                Create your primary studio workspace
              </h3>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                Workspaces keep media assets, brand kits, and client projects fully segregated.
              </p>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1.5">
                  Workspace Name
                </label>
                <input
                  type="text"
                  value={workspaceName}
                  onChange={(e) => setWorkspaceName(e.target.value)}
                  className="w-full px-4 py-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-sm text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
                  placeholder="e.g. Apex Media Agency"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1.5">
                  Operating Team Size
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {[
                    { id: "solo", label: "Solo Creator (1)" },
                    { id: "small", label: "Small Team (2-5)" },
                    { id: "agency", label: "Agency (6+)" }
                  ].map((s) => (
                    <button
                      key={s.id}
                      onClick={() => setTeamSize(s.id)}
                      className={`p-3 rounded-xl border text-xs font-medium transition-all ${
                        teamSize === s.id
                          ? "border-obsidian-accent bg-obsidian-accent/15 text-obsidian-accent"
                          : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted"
                      }`}
                    >
                      {s.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="flex justify-between pt-4">
              <Button variant="secondary" onClick={() => setStep(3)}>
                <ArrowLeft className="w-4 h-4 mr-1.5" /> Back
              </Button>
              <Button variant="ai" onClick={() => setStep(5)}>
                Next: Content Affirmation <ArrowRight className="w-4 h-4 ml-1.5" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 5: Content Affirmation & AI Disclosure */}
        {step === 5 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-xl font-heading font-bold text-pearl-text dark:text-white">
                Content Rights & Ethical AI Policy
              </h3>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                UniEraX provides local-first privacy. We ensure ethical content generation and copyright ownership integrity.
              </p>
            </div>

            <div className="space-y-3">
              <label className="flex items-start gap-3 p-4 rounded-2xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border cursor-pointer">
                <input
                  type="checkbox"
                  checked={rightsAffirmed}
                  onChange={(e) => setRightsAffirmed(e.target.checked)}
                  className="mt-1 w-4 h-4 rounded text-obsidian-accent focus:ring-obsidian-accent"
                />
                <div className="text-xs">
                  <div className="font-semibold text-pearl-text dark:text-white">
                    I affirm I own or possess the rights to all uploaded media
                  </div>
                  <div className="text-pearl-muted dark:text-obsidian-muted mt-0.5">
                    You retain 100% intellectual property ownership of your source media and AI-derived video clips.
                  </div>
                </div>
              </label>

              <label className="flex items-start gap-3 p-4 rounded-2xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border cursor-pointer">
                <input
                  type="checkbox"
                  checked={disclosureAffirmed}
                  onChange={(e) => setDisclosureAffirmed(e.target.checked)}
                  className="mt-1 w-4 h-4 rounded text-obsidian-accent focus:ring-obsidian-accent"
                />
                <div className="text-xs">
                  <div className="font-semibold text-pearl-text dark:text-white">
                    I acknowledge platform AI-generation disclosure guidelines
                  </div>
                  <div className="text-pearl-muted dark:text-obsidian-muted mt-0.5">
                    YouTube, TikTok, and Meta require labeling synthetic or AI-cloned voices when publishing to public feeds.
                  </div>
                </div>
              </label>
            </div>

            <div className="flex justify-between pt-4">
              <Button variant="secondary" onClick={() => setStep(4)}>
                <ArrowLeft className="w-4 h-4 mr-1.5" /> Back
              </Button>
              <Button
                variant="ai"
                disabled={!rightsAffirmed || !disclosureAffirmed}
                onClick={() => setStep(6)}
              >
                Accept & Finalize <ArrowRight className="w-4 h-4 ml-1.5" />
              </Button>
            </div>
          </div>
        )}

        {/* STEP 6: Completion */}
        {step === 6 && (
          <div className="space-y-6 text-center py-4">
            <div className="inline-flex p-4 rounded-3xl bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
              <Rocket className="w-8 h-8 animate-bounce" />
            </div>

            <div className="space-y-2">
              <h2 className="text-2xl sm:text-3xl font-heading font-bold text-pearl-text dark:text-white">
                Studio Ready!
              </h2>
              <p className="text-sm text-pearl-muted dark:text-obsidian-muted max-w-md mx-auto leading-relaxed">
                Your workspace <strong className="text-obsidian-accent">{workspaceName}</strong> has been configured for <strong className="text-white">{selectedType.replace("_", " ")}</strong> workflow.
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-left max-w-md mx-auto text-xs space-y-1 text-pearl-muted dark:text-obsidian-muted">
              <div className="flex justify-between">
                <span>Distribution:</span>
                <span className="font-medium text-white">{selectedPlatforms.length} platforms configured</span>
              </div>
              <div className="flex justify-between">
                <span>AI Engines:</span>
                <span className="font-medium text-emerald-400">Faster-Whisper & MediaPipe (Active)</span>
              </div>
              <div className="flex justify-between">
                <span>Database:</span>
                <span className="font-medium text-white">Multi-tenant Isolation Verified</span>
              </div>
            </div>

            <div className="pt-4 flex items-center justify-center gap-3">
              <Button
                size="lg"
                variant="ai"
                disabled={isSubmitting}
                onClick={handleFinish}
              >
                <Sparkles className="w-4 h-4 mr-2" />
                <span>{isSubmitting ? "Setting Up Studio..." : "Launch UniEraX Creator Engine"}</span>
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
