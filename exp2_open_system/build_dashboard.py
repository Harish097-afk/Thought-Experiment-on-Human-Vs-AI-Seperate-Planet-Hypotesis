"""Step 7a: Build self-contained, generative_ui-compliant Open-System Dual-Earth HTML dashboard.

Writes:
  1. open_dual_earth_dashboard.html (full 5-yr resolution)
  2. Optional compact JSON for standalone UserFacing artifact embedding (25-yr stride).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js; style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none';" />
  <meta name="referrer" content="no-referrer" />
  <title>1,000-Year Open-System Dual-Earth Simulation: Planet(Human) vs. Planet(AI)</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    :root {
      color-scheme: light dark;
      --background: #f8fafc;
      --foreground: #0f172a;
      --card: #ffffff;
      --border: #e2e8f0;
      --primary: #2563eb;
      --muted-foreground: #475569;
      --chart-1: #2563eb;
      --chart-2: #0d9488;
      --chart-3: #d97706;
      --chart-4: #9333ea;
      --error: #dc2626;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --background: #0b1120;
        --foreground: #f1f5f9;
        --card: #111827;
        --border: #1e293b;
        --primary: #60a5fa;
        --muted-foreground: #94a3b8;
        --chart-1: #60a5fa;
        --chart-2: #2dd4bf;
        --chart-3: #fbbf24;
        --chart-4: #c084fc;
        --error: #f87171;
      }
    }
    .tab-btn[aria-selected="true"] {
      border-bottom: 2px solid var(--primary);
      color: var(--foreground);
      font-weight: 600;
    }
    .tab-btn[aria-selected="false"] {
      border-bottom: 2px solid transparent;
      color: var(--muted-foreground);
    }
    .tooltip-box {
      pointer-events: none;
      position: fixed;
      z-index: 50;
      opacity: 0;
      transition: opacity 0.08s ease;
    }
    .chart-svg text {
      font-size: 12px;
      user-select: none;
    }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-4 sm:p-6">
  <div class="max-w-7xl mx-auto space-y-5 min-w-0">

    <!-- Header -->
    <header class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5">
      <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div class="min-w-0">
          <div class="text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
            Open-System Dual-Earth Simulation &middot; SD + 12-Bloc ABM + LHS Monte Carlo (N = 1,000/planet) + Sobol GSA
          </div>
          <h1 class="text-xl sm:text-2xl font-bold mt-1 tracking-tight text-[var(--foreground)]">
            1,000-Year Open-System Comparison: Planet(Human) vs. Planet(AI)
          </h1>
          <p class="text-xs sm:text-sm text-[var(--muted-foreground)] mt-1">
            Identical 2026 baseline &amp; shared physics/tech tree: material substitution, seawater/deep-crust extraction, fusion, space mining, and orbital heat rejection.
          </p>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-xs">
          <span class="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)]">
            <span class="inline-block w-3 h-1 rounded-full" style="background: var(--chart-1);"></span>
            <strong class="text-[var(--foreground)]">Planet(Human)</strong>
          </span>
          <span class="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)]">
            <span class="inline-block w-3 h-1 rounded-full" style="background: var(--chart-2);"></span>
            <strong class="text-[var(--foreground)]">Planet(AI)</strong>
          </span>
        </div>
      </div>

      <!-- KPI Strip -->
      <div id="kpi-strip" class="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3 mt-4 pt-4 border-t border-[var(--border)]"></div>
    </header>

    <!-- Navigation & Controls -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-[var(--border)]">
      <nav class="flex overflow-x-auto whitespace-nowrap gap-5" role="tablist" aria-label="Dashboard sections">
        <button class="tab-btn pb-2.5 text-sm whitespace-nowrap cursor-pointer" role="tab" aria-selected="true" data-tab="trajectories">
          1,000-Year Trajectories
        </button>
        <button class="tab-btn pb-2.5 text-sm whitespace-nowrap cursor-pointer" role="tab" aria-selected="false" data-tab="outcomes">
          Outcomes, Milestones &amp; Tipping Points
        </button>
        <button class="tab-btn pb-2.5 text-sm whitespace-nowrap cursor-pointer" role="tab" aria-selected="false" data-tab="sobol">
          Sobol Global Sensitivity
        </button>
      </nav>

      <div id="traj-controls" class="flex flex-wrap items-center gap-3 pb-2 text-xs">
        <label class="flex items-center gap-1.5 text-[var(--muted-foreground)]">
          Window
          <select id="window-select" class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-md px-2 py-1 text-xs">
            <option value="0-1000">0–1,000 yr</option>
            <option value="0-250">0–250 yr</option>
            <option value="0-500">0–500 yr</option>
            <option value="500-1000">500–1,000 yr</option>
          </select>
        </label>
        <label class="flex items-center gap-1.5 text-[var(--muted-foreground)]">
          Mineral
          <select id="mineral-select" class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-md px-2 py-1 text-xs">
            <option value="copper_frac">Copper (%)</option>
            <option value="lithium_frac">Lithium (%)</option>
            <option value="ree_frac">Rare Earths (%)</option>
            <option value="aluminum_frac">Aluminum (%)</option>
            <option value="fossil_frac">Fossil Composite (%)</option>
          </select>
        </label>
        <label class="inline-flex items-center gap-1.5 text-[var(--muted-foreground)] cursor-pointer">
          <input id="band-toggle" type="checkbox" checked class="accent-[var(--primary)]" />
          P10–P90 bands
        </label>
      </div>
    </div>

    <!-- TAB 1: Trajectories -->
    <section id="panel-trajectories" class="space-y-4">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">1a. Population &amp; Physical Bodies (P<sub>H</sub> vs. P<sub>body</sub>)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Billions (B)</span>
          </div>
          <div id="chart-pop" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">1b. Cognitive Minds vs. Bodies (P<sub>H</sub> vs. N<sub>mind</sub>)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Billions (B) &middot; Dashed = P<sub>body</sub></span>
          </div>
          <div id="chart-minds" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">2a. Terrestrial Resource Remaining</h2>
            <span id="mineral-unit" class="text-xs text-[var(--muted-foreground)]">% of Year-0 extractable</span>
          </div>
          <div id="chart-mineral" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">2b. Space-Mining Inflow M<sub>space</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Mt / yr off-world delivery</span>
          </div>
          <div id="chart-mspace" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">3a. Tech &amp; AI Trajectory A(t) + Milestones</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Shared tech-tree thresholds</span>
          </div>
          <div id="chart-tech" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">3b. Orbital Industrial Capital K<sub>orb</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Multiple of Year-0 Earth K<sub>0</sub></span>
          </div>
          <div id="chart-korb" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">4a. Biosphere Waste Heat Q<sub>bio</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">TW rejected inside atmosphere</span>
          </div>
          <div id="chart-qbio" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">4b. Space-Exported Waste Heat Q<sub>space</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">TW radiated directly to space</span>
          </div>
          <div id="chart-qspace" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">4c. Total Open-System Entropy S<sub>total</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">EJ / K (strictly non-decreasing)</span>
          </div>
          <div id="chart-entropy" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">4d. Global Temperature Anomaly &Delta;T(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">&deg;C vs. 1850–1900</span>
          </div>
          <div id="chart-temp" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">5a. Non-Human Biosphere Health B(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Index [0, 1] &middot; Hysteresis at 0.15</span>
          </div>
          <div id="chart-bio" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">5b. Open-System Sustainable Development D(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Geometric mean index</span>
          </div>
          <div id="chart-dev" class="w-full overflow-x-auto"></div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">6a. Fair Kaplan–Meier Survivorship &Scirc;<sub>civ</sub>(t)</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Human uses P<sub>H</sub>; AI uses N<sub>mind</sub></span>
          </div>
          <div id="chart-surv" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 min-w-0">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-sm font-semibold text-[var(--foreground)]">6b. Cumulative Major Wars</h2>
            <span class="text-xs text-[var(--muted-foreground)]">Inter-bloc wars (M = 12)</span>
          </div>
          <div id="chart-wars" class="w-full overflow-x-auto"></div>
        </div>
      </div>
    </section>

    <!-- TAB 2: Outcomes, Milestones & Tipping Points -->
    <section id="panel-outcomes" class="hidden space-y-4">
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 overflow-x-auto">
        <h2 class="text-base font-semibold text-[var(--foreground)] mb-3">Executive 1-to-1 Outcome Comparison (95% Wilson Score CIs)</h2>
        <table id="outcomes-table" class="w-full text-xs sm:text-sm border-collapse min-w-[620px]"></table>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 min-w-0">
          <h2 class="text-sm font-semibold text-[var(--foreground)] mb-2">Outcome Probabilities with 95% Wilson CIs</h2>
          <div id="chart-ci-bars" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 min-w-0">
          <h2 class="text-sm font-semibold text-[var(--foreground)] mb-2">Tech-Milestone Unlock Chronology (Median &amp; IQR Years)</h2>
          <div id="chart-milestones" class="w-full overflow-x-auto"></div>
        </div>
      </div>

      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 overflow-x-auto">
        <h2 class="text-base font-semibold text-[var(--foreground)] mb-3">Shared Tech-Tree Unlock Table (95% Wilson CIs)</h2>
        <table id="milestones-table" class="w-full text-xs sm:text-sm border-collapse min-w-[620px]"></table>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 min-w-0">
          <h2 class="text-sm font-semibold text-[var(--foreground)] mb-2">Tipping-Point Timeline (Median &amp; IQR Years)</h2>
          <div id="chart-tipping" class="w-full overflow-x-auto"></div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 overflow-x-auto">
          <h2 class="text-sm font-semibold text-[var(--foreground)] mb-2">Tipping-Point Summary Table</h2>
          <table id="tipping-table" class="w-full text-xs border-collapse min-w-[460px]"></table>
        </div>
      </div>
    </section>

    <!-- TAB 3: Sobol Sensitivity -->
    <section id="panel-sobol" class="hidden space-y-4">
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5">
        <div class="flex flex-wrap items-center justify-between gap-3 mb-3">
          <div>
            <h2 class="text-base font-semibold text-[var(--foreground)]">Sobol Global Sensitivity Analysis (S<sub>1</sub> &amp; S<sub>T</sub>)</h2>
            <p id="sobol-meta" class="text-xs text-[var(--muted-foreground)] mt-0.5"></p>
          </div>
          <label class="flex items-center gap-2 text-xs text-[var(--muted-foreground)]">
            Target Output
            <select id="sobol-target" class="bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)] rounded-md px-2.5 py-1.5 text-xs">
              <option value="survival_horizon">Survival Horizon (T_c / 1000)</option>
              <option value="D_1000">Year-1000 Development Index D(1000)</option>
              <option value="B_1000">Year-1000 Biosphere Health B(1000)</option>
              <option value="A_1000">Year-1000 Tech / AI Level A(1000)</option>
            </select>
          </label>
        </div>
        <div class="grid grid-cols-1 xl:grid-cols-2 gap-4">
          <div>
            <h3 class="text-sm font-semibold mb-2 text-[var(--foreground)]">Planet(Human) — Ranked by Total-Order S<sub>T</sub></h3>
            <div id="chart-sobol-human" class="w-full overflow-x-auto"></div>
          </div>
          <div>
            <h3 class="text-sm font-semibold mb-2 text-[var(--foreground)]">Planet(AI) — Ranked by Total-Order S<sub>T</sub></h3>
            <div id="chart-sobol-ai" class="w-full overflow-x-auto"></div>
          </div>
        </div>
      </div>
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 overflow-x-auto">
        <h2 class="text-sm font-semibold text-[var(--foreground)] mb-2">Exact Sobol Indices Table (S<sub>1</sub> &amp; S<sub>T</sub> with 95% Bootstrap CIs)</h2>
        <table id="sobol-table" class="w-full text-xs border-collapse min-w-[680px]"></table>
      </div>
    </section>

    <footer class="text-xs text-[var(--muted-foreground)] text-center py-2">
      Open-System Dual-Earth 1,000-Year Simulation &middot; Deterministic LHS seed 20260402 &middot; All charts rendered locally from verified simulation output JSON.
    </footer>
  </div>

  <div id="tooltip" class="tooltip-box bg-[var(--card)] border border-[var(--border)] rounded-lg shadow-lg px-3 py-2 text-xs text-[var(--foreground)] max-w-xs"></div>

  <script>
    const DATA = __DASHBOARD_JSON__;

    const PARAM_LABELS = {
      eroi_alpha_fossil: "Fossil/U EROI Exp. (αf)",
      eroi_alpha_mineral: "Mining EROI Exp. (αm)",
      climate_sensitivity_ecs: "Climate Sensitivity (ECS)",
      recycle_tech_rate: "Recycling R&D Rate",
      lifespan_scale: "Lifespan Scale (τ)",
      tech_gain_kappa: "Tech / AI Gain (κ)",
      drift_rate: "Geo / Align. Drift Rate",
      space_cost_barrier: "Space Cost Barrier",
      conflict_scarcity_beta1: "Conflict Scarcity (β₁)",
      conflict_drift_beta2: "Conflict Drift (β₂)",
    };

    const MS_LABELS = {
      A_sub: "Material Subst. (A≥1.75)",
      A_unconv: "Unconv. Mining (A≥2.40)",
      A_fus: "Fusion Energy (A≥3.20)",
      A_space: "Space Mining (A≥4.20)",
      A_rad: "Space Heat Rej. (A≥5.50)",
      A_eco: "Eco Restoration (A≥6.50)",
    };

    const TIPPING_LABELS = {
      temp_2C: "Warming ≥ +2.0 °C",
      temp_3C: "Warming ≥ +3.0 °C",
      first_major_war: "First Major War",
      first_escalation: "First Nuclear/Cyber Esc.",
      first_kessler: "First Kessler Event",
      biosphere_extinction: "Biosphere Ext. (B<0.15)",
      cu_li_ree_below_20pct: "Cu/Li/REE < 20%",
      fossil_below_20pct: "Fossils < 20%",
      collapse: "Civilizational Collapse (Tc)",
    };

    const MINERAL_NAMES = {
      copper_frac: "Copper",
      lithium_frac: "Lithium",
      ree_frac: "Rare Earths (REO)",
      aluminum_frac: "Aluminum",
      fossil_frac: "Fossil Composite",
    };

    let activeTab = "trajectories";
    const tooltip = document.getElementById("tooltip");

    function cssVar(name) {
      return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    }

    function escHtml(s) {
      return String(s).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[ch]));
    }

    function fmtVal(v, digits) {
      if (v === null || v === undefined || !Number.isFinite(v)) return "—";
      if (Math.abs(v) >= 1000) return v.toLocaleString(undefined, { maximumFractionDigits: 0 });
      if (digits !== undefined) return v.toFixed(digits);
      if (Math.abs(v) < 2) return v.toFixed(3);
      if (Math.abs(v) < 50) return v.toFixed(2);
      return v.toFixed(1);
    }

    function showTooltip(evt, html) {
      tooltip.innerHTML = html;
      tooltip.style.opacity = "1";
      const pad = 14;
      let left = evt.clientX + pad;
      let top = evt.clientY - 12;
      if (left + 260 > window.innerWidth) left = Math.max(8, evt.clientX - 260 - pad);
      if (top + 140 > window.innerHeight) top = Math.max(8, window.innerHeight - 150);
      tooltip.style.left = left + "px";
      tooltip.style.top = top + "px";
    }

    function hideTooltip() {
      tooltip.style.opacity = "0";
    }

    function getWindowBounds() {
      const val = document.getElementById("window-select").value.split("-");
      return [Number(val[0]), Number(val[1])];
    }

    function buildKPIs() {
      const h = DATA.human, a = DATA.ai;
      const hs = h.summary_stats, as = a.summary_stats;
      const hp = h.probabilities_wilson95, ap = a.probabilities_wilson95;
      const cards = [
        {
          label: "1,000-yr Sust. Survival",
          h: `${(hp.sustainable_survival_1000yr.p_hat * 100).toFixed(1)}%`,
          a: `${(ap.sustainable_survival_1000yr.p_hat * 100).toFixed(1)}%`,
        },
        {
          label: "Collapse (Tc ≤ 1000)",
          h: `${(hp.civilizational_collapse.p_hat * 100).toFixed(1)}%`,
          a: `${(ap.civilizational_collapse.p_hat * 100).toFixed(1)}%`,
        },
        {
          label: "Bio Extinction (B<0.15)",
          h: `${(hp.biosphere_destruction.p_hat * 100).toFixed(1)}%`,
          a: `${(ap.biosphere_destruction.p_hat * 100).toFixed(1)}%`,
        },
        {
          label: "Space Mining Unlock",
          h: `${h.tech_milestones.A_space.hit_pct.toFixed(0)}%`,
          a: `${a.tech_milestones.A_space.hit_pct.toFixed(0)}%`,
        },
        {
          label: "Kessler Debris Hit",
          h: `${(hp.kessler_event.p_hat * 100).toFixed(1)}%`,
          a: `${(ap.kessler_event.p_hat * 100).toFixed(1)}%`,
        },
        {
          label: "Final Tech / AI A(1000)",
          h: `${hs.final_A_median.toFixed(2)}`,
          a: `${as.final_A_median.toFixed(2)}`,
        },
      ];
      document.getElementById("kpi-strip").innerHTML = cards.map(c => `
        <div class="rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-2.5 min-w-0">
          <div class="text-xs text-[var(--muted-foreground)] truncate">${c.label}</div>
          <div class="mt-1.5 flex items-baseline justify-between gap-2 text-xs font-mono tabular-nums">
            <span class="font-semibold" style="color: var(--chart-1);" title="Planet(Human)">H: ${c.h}</span>
            <span class="font-semibold" style="color: var(--chart-2);" title="Planet(AI)">AI: ${c.a}</span>
          </div>
        </div>
      `).join("");
    }

    function renderDualLineChart(containerId, opts) {
      const el = document.getElementById(containerId);
      const yearsAll = DATA.human.sample_years;
      const [tMin, tMax] = getWindowBounds();
      const showBands = document.getElementById("band-toggle").checked;

      const idxs = [];
      for (let i = 0; i < yearsAll.length; i++) {
        if (yearsAll[i] >= tMin && yearsAll[i] <= tMax) idxs.push(i);
      }
      const ys = idxs.map(i => yearsAll[i]);
      const h50 = idxs.map(i => opts.h50[i]);
      const h10 = idxs.map(i => opts.h10[i]);
      const h90 = idxs.map(i => opts.h90[i]);
      const a50 = idxs.map(i => opts.a50[i]);
      const a10 = idxs.map(i => opts.a10[i]);
      const a90 = idxs.map(i => opts.a90[i]);

      let all = [...h50, ...a50];
      if (showBands) all = all.concat(h10, h90, a10, a90);
      if (opts.refLines) opts.refLines.forEach(r => all.push(r.val));
      const lo = opts.yMin !== undefined ? opts.yMin : Math.min(...all);
      let hi = opts.yMax !== undefined ? opts.yMax : Math.max(...all);
      if (hi <= lo) hi = lo + 1;
      const yPad = opts.yMin === undefined ? (hi - lo) * 0.06 : 0;
      const yLo = opts.yMin !== undefined ? opts.yMin : lo - yPad;
      const yHi = opts.yMax !== undefined ? opts.yMax : hi + (hi - lo) * 0.08;

      const W = 540, H = 250, pL = 58, pR = 18, pT = 14, pB = 34;
      const pw = W - pL - pR, ph = H - pT - pB;
      const sx = t => pL + ((t - tMin) / Math.max(1, tMax - tMin)) * pw;
      const sy = v => pT + ph - ((v - yLo) / Math.max(1e-9, yHi - yLo)) * ph;

      const c1 = cssVar("--chart-1") || "#3b82f6";
      const c2 = cssVar("--chart-2") || "#14b8a6";
      const cBorder = cssVar("--border") || "#475569";
      const cMuted = cssVar("--muted-foreground") || "#94a3b8";
      const cWarn = cssVar("--error") || "#ef4444";

      const poly = arr => arr.map((v, i) => `${sx(ys[i]).toFixed(1)},${sy(v).toFixed(1)}`).join(" ");
      const band = (loArr, hiArr) => {
        const top = hiArr.map((v, i) => `${sx(ys[i]).toFixed(1)},${sy(v).toFixed(1)}`);
        const bot = loArr.map((v, i) => `${sx(ys[i]).toFixed(1)},${sy(v).toFixed(1)}`).reverse();
        return top.concat(bot).join(" ");
      };

      let grid = "";
      for (let k = 0; k <= 4; k++) {
        const gv = yLo + (yHi - yLo) * k / 4;
        const yy = sy(gv);
        grid += `<line x1="${pL}" y1="${yy.toFixed(1)}" x2="${W - pR}" y2="${yy.toFixed(1)}" stroke="${cBorder}" stroke-opacity="0.45" stroke-width="1"/>`;
        grid += `<text x="${pL - 7}" y="${(yy + 4).toFixed(1)}" fill="${cMuted}" text-anchor="end">${fmtVal(gv, opts.digits)}</text>`;
      }
      for (let k = 0; k <= 4; k++) {
        const xt = tMin + (tMax - tMin) * k / 4;
        const xx = sx(xt);
        grid += `<text x="${xx.toFixed(1)}" y="${H - 10}" fill="${cMuted}" text-anchor="middle">${Math.round(xt)}</text>`;
      }

      let refSvg = "";
      if (opts.refLines) {
        opts.refLines.forEach(rl => {
          const ry = sy(rl.val);
          if (ry >= pT && ry <= pT + ph) {
            const col = rl.color || cWarn;
            refSvg += `<line x1="${pL}" y1="${ry.toFixed(1)}" x2="${W - pR}" y2="${ry.toFixed(1)}" stroke="${col}" stroke-opacity="0.7" stroke-width="1.1" stroke-dasharray="4,3"/>`;
            refSvg += `<text x="${W - pR - 4}" y="${(ry - 3).toFixed(1)}" fill="${col}" text-anchor="end" style="font-size:12px;">${rl.label}</text>`;
          }
        });
      }

      const bandsSvg = showBands ? `
        <polygon points="${band(h10, h90)}" fill="${c1}" fill-opacity="0.16"></polygon>
        <polygon points="${band(a10, a90)}" fill="${c2}" fill-opacity="0.16"></polygon>
      ` : "";

      const extraSvg = opts.extraLines ? opts.extraLines.map(ex => {
        const arr = idxs.map(i => ex.values[i]);
        return `<polyline points="${poly(arr)}" fill="none" stroke="${ex.color}" stroke-width="1.8" stroke-dasharray="${ex.dash || '5,3'}"/>`;
      }).join("") : "";

      el.innerHTML = `
        <svg viewBox="0 0 ${W} ${H}" class="chart-svg w-full h-auto block" role="img" aria-label="${opts.title || 'Chart'}">
          ${grid}
          ${refSvg}
          ${bandsSvg}
          <polyline points="${poly(h50)}" fill="none" stroke="${c1}" stroke-width="2.4" stroke-linejoin="round"/>
          <polyline points="${poly(a50)}" fill="none" stroke="${c2}" stroke-width="2.4" stroke-linejoin="round"/>
          ${extraSvg}
          <rect x="${pL}" y="${pT}" width="${pw}" height="${ph}" fill="none" stroke="${cBorder}" stroke-width="1"/>
          <line class="crosshair" x1="0" y1="${pT}" x2="0" y2="${pT + ph}" stroke="${cMuted}" stroke-width="1" stroke-dasharray="3,3" visibility="hidden"/>
          <circle class="dot-h" r="4" fill="${c1}" stroke="var(--card)" stroke-width="1.5" visibility="hidden"/>
          <circle class="dot-a" r="4" fill="${c2}" stroke="var(--card)" stroke-width="1.5" visibility="hidden"/>
          <rect class="hit-area" x="${pL}" y="${pT}" width="${pw}" height="${ph}" fill="transparent" style="cursor:crosshair;"/>
        </svg>
      `;

      const svg = el.querySelector("svg");
      const hit = svg.querySelector(".hit-area");
      const ch = svg.querySelector(".crosshair");
      const dh = svg.querySelector(".dot-h");
      const da = svg.querySelector(".dot-a");

      hit.addEventListener("mousemove", evt => {
        const rect = svg.getBoundingClientRect();
        const relX = ((evt.clientX - rect.left) / rect.width) * W;
        const tGuess = tMin + ((relX - pL) / pw) * (tMax - tMin);
        let best = 0, bestD = Infinity;
        for (let i = 0; i < ys.length; i++) {
          const d = Math.abs(ys[i] - tGuess);
          if (d < bestD) { bestD = d; best = i; }
        }
        const cx = sx(ys[best]);
        ch.setAttribute("x1", cx); ch.setAttribute("x2", cx); ch.setAttribute("visibility", "visible");
        dh.setAttribute("cx", cx); dh.setAttribute("cy", sy(h50[best])); dh.setAttribute("visibility", "visible");
        da.setAttribute("cx", cx); da.setAttribute("cy", sy(a50[best])); da.setAttribute("visibility", "visible");
        const bandTxt = (loV, hiV) => showBands ? ` <span class="text-[var(--muted-foreground)]">[${fmtVal(loV, opts.digits)}–${fmtVal(hiV, opts.digits)}]</span>` : "";
        showTooltip(evt, `
          <div class="font-semibold mb-1">Year ${ys[best]}</div>
          <div class="flex items-center gap-1.5 font-mono tabular-nums">
            <span class="inline-block w-2.5 h-2.5 rounded-full" style="background:${c1}"></span>
            <span>${opts.hLabel || "Human"}: <strong>${fmtVal(h50[best], opts.digits)}</strong>${opts.unit || ""}${bandTxt(h10[best], h90[best])}</span>
          </div>
          <div class="flex items-center gap-1.5 font-mono tabular-nums mt-0.5">
            <span class="inline-block w-2.5 h-2.5 rounded-full" style="background:${c2}"></span>
            <span>${opts.aLabel || "AI"}: <strong>${fmtVal(a50[best], opts.digits)}</strong>${opts.unit || ""}${bandTxt(a10[best], a90[best])}</span>
          </div>
        `);
      });
      hit.addEventListener("mouseleave", () => {
        ch.setAttribute("visibility", "hidden");
        dh.setAttribute("visibility", "hidden");
        da.setAttribute("visibility", "hidden");
        hideTooltip();
      });
    }

    function renderTrajectories() {
      const ht = DATA.human.series_quantiles;
      const at = DATA.ai.series_quantiles;
      const c3 = cssVar("--chart-3") || "#f59e0b";
      const cMuted = cssVar("--muted-foreground") || "#94a3b8";

      renderDualLineChart("chart-pop", {
        title: "Population and Bodies", unit: " B", yMin: 0, digits: 1,
        hLabel: "Human P_H", aLabel: "AI P_body",
        h50: ht.P_pop_B.p50, h10: ht.P_pop_B.p10, h90: ht.P_pop_B.p90,
        a50: at.P_pop_B.p50, a10: at.P_pop_B.p10, a90: at.P_pop_B.p90,
        refLines: [{ val: 8.0, label: "Year-0 (8B)", color: cMuted }],
      });

      renderDualLineChart("chart-minds", {
        title: "Active Minds vs Bodies", unit: " B", yMin: 0, digits: 1,
        hLabel: "Human P_H", aLabel: "AI N_mind",
        h50: ht.N_mind_B.p50, h10: ht.N_mind_B.p10, h90: ht.N_mind_B.p90,
        a50: at.N_mind_B.p50, a10: at.N_mind_B.p10, a90: at.N_mind_B.p90,
        extraLines: [{ values: at.P_pop_B.p50, color: c3, dash: "5,3" }],
      });

      const mKey = document.getElementById("mineral-select").value;
      document.getElementById("mineral-unit").textContent = `${MINERAL_NAMES[mKey]} (% of Year-0)`;
      renderDualLineChart("chart-mineral", {
        title: "Remaining Resource", unit: "%", yMin: 0, digits: 1,
        h50: ht[mKey].p50.map(v => v * 100), h10: ht[mKey].p10.map(v => v * 100), h90: ht[mKey].p90.map(v => v * 100),
        a50: at[mKey].p50.map(v => v * 100), a10: at[mKey].p10.map(v => v * 100), a90: at[mKey].p90.map(v => v * 100),
        refLines: [{ val: 20, label: "20% threshold" }],
      });

      renderDualLineChart("chart-mspace", {
        title: "Space-Mining Inflow", unit: " Mt/yr", yMin: 0, digits: 0,
        h50: ht.M_space_Mt.p50, h10: ht.M_space_Mt.p10, h90: ht.M_space_Mt.p90,
        a50: at.M_space_Mt.p50, a10: at.M_space_Mt.p10, a90: at.M_space_Mt.p90,
      });

      renderDualLineChart("chart-tech", {
        title: "Tech and AI Trajectory", unit: "", yMin: 0, digits: 1,
        h50: ht.A.p50, h10: ht.A.p10, h90: ht.A.p90,
        a50: at.A.p50, a10: at.A.p10, a90: at.A.p90,
        refLines: [
          { val: 1.75, label: "Sub (1.75)", color: cMuted },
          { val: 3.20, label: "Fus (3.2)", color: cMuted },
          { val: 4.20, label: "Space (4.2)", color: c3 },
          { val: 6.50, label: "Eco (6.5)", color: cssVar("--chart-2") || "#14b8a6" },
        ],
      });

      renderDualLineChart("chart-korb", {
        title: "Orbital Industrial Capital", unit: "× K₀", yMin: 0, digits: 1,
        h50: ht.K_orb.p50, h10: ht.K_orb.p10, h90: ht.K_orb.p90,
        a50: at.K_orb.p50, a10: at.K_orb.p10, a90: at.K_orb.p90,
      });

      renderDualLineChart("chart-qbio", {
        title: "Biosphere Waste Heat", unit: " TW", yMin: 0, digits: 1,
        h50: ht.Q_bio_TW.p50, h10: ht.Q_bio_TW.p10, h90: ht.Q_bio_TW.p90,
        a50: at.Q_bio_TW.p50, a10: at.Q_bio_TW.p10, a90: at.Q_bio_TW.p90,
      });

      renderDualLineChart("chart-qspace", {
        title: "Space-Exported Waste Heat", unit: " TW", yMin: 0, digits: 1,
        h50: ht.Q_space_TW.p50, h10: ht.Q_space_TW.p10, h90: ht.Q_space_TW.p90,
        a50: at.Q_space_TW.p50, a10: at.Q_space_TW.p10, a90: at.Q_space_TW.p90,
      });

      renderDualLineChart("chart-entropy", {
        title: "Total Open-System Entropy", unit: " EJ/K", yMin: 0, digits: 0,
        h50: ht.S_total_EJ_per_K.p50, h10: ht.S_total_EJ_per_K.p10, h90: ht.S_total_EJ_per_K.p90,
        a50: at.S_total_EJ_per_K.p50, a10: at.S_total_EJ_per_K.p10, a90: at.S_total_EJ_per_K.p90,
      });

      renderDualLineChart("chart-temp", {
        title: "Global Temperature Anomaly", unit: " °C", digits: 2,
        h50: ht.delta_T.p50, h10: ht.delta_T.p10, h90: ht.delta_T.p90,
        a50: at.delta_T.p50, a10: at.delta_T.p10, a90: at.delta_T.p90,
        refLines: [{ val: 2.0, label: "+2.0 °C" }],
      });

      renderDualLineChart("chart-bio", {
        title: "Biosphere Health", unit: "", yMin: 0, yMax: 1.0, digits: 3,
        h50: ht.B.p50, h10: ht.B.p10, h90: ht.B.p90,
        a50: at.B.p50, a10: at.B.p10, a90: at.B.p90,
        refLines: [{ val: 0.15, label: "Mass extinction (0.15)" }],
      });

      renderDualLineChart("chart-dev", {
        title: "Sustainable Development Index", unit: "", yMin: 0, digits: 2,
        h50: ht.D.p50, h10: ht.D.p10, h90: ht.D.p90,
        a50: at.D.p50, a10: at.D.p10, a90: at.D.p90,
      });

      renderDualLineChart("chart-surv", {
        title: "Fair Kaplan-Meier Survivorship", unit: "", yMin: 0, yMax: 1.0, digits: 3,
        h50: DATA.human.survivorship_curve, h10: DATA.human.survivorship_curve, h90: DATA.human.survivorship_curve,
        a50: DATA.ai.survivorship_curve, a10: DATA.ai.survivorship_curve, a90: DATA.ai.survivorship_curve,
      });

      renderDualLineChart("chart-wars", {
        title: "Cumulative Major Wars", unit: " wars", yMin: 0, digits: 1,
        h50: ht.cum_wars.p50, h10: ht.cum_wars.p10, h90: ht.cum_wars.p90,
        a50: at.cum_wars.p50, a10: at.cum_wars.p10, a90: at.cum_wars.p90,
      });
    }

    function renderIQRTimeline(containerId, keys, labelMap, hDict, aDict) {
      const c1 = cssVar("--chart-1") || "#3b82f6";
      const c2 = cssVar("--chart-2") || "#14b8a6";
      const cBorder = cssVar("--border") || "#475569";
      const cMuted = cssVar("--muted-foreground") || "#94a3b8";
      const cFg = cssVar("--foreground") || "#e2e8f0";
      const Wt = 560, rowHt = 34, pLt = 195, pRt = 20, pTt = 12, pBt = 30;
      const Ht = pTt + keys.length * rowHt + pBt, pwt = Wt - pLt - pRt;
      const sxt = yr => pLt + (yr / 1000) * pwt;
      let svgT = `<svg viewBox="0 0 ${Wt} ${Ht}" class="chart-svg w-full h-auto block">`;
      for (const xt of [0, 250, 500, 750, 1000]) {
        const xx = sxt(xt);
        svgT += `<line x1="${xx}" y1="${pTt}" x2="${xx}" y2="${Ht - pBt}" stroke="${cBorder}" stroke-opacity="0.45"/>`;
        svgT += `<text x="${xx}" y="${Ht - 10}" fill="${cMuted}" text-anchor="middle">${xt}</text>`;
      }
      keys.forEach((tk, i) => {
        const y0 = pTt + i * rowHt;
        const th = hDict[tk], ta = aDict[tk];
        svgT += `<text x="${pLt - 8}" y="${y0 + 20}" fill="${cFg}" text-anchor="end">${labelMap[tk]}</text>`;
        if (th && th.median_yr !== null) {
          svgT += `<line x1="${sxt(th.q25_yr)}" y1="${y0 + 10}" x2="${sxt(th.q75_yr)}" y2="${y0 + 10}" stroke="${c1}" stroke-width="3" stroke-linecap="round"/>`;
          svgT += `<circle cx="${sxt(th.median_yr)}" cy="${y0 + 10}" r="4.5" fill="${c1}" stroke="var(--card)" stroke-width="1.2"/>`;
        }
        if (ta && ta.median_yr !== null) {
          svgT += `<line x1="${sxt(ta.q25_yr)}" y1="${y0 + 22}" x2="${sxt(ta.q75_yr)}" y2="${y0 + 22}" stroke="${c2}" stroke-width="3" stroke-linecap="round"/>`;
          svgT += `<circle cx="${sxt(ta.median_yr)}" cy="${y0 + 22}" r="4.5" fill="${c2}" stroke="var(--card)" stroke-width="1.2"/>`;
        }
      });
      svgT += `</svg>`;
      document.getElementById(containerId).innerHTML = svgT;
    }

    function renderOutcomes() {
      const h = DATA.human, a = DATA.ai;
      const hp = h.probabilities_wilson95, ap = a.probabilities_wilson95;
      const hs = h.summary_stats, as = a.summary_stats;
      const fmtP = b => `${(b.p_hat * 100).toFixed(1)}% <span class="text-[var(--muted-foreground)] font-normal">[${(b.ci_low * 100).toFixed(1)}%, ${(b.ci_high * 100).toFixed(1)}%]</span>`;
      const fmtTP = tp => tp.hit_count === 0 ? "0.0% (0/1,000)" : `${tp.hit_pct.toFixed(1)}% &middot; Yr ${tp.median_yr.toFixed(0)} <span class="text-[var(--muted-foreground)]">[IQR ${tp.q25_yr.toFixed(0)}–${tp.q75_yr.toFixed(0)}]</span>`;

      const rows = [
        ["Multiple Major Wars (≥ 2)", fmtP(hp.multiple_major_wars), fmtP(ap.multiple_major_wars)],
        ["Major War Count (Mean / Med [IQR])", `${hs.wars_mean.toFixed(2)} / ${hs.wars_median.toFixed(0)} [${hs.wars_q25.toFixed(0)}–${hs.wars_q75.toFixed(0)}]`, `${as.wars_mean.toFixed(2)} / ${as.wars_median.toFixed(0)} [${as.wars_q25.toFixed(0)}–${as.wars_q75.toFixed(0)}]`],
        ["Nuclear / Radiological Escalation", fmtP(hp.escalation), fmtP(ap.escalation)],
        ["Kessler Orbital-Debris Event", fmtP(hp.kessler_event), fmtP(ap.kessler_event)],
        ["Complete Civilizational Collapse (Tc ≤ 1000)", fmtP(hp.civilizational_collapse), fmtP(ap.civilizational_collapse)],
        ["Biosphere Mass Extinction (B < 0.15)", fmtP(hp.biosphere_destruction), fmtP(ap.biosphere_destruction)],
        ["1,000-Year Sustainable Survival", fmtP(hp.sustainable_survival_1000yr), fmtP(ap.sustainable_survival_1000yr)],
        ["Peak Population / Bodies (Median)", `${hs.peak_P_pop_B_median.toFixed(2)} B`, `${as.peak_P_pop_B_median.toFixed(2)} B (Minds: ${as.peak_N_mind_B_median.toFixed(1)} B)`],
        ["Final B(1000) / D(1000) / A(1000) Median", `${hs.final_B_median.toFixed(3)} / ${hs.final_D_median.toFixed(3)} / ${hs.final_A_median.toFixed(2)}`, `${as.final_B_median.toFixed(3)} / ${as.final_D_median.toFixed(3)} / ${as.final_A_median.toFixed(2)}`],
        ["Final Q_bio / Q_space (TW) & M_space (Mt/yr)", `${hs.final_Q_bio_TW_median.toFixed(1)} / ${hs.final_Q_space_TW_median.toFixed(1)} TW &middot; ${hs.final_M_space_Mt_median.toFixed(0)} Mt`, `${as.final_Q_bio_TW_median.toFixed(1)} / ${as.final_Q_space_TW_median.toFixed(1)} TW &middot; ${as.final_M_space_Mt_median.toFixed(0)} Mt`],
        ["Total Open-System Entropy S(1000) Median", `${hs.final_S_median.toFixed(0)} EJ/K`, `${as.final_S_median.toFixed(0)} EJ/K`],
      ];

      document.getElementById("outcomes-table").innerHTML = `
        <thead>
          <tr class="border-b border-[var(--border)] text-left text-[var(--muted-foreground)]">
            <th class="py-2.5 pr-4 font-medium">Metric</th>
            <th class="py-2.5 px-4 font-semibold" style="color:var(--chart-1)">Planet(Human)</th>
            <th class="py-2.5 pl-4 font-semibold" style="color:var(--chart-2)">Planet(AI)</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--border)]">
          ${rows.map(r => `<tr>
            <td class="py-2 pr-4 font-medium text-[var(--foreground)]">${r[0]}</td>
            <td class="py-2 px-4 font-mono tabular-nums">${r[1]}</td>
            <td class="py-2 pl-4 font-mono tabular-nums">${r[2]}</td>
          </tr>`).join("")}
        </tbody>
      `;

      // Outcome Wilson CI bars
      const c1 = cssVar("--chart-1") || "#3b82f6";
      const c2 = cssVar("--chart-2") || "#14b8a6";
      const cBorder = cssVar("--border") || "#475569";
      const cMuted = cssVar("--muted-foreground") || "#94a3b8";
      const cFg = cssVar("--foreground") || "#e2e8f0";
      const pItems = [
        ["Mult. Wars (≥2)", hp.multiple_major_wars, ap.multiple_major_wars],
        ["Escalation", hp.escalation, ap.escalation],
        ["Kessler Event", hp.kessler_event, ap.kessler_event],
        ["Collapse", hp.civilizational_collapse, ap.civilizational_collapse],
        ["Bio Extinction", hp.biosphere_destruction, ap.biosphere_destruction],
        ["1000-yr Sust. Surv.", hp.sustainable_survival_1000yr, ap.sustainable_survival_1000yr],
      ];
      const W = 560, rowH = 40, pL = 145, pR = 24, pT = 12, pB = 30;
      const H = pT + pItems.length * rowH + pB, pw = W - pL - pR;
      const sx = p => pL + p * pw;
      let svgP = `<svg viewBox="0 0 ${W} ${H}" class="chart-svg w-full h-auto block">`;
      for (let k = 0; k <= 4; k++) {
        const pv = k * 0.25, xx = sx(pv);
        svgP += `<line x1="${xx}" y1="${pT}" x2="${xx}" y2="${H - pB}" stroke="${cBorder}" stroke-opacity="0.45"/>`;
        svgP += `<text x="${xx}" y="${H - 10}" fill="${cMuted}" text-anchor="middle">${Math.round(pv * 100)}%</text>`;
      }
      pItems.forEach((it, i) => {
        const y0 = pT + i * rowH;
        svgP += `<text x="${pL - 10}" y="${y0 + 20}" fill="${cFg}" text-anchor="end">${it[0]}</text>`;
        svgP += `<rect x="${pL}" y="${y0 + 5}" width="${Math.max(1, it[1].p_hat * pw)}" height="10" fill="${c1}" rx="2"/>`;
        svgP += `<line x1="${sx(it[1].ci_low)}" y1="${y0 + 10}" x2="${sx(it[1].ci_high)}" y2="${y0 + 10}" stroke="${cFg}" stroke-width="1.4"/>`;
        svgP += `<rect x="${pL}" y="${y0 + 19}" width="${Math.max(1, it[2].p_hat * pw)}" height="10" fill="${c2}" rx="2"/>`;
        svgP += `<line x1="${sx(it[2].ci_low)}" y1="${y0 + 24}" x2="${sx(it[2].ci_high)}" y2="${y0 + 24}" stroke="${cFg}" stroke-width="1.4"/>`;
      });
      svgP += `</svg>`;
      document.getElementById("chart-ci-bars").innerHTML = svgP;

      const msKeys = Object.keys(MS_LABELS);
      renderIQRTimeline("chart-milestones", msKeys, MS_LABELS, h.tech_milestones, a.tech_milestones);
      document.getElementById("milestones-table").innerHTML = `
        <thead>
          <tr class="border-b border-[var(--border)] text-left text-[var(--muted-foreground)]">
            <th class="py-2 pr-4 font-medium">Shared Tech Milestone</th>
            <th class="py-2 px-4 font-semibold" style="color:var(--chart-1)">Planet(Human)</th>
            <th class="py-2 pl-4 font-semibold" style="color:var(--chart-2)">Planet(AI)</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--border)]">
          ${msKeys.map(mk => `<tr>
            <td class="py-2 pr-4 font-medium">${MS_LABELS[mk]}</td>
            <td class="py-2 px-4 font-mono tabular-nums">${fmtTP(h.tech_milestones[mk])}</td>
            <td class="py-2 pl-4 font-mono tabular-nums">${fmtTP(a.tech_milestones[mk])}</td>
          </tr>`).join("")}
        </tbody>
      `;

      const tpKeys = Object.keys(TIPPING_LABELS);
      renderIQRTimeline("chart-tipping", tpKeys, TIPPING_LABELS, h.tipping_points, a.tipping_points);
      document.getElementById("tipping-table").innerHTML = `
        <thead>
          <tr class="border-b border-[var(--border)] text-left text-[var(--muted-foreground)]">
            <th class="py-2 pr-3 font-medium">Tipping Point</th>
            <th class="py-2 px-2 font-semibold" style="color:var(--chart-1)">Human</th>
            <th class="py-2 pl-2 font-semibold" style="color:var(--chart-2)">AI</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--border)]">
          ${tpKeys.map(tk => `<tr>
            <td class="py-1.5 pr-3 font-medium">${TIPPING_LABELS[tk]}</td>
            <td class="py-1.5 px-2 font-mono tabular-nums">${fmtTP(h.tipping_points[tk])}</td>
            <td class="py-1.5 pl-2 font-mono tabular-nums">${fmtTP(a.tipping_points[tk])}</td>
          </tr>`).join("")}
        </tbody>
      `;
    }

    function renderSobolPanel(containerId, obj, colorVar) {
      const el = document.getElementById(containerId);
      const ranks = obj.rankings;
      const col = cssVar(colorVar) || "#3b82f6";
      const cMuted = cssVar("--muted-foreground") || "#94a3b8";
      const cBorder = cssVar("--border") || "#475569";
      const cFg = cssVar("--foreground") || "#e2e8f0";
      const maxV = Math.min(1.05, Math.max(0.35, Math.ceil(Math.max(...ranks.map(r => r.ST_ci_high)) * 10) / 10));
      const W = 560, rowH = 32, pL = 195, pR = 46, pT = 12, pB = 30;
      const H = pT + ranks.length * rowH + pB, pw = W - pL - pR;
      const sx = v => pL + (Math.min(maxV, Math.max(0, v)) / maxV) * pw;

      let svg = `<svg viewBox="0 0 ${W} ${H}" class="chart-svg w-full h-auto block">`;
      for (let k = 0; k <= 4; k++) {
        const gv = maxV * k / 4, xx = sx(gv);
        svg += `<line x1="${xx}" y1="${pT}" x2="${xx}" y2="${H - pB}" stroke="${cBorder}" stroke-opacity="0.45"/>`;
        svg += `<text x="${xx}" y="${H - 10}" fill="${cMuted}" text-anchor="middle">${gv.toFixed(2)}</text>`;
      }
      ranks.forEach((r, i) => {
        const y0 = pT + i * rowH;
        svg += `<text x="${pL - 8}" y="${y0 + 19}" fill="${cFg}" text-anchor="end">${escHtml(PARAM_LABELS[r.param] || r.param)}</text>`;
        svg += `<rect x="${pL}" y="${y0 + 6}" width="${Math.max(0, sx(r.ST) - pL)}" height="18" fill="${col}" fill-opacity="0.32" rx="2"/>`;
        svg += `<rect x="${pL}" y="${y0 + 10}" width="${Math.max(0, sx(r.S1) - pL)}" height="10" fill="${col}" rx="2"/>`;
        svg += `<line x1="${sx(r.ST_ci_low)}" y1="${y0 + 15}" x2="${sx(r.ST_ci_high)}" y2="${y0 + 15}" stroke="${cFg}" stroke-width="1.3"/>`;
        svg += `<text x="${Math.min(W - 4, sx(r.ST) + 6)}" y="${y0 + 19}" fill="${cMuted}" text-anchor="start">${r.ST.toFixed(2)}</text>`;
      });
      svg += `</svg>`;
      el.innerHTML = svg;
    }

    function renderSobol() {
      if (!DATA.sobol) return;
      const target = document.getElementById("sobol-target").value;
      const sm = DATA.sobol.metadata;
      const sh = DATA.sobol.human[target];
      const sa = DATA.sobol.ai[target];
      document.getElementById("sobol-meta").textContent =
        `Saltelli S₁ (solid) + Jansen Sₜ (shaded, whisker = 95% CI) · Nₛ = ${sm.n_base_samples} (${sm.runs_per_planet} runs/planet, CRN) · Var(Human) = ${sh.variance_Y.toFixed(4)} · Var(AI) = ${sa.variance_Y.toFixed(4)}`;
      renderSobolPanel("chart-sobol-human", sh, "--chart-1");
      renderSobolPanel("chart-sobol-ai", sa, "--chart-2");

      const mapH = Object.fromEntries(sh.rankings.map(r => [r.param, r]));
      const mapA = Object.fromEntries(sa.rankings.map(r => [r.param, r]));
      const ordered = Object.keys(PARAM_LABELS).sort((x, y) => Math.max(mapH[y].ST, mapA[y].ST) - Math.max(mapH[x].ST, mapA[x].ST));
      document.getElementById("sobol-table").innerHTML = `
        <thead>
          <tr class="border-b border-[var(--border)] text-left text-[var(--muted-foreground)]">
            <th class="py-2 pr-3 font-medium">Parameter</th>
            <th class="py-2 px-3" style="color:var(--chart-1)">Human S₁</th>
            <th class="py-2 px-3" style="color:var(--chart-1)">Human Sₜ [95% CI]</th>
            <th class="py-2 px-3" style="color:var(--chart-2)">AI S₁</th>
            <th class="py-2 pl-3" style="color:var(--chart-2)">AI Sₜ [95% CI]</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--border)] font-mono tabular-nums">
          ${ordered.map(p => {
            const rh = mapH[p], ra = mapA[p];
            return `<tr>
              <td class="py-2 pr-3 font-sans font-medium">${escHtml(PARAM_LABELS[p] || p)}</td>
              <td class="py-2 px-3">${rh.S1.toFixed(3)}</td>
              <td class="py-2 px-3">${rh.ST.toFixed(3)} <span class="text-[var(--muted-foreground)]">[${rh.ST_ci_low.toFixed(2)}, ${rh.ST_ci_high.toFixed(2)}]</span></td>
              <td class="py-2 px-3">${ra.S1.toFixed(3)}</td>
              <td class="py-2 pl-3">${ra.ST.toFixed(3)} <span class="text-[var(--muted-foreground)]">[${ra.ST_ci_low.toFixed(2)}, ${ra.ST_ci_high.toFixed(2)}]</span></td>
            </tr>`;
          }).join("")}
        </tbody>
      `;
    }

    function renderAll() {
      buildKPIs();
      if (activeTab === "trajectories") renderTrajectories();
      else if (activeTab === "outcomes") renderOutcomes();
      else if (activeTab === "sobol") renderSobol();
    }

    document.querySelectorAll(".tab-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        activeTab = btn.dataset.tab;
        document.querySelectorAll(".tab-btn").forEach(b => b.setAttribute("aria-selected", String(b === btn)));
        document.getElementById("panel-trajectories").classList.toggle("hidden", activeTab !== "trajectories");
        document.getElementById("panel-outcomes").classList.toggle("hidden", activeTab !== "outcomes");
        document.getElementById("panel-sobol").classList.toggle("hidden", activeTab !== "sobol");
        document.getElementById("traj-controls").classList.toggle("hidden", activeTab !== "trajectories");
        renderAll();
      });
    });

    document.getElementById("window-select").addEventListener("change", renderTrajectories);
    document.getElementById("mineral-select").addEventListener("change", renderTrajectories);
    document.getElementById("band-toggle").addEventListener("change", renderTrajectories);
    document.getElementById("sobol-target").addEventListener("change", renderSobol);
    window.addEventListener("themechange", renderAll);

    renderAll();
  </script>
</body>
</html>
"""


