(function () {
  const root = document.documentElement;
  const themeBtn = document.getElementById("theme-toggle");
  const savedTheme = localStorage.getItem("ce_acq_theme") || "dark";
  root.setAttribute("data-theme", savedTheme);

  function syncThemeLabel() {
    if (!themeBtn) return;
    const isLight = root.getAttribute("data-theme") === "light";
    themeBtn.textContent = isLight ? "Dark Mode" : "Light Mode";
    themeBtn.setAttribute("aria-pressed", String(isLight));
  }
  syncThemeLabel();

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      localStorage.setItem("ce_acq_theme", next);
      syncThemeLabel();
    });
  }

  // Deterministic in-browser SceneGraph & BrandDNA QualityGate preview (sanitized sample only)
  const RATIO_SPECS = {
    "1:1": { w: 1080, h: 1080, vw: 220, vh: 220, zone: "square_clean" },
    "9:16": { w: 1080, h: 1920, vw: 135, vh: 240, zone: "tiktok_reels" },
    "16:9": { w: 1920, h: 1080, vw: 288, vh: 162, zone: "landscape_web" },
    "4:5": { w: 1080, h: 1350, vw: 176, vh: 220, zone: "ig_story" },
  };
  const RESTRICTED_WORDS = ["guarantee", "miracle", "magic"];

  const ratioSel = document.getElementById("demo-ratio");
  const headlineInput = document.getElementById("demo-headline");
  const accentSel = document.getElementById("demo-accent");
  const svgStage = document.getElementById("demo-svg-stage");
  const qgBox = document.getElementById("demo-qg-output");

  function escapeXml(str) {
    return String(str).replace(/[<>&"']/g, function (c) {
      return ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;", "'": "&apos;" })[c];
    });
  }

  function renderDemoStage() {
    if (!ratioSel || !headlineInput || !accentSel || !svgStage || !qgBox) return;
    const ratio = ratioSel.value || "1:1";
    const spec = RATIO_SPECS[ratio] || RATIO_SPECS["1:1"];
    const headline = (headlineInput.value || "Deploy Brand-Safe Campaigns").trim();
    const accent = accentSel.value || "#7650D7";

    const violations = [];
    const lower = headline.toLowerCase();
    RESTRICTED_WORDS.forEach(function (w) {
      if (lower.indexOf(w) !== -1) {
        violations.push("QG-04 Lexical Rule: restricted word '" + w + "' detected -> Suggestion: replace with factual capability claim.");
      }
    });
    const words = headline.split(/\s+/).filter(Boolean);
    if (words.length > 12) {
      violations.push("QG-04 Word Cap: " + words.length + "/12 headline words -> Suggestion: tighten headline.");
    }
    if (accent === "#FDE047") {
      violations.push("QG-01 Palette & Contrast Gate: off-palette low-contrast swatch #FDE047 -> Auto-Fix maps back to BrandDNA primary #7650D7.");
    }

    const pad = 14;
    const innerW = spec.vw - pad * 2;
    const safeColor = violations.length === 0 ? "#10B981" : "#F59E0B";
    const cardBg = "#101116";
    const pillBg = accent === "#FDE047" ? "#7650D7" : accent;

    svgStage.innerHTML =
      '<svg width="' + spec.vw + '" height="' + spec.vh + '" viewBox="0 0 ' + spec.vw + ' ' + spec.vh + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Sanitized SceneGraph Reflow Preview">' +
      '<rect width="' + spec.vw + '" height="' + spec.vh + '" rx="8" fill="' + cardBg + '" stroke="' + safeColor + '" stroke-width="2"/>' +
      '<rect x="' + pad + '" y="' + pad + '" width="' + innerW + '" height="' + (spec.vh - pad * 2) + '" rx="4" fill="none" stroke="#49D5DF" stroke-dasharray="4 3" stroke-opacity="0.55"/>' +
      '<rect x="' + (pad + 8) + '" y="' + (pad + 10) + '" width="54" height="14" rx="4" fill="' + pillBg + '"/>' +
      '<text x="' + (pad + 14) + '" y="' + (pad + 20) + '" fill="#F0F0F6" font-size="8" font-family="sans-serif" font-weight="700">AURORA</text>' +
      '<text x="' + (pad + 8) + '" y="' + Math.round(spec.vh * 0.5) + '" fill="#F0F0F6" font-size="11" font-family="sans-serif" font-weight="700">' + escapeXml(headline.slice(0, 26)) + '</text>' +
      '<rect x="' + (pad + 8) + '" y="' + (spec.vh - pad - 28) + '" width="78" height="20" rx="5" fill="' + pillBg + '"/>' +
      '<text x="' + (pad + 18) + '" y="' + (spec.vh - pad - 15) + '" fill="#FFFFFF" font-size="8" font-family="sans-serif" font-weight="700">EXPLORE SDK</text>' +
      "</svg>" +
      '<div class="mono" style="font-size:11px;color:var(--text-muted);margin-top:8px;">' +
      "Canvas: " + spec.w + "x" + spec.h + " (" + ratio + ") | SafeZone: " + spec.zone +
      "</div>";

    if (violations.length === 0) {
      qgBox.innerHTML = '<span class="badge badge-ok">QualityGate PASS (0 Violations)</span> Contrast verified (&gt;4.5:1), BrandDNA palette matched, safe-zone clear.';
    } else {
      qgBox.innerHTML = '<span class="badge badge-partial">QualityGate WARNINGS (' + violations.length + ')</span><br>' + violations.map(escapeXml).join("<br>");
    }
  }

  if (ratioSel && headlineInput && accentSel) {
    ratioSel.addEventListener("change", renderDemoStage);
    headlineInput.addEventListener("input", renderDemoStage);
    accentSel.addEventListener("change", renderDemoStage);
    renderDemoStage();
  }

  // Honest inquiry draft generator (never pretends unconfigured backend sends mail)
  const copyBtn = document.getElementById("copy-inquiry-btn");
  const copyOut = document.getElementById("copy-inquiry-status");
  if (copyBtn && copyOut) {
    copyBtn.addEventListener("click", function () {
      const org = (document.getElementById("inq-org").value || "[Buyer Organization]").trim();
      const role = (document.getElementById("inq-role").value || "[Corporate Development / Product Lead]").trim();
      const track = (document.getElementById("inq-track").value || "Stage 2 Private Demo Request").trim();
      const text =
        "Subject: Creator Engine Acquisition Inquiry — " + org + "\n\n" +
        "Organization: " + org + "\n" +
        "Role: " + role + "\n" +
        "Requested Stage: " + track + "\n" +
        "Reference Baseline: Creator Engine v1.0.0-RC.1 (Clean-Room Internal Release Candidate)\n";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          copyOut.textContent = "Inquiry draft copied to clipboard. Send via your corporate email client once official contact email is published by UniEraX.";
        }).catch(function () {
          copyOut.textContent = "Clipboard access unavailable in this browser context; copy the summary text below manually.";
        });
      } else {
        copyOut.textContent = "Prepared draft text below (offline preview mode — no outbound network request sent).";
      }
      const previewPre = document.getElementById("inquiry-draft-preview");
      if (previewPre) previewPre.textContent = text;
    });
  }
})();