def _round_sig(x: float, sig: int = 3) -> float:
    if x == 0.0:
        return 0.0
    return float(f"{x:.{sig}g}")


def make_compact(dash: dict, stride_pts: int = 5) -> dict:
    """Downsample 5-yr series (201 pts) by 5x -> 25-yr stride (41 pts) for lightweight artifact embedding."""
    def compact_planet(p: dict) -> dict:
        yrs = p["sample_years"]
        idxs = list(range(0, len(yrs), stride_pts))
        if idxs[-1] != len(yrs) - 1:
            idxs.append(len(yrs) - 1)
        sq = {}
        for k, d in p["series_quantiles"].items():
            sq[k] = {
                "p10": [_round_sig(d["p10"][i]) for i in idxs],
                "p50": [_round_sig(d["p50"][i]) for i in idxs],
                "p90": [_round_sig(d["p90"][i]) for i in idxs],
            }
        return {
            "planet_type": p["planet_type"],
            "n_runs": p["n_runs"],
            "sample_years": [yrs[i] for i in idxs],
            "survivorship_curve": [p["survivorship_curve"][i] for i in idxs],
            "probabilities_wilson95": p["probabilities_wilson95"],
            "tech_milestones": p["tech_milestones"],
            "tipping_points": p["tipping_points"],
            "summary_stats": p["summary_stats"],
            "series_quantiles": sq,
        }

    return {
        "metadata": dash["metadata"],
        "human": compact_planet(dash["human"]),
        "ai": compact_planet(dash["ai"]),
        "sobol": dash.get("sobol"),
    }


def _safe_json_for_script(obj_or_raw: object) -> str:
    """Validate JSON structure and escape script-closing/comment sequences against XSS."""
    parsed = json.loads(obj_or_raw) if isinstance(obj_or_raw, str) else obj_or_raw
    serialized = json.dumps(parsed, separators=(",", ":"))
    return (
        serialized.replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def main() -> None:
    base_dir = Path(__file__).parent
    data_text = (base_dir / "results" / "dashboard_data.json").read_text(encoding="utf-8")
    html = HTML_TEMPLATE.replace("__DASHBOARD_JSON__", _safe_json_for_script(data_text))
    out_ws = base_dir / "open_dual_earth_dashboard.html"
    out_ws.write_text(html, encoding="utf-8")
    print(f"[SAVED] {out_ws} ({out_ws.stat().st_size:,} bytes)")

    if len(sys.argv) > 1:
        compact_out = Path(sys.argv[1])
        compact_out.parent.mkdir(parents=True, exist_ok=True)
        compact = make_compact(json.loads(data_text), stride_pts=5)
        compact_html = HTML_TEMPLATE.replace("__DASHBOARD_JSON__", _safe_json_for_script(compact))
        compact_out.write_text(compact_html, encoding="utf-8")
        print(f"[SAVED COMPACT HTML] {compact_out} ({compact_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
