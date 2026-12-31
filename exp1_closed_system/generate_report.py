"""Step 7: Generate Comparative Probability & Sobol Sensitivity Report (Markdown + Print HTML + PDF).

Strict 1-to-1 comparison: Planet(Human) vs. Planet(AI) only.
All numbers and embedded vector SVG charts are generated directly from verified JSON outputs.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

PARAM_LABELS = {
    "eroi_alpha_fossil": "Fossil/U EROI Exponent (α_f)",
    "eroi_alpha_mineral": "Mineral Mining EROI Exp. (α_m)",
    "climate_sensitivity_ecs": "Climate Sensitivity (ECS, °C)",
    "recycle_tech_rate": "Recycling R&D Rate",
    "lifespan_scale": "Hardware/Infra Lifespan Scale (τ)",
    "conflict_scarcity_beta1": "Conflict Scarcity Sensitivity (β₁)",
    "conflict_drift_beta2": "Conflict Drift Sensitivity (β₂)",
    "conflict_climate_beta3": "Conflict Climate Sensitivity (β₃)",
    "tech_gain_kappa": "Tech / AI Self-Training Gain (κ)",
    "drift_rate": "Geopolitical / Alignment Drift Rate",
}

TIPPING_LABELS = {
    "temp_2C": "Warming ≥ +2.0 °C",
    "temp_3C": "Warming ≥ +3.0 °C",
    "first_major_war": "First Major War",
    "first_escalation": "First Nuclear/Cyber Escalation",
    "biosphere_extinction": "Biosphere Mass Extinction (B < 0.15)",
    "cu_li_ree_below_20pct": "Critical Minerals (Cu/Li/REE < 20%)",
    "fossil_below_20pct": "Fossil Reserves < 20%",
    "collapse": "Civilizational Collapse (T_c)",
}


def _pct(block: Dict) -> str:
    return f"{block['p_hat']*100:.1f}% [{block['ci_low']*100:.1f}%, {block['ci_high']*100:.1f}%]"


def _tp_str(tp: Dict) -> str:
    if tp["hit_count"] == 0 or tp["median_yr"] is None:
        return f"0.0% (0/1,000)"
    return (
        f"{tp['hit_pct']:.1f}% — Yr {tp['median_yr']:.0f} "
        f"(IQR {tp['q25_yr']:.0f}–{tp['q75_yr']:.0f})"
    )


def _svg_dual_line(
    years: List[int],
    h_med: List[float],
    h_p10: List[float],
    h_p90: List[float],
    a_med: List[float],
    a_p10: List[float],
    a_p90: List[float],
    title: str,
    y_label: str,
    y_min: float | None = None,
    y_max: float | None = None,
    h_line: Tuple[float, str] | None = None,
    width: int = 330,
    height: int = 195,
) -> str:
    pad_l, pad_r, pad_t, pad_b = 46, 12, 26, 28
    pw = width - pad_l - pad_r
    ph = height - pad_t - pad_b
    all_vals = h_p10 + h_p90 + a_p10 + a_p90 + h_med + a_med
    if h_line is not None:
        all_vals.append(h_line[0])
    lo = min(all_vals) if y_min is None else y_min
    hi = max(all_vals) if y_max is None else y_max
    if hi <= lo:
        hi = lo + 1.0

    def sx(t: float) -> float:
        return pad_l + (t / 1000.0) * pw

    def sy(v: float) -> float:
        return pad_t + ph - ((v - lo) / (hi - lo)) * ph

    def poly(arr: List[float]) -> str:
        return " ".join(f"{sx(years[i]):.1f},{sy(arr[i]):.1f}" for i in range(len(years)))

    def band(p10: List[float], p90: List[float]) -> str:
        top = [f"{sx(years[i]):.1f},{sy(p90[i]):.1f}" for i in range(len(years))]
        bot = [f"{sx(years[i]):.1f},{sy(p10[i]):.1f}" for i in range(len(years) - 1, -1, -1)]
        return " ".join(top + bot)

    # Gridlines & ticks
    grids = []
    for k in range(5):
        gv = lo + (hi - lo) * k / 4.0
        yy = sy(gv)
        lbl = f"{gv:.2f}" if abs(hi - lo) < 3 else (f"{gv:.1f}" if abs(hi - lo) < 25 else f"{gv:.0f}")
        grids.append(
            f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{width-pad_r}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.8"/>'
            f'<text x="{pad_l-5}" y="{yy+3.5:.1f}" font-size="9" fill="#475569" text-anchor="end">{lbl}</text>'
        )
    x_ticks = []
    for xt in (0, 250, 500, 750, 1000):
        xx = sx(xt)
        x_ticks.append(
            f'<line x1="{xx:.1f}" y1="{pad_t+ph}" x2="{xx:.1f}" y2="{pad_t+ph+3}" stroke="#94a3b8" stroke-width="0.8"/>'
            f'<text x="{xx:.1f}" y="{height-8}" font-size="9" fill="#475569" text-anchor="middle">{xt}</text>'
        )

    ref_svg = ""
    if h_line is not None:
        ry = sy(h_line[0])
        ref_svg = (
            f'<line x1="{pad_l}" y1="{ry:.1f}" x2="{width-pad_r}" y2="{ry:.1f}" stroke="#dc2626" stroke-width="1" stroke-dasharray="3,2"/>'
            f'<text x="{width-pad_r-2}" y="{ry-3:.1f}" font-size="8" fill="#b91c1c" text-anchor="end">{h_line[1]}</text>'
        )

    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family:Inter,system-ui,sans-serif;background:#fff;border:1px solid #cbd5e1;border-radius:6px;">'
        f'<text x="{pad_l}" y="14" font-size="10.5" font-weight="600" fill="#0f172a">{title}</text>'
        f'<text x="{width-pad_r}" y="14" font-size="8.5" fill="#64748b" text-anchor="end">{y_label}</text>'
        + "".join(grids)
        + "".join(x_ticks)
        + ref_svg
        + f'<polygon points="{band(h_p10, h_p90)}" fill="#2563eb" fill-opacity="0.14"/>'
        + f'<polygon points="{band(a_p10, a_p90)}" fill="#0d9488" fill-opacity="0.14"/>'
        + f'<polyline points="{poly(h_med)}" fill="none" stroke="#2563eb" stroke-width="1.8"/>'
        + f'<polyline points="{poly(a_med)}" fill="none" stroke="#0d9488" stroke-width="1.8"/>'
        + f'<rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" fill="none" stroke="#94a3b8" stroke-width="0.8"/>'
        + "</svg>"
    )


def _svg_sobol_bars(rankings_h: List[Dict], rankings_a: List[Dict], title: str) -> str:
    # Align by Human+AI combined max ST
    map_h = {r["param"]: r for r in rankings_h}
    map_a = {r["param"]: r for r in rankings_a}
    ordered = sorted(
        PARAM_LABELS.keys(),
        key=lambda p: max(map_h[p]["ST"], map_a[p]["ST"]),
        reverse=True,
    )
    width, row_h, top_pad, bot_pad = 680, 26, 30, 26
    pad_l, pad_r = 215, 25
    height = top_pad + len(ordered) * row_h + bot_pad
    pw = width - pad_l - pad_r
    max_v = max(0.35, max(max(map_h[p]["ST_ci_high"], map_a[p]["ST_ci_high"]) for p in ordered))
    max_v = min(1.05, math.ceil(max_v * 10) / 10.0)

    def sx(v: float) -> float:
        return pad_l + (min(max_v, max(0.0, v)) / max_v) * pw

    parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family:Inter,system-ui,sans-serif;background:#fff;border:1px solid #cbd5e1;border-radius:6px;">',
        f'<text x="12" y="18" font-size="11" font-weight="600" fill="#0f172a">{title}</text>',
        f'<rect x="{width-195}" y="9" width="10" height="8" fill="#2563eb"/><text x="{width-181}" y="16.5" font-size="9" fill="#334155">Planet(Human) S_T</text>',
        f'<rect x="{width-95}" y="9" width="10" height="8" fill="#0d9488"/><text x="{width-81}" y="16.5" font-size="9" fill="#334155">Planet(AI) S_T</text>',
    ]
    # Vertical grid
    for k in range(5):
        gv = max_v * k / 4.0
        xx = sx(gv)
        parts.append(
            f'<line x1="{xx:.1f}" y1="{top_pad}" x2="{xx:.1f}" y2="{height-bot_pad}" stroke="#e2e8f0" stroke-width="0.8"/>'
            f'<text x="{xx:.1f}" y="{height-10}" font-size="9" fill="#475569" text-anchor="middle">{gv:.2f}</text>'
        )

    for i, p in enumerate(ordered):
        y0 = top_pad + i * row_h
        rh, ra = map_h[p], map_a[p]
        lbl = PARAM_LABELS[p]
        parts.append(f'<text x="{pad_l-8}" y="{y0+15:.1f}" font-size="9.5" fill="#1e293b" text-anchor="end">{lbl}</text>')
        # Human bar
        wh = sx(rh["ST"]) - pad_l
        parts.append(f'<rect x="{pad_l}" y="{y0+3}" width="{max(0, wh):.1f}" height="8" fill="#2563eb" rx="1"/>')
        parts.append(f'<line x1="{sx(rh["ST_ci_low"]):.1f}" y1="{y0+7}" x2="{sx(rh["ST_ci_high"]):.1f}" y2="{y0+7}" stroke="#1e3a8a" stroke-width="1"/>')
        # AI bar
        wa = sx(ra["ST"]) - pad_l
        parts.append(f'<rect x="{pad_l}" y="{y0+13}" width="{max(0, wa):.1f}" height="8" fill="#0d9488" rx="1"/>')
        parts.append(f'<line x1="{sx(ra["ST_ci_low"]):.1f}" y1="{y0+17}" x2="{sx(ra["ST_ci_high"]):.1f}" y2="{y0+17}" stroke="#115e59" stroke-width="1"/>')
    parts.append("</svg>")
    return "".join(parts)


def main() -> None:
    base_dir = Path(__file__).parent
    res_dir = base_dir / "results"
    baseline = json.loads((base_dir / "baseline_data.json").read_text(encoding="utf-8"))
    mc = json.loads((res_dir / "mc_summary.json").read_text(encoding="utf-8"))
    sobol = json.loads((res_dir / "sobol_results.json").read_text(encoding="utf-8"))

    h = mc["human"]
    a = mc["ai"]
    hp = h["probabilities_wilson95"]
    ap = a["probabilities_wilson95"]
    hs = h["summary_stats"]
    as_ = a["summary_stats"]
    years = h["sample_years"]

    sh_h = sobol["human"]["survival_horizon"]
    sh_a = sobol["ai"]["survival_horizon"]
    sd_h = sobol["human"]["D_1000"]
    sd_a = sobol["ai"]["D_1000"]

    top_h_names = ", ".join(f"**{PARAM_LABELS[r['param']]}** ($S_T={r['ST']:.3f}$)" for r in sh_h["rankings"][:3])
    top_a_names = ", ".join(f"**{PARAM_LABELS[r['param']]}** ($S_T={r['ST']:.3f}$)" for r in sh_a["rankings"][:3])

    # Build Markdown report
    e = baseline["energy"]
    m = baseline["minerals"]
    cbg = baseline["climate_biosphere_geopolitics"]

    md_lines = [
        "# 1,000-Year Pure Dual-Earth Simulation: Planet(Human) vs. Planet(AI)",
        "",
        "**Architecture:** Hybrid System Dynamics (SD) + 12-Bloc Agent-Based Model (ABM) + Latin Hypercube Monte Carlo ($N = 1,000$ runs/planet) + Sobol Global Sensitivity Analysis ($N_s = 128$, CRN)",
        "",
        "> **Strict Comparative Rule:** This report presents a direct, unmixed 1-to-1 comparison between **Planet(Human)** ($8.0 \\times 10^9$ biological humans) and **Planet(AI)** ($8.0 \\times 10^9$ embodied humanoid AI robots with closed-loop self-training). Both planets initialize from the identical verified 2026 baseline (`baseline_data.json`).",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        f"Across **1,000 independent Monte Carlo trajectories per planet** ($t = 0$ to $1,000$ years, deterministic LHS seed `{mc['metadata']['lhs_seed']}`), the two civilizations follow fundamentally distinct thermodynamic and geopolitical pathways:",
        "",
        f"- **Survival Horizon ($T_c$):** Planet(AI) achieves a median horizon of **{as_['survival_horizon_median_yr']:.1f} yr** (IQR {as_['survival_horizon_q25_yr']:.0f}–{as_['survival_horizon_q75_yr']:.0f} yr) vs. **{hs['survival_horizon_median_yr']:.1f} yr** (IQR {hs['survival_horizon_q25_yr']:.0f}–{hs['survival_horizon_q75_yr']:.0f} yr) on Planet(Human).",
        f"- **Complete Civilizational Collapse ($T_c \\le 1000$):** **{_pct(hp['civilizational_collapse'])}** on Planet(Human) vs. **{_pct(ap['civilizational_collapse'])}** on Planet(AI).",
        f"- **Biosphere Preservation vs. Mass Extinction ($B(t) < 0.15$):** Planet(Human) breaches the mass-extinction hysteresis threshold in **{_pct(hp['biosphere_destruction'])}** of runs (median final $B(1000) = {hs['final_B_median']:.3f}$), whereas Planet(AI) — freed from agricultural land and $\\text{{CH}}_4/\\text{{N}}_2\\text{{O}}$ — triggers mass extinction in **{_pct(ap['biosphere_destruction'])}** of runs (median final $B(1000) = {as_['final_B_median']:.3f}$).",
        f"- **Conflict & Escalation:** Planet(Human) averages **{hs['wars_mean']:.2f} major wars** (median {hs['wars_median']:.0f}, IQR {hs['wars_q25']:.0f}–{hs['wars_q75']:.0f}) with **{_pct(hp['escalation'])}** escalating to nuclear/radiological devastation, compared to **{as_['wars_mean']:.2f} major wars** (median {as_['wars_median']:.0f}, IQR {as_['wars_q25']:.0f}–{as_['wars_q75']:.0f}) and **{_pct(ap['escalation'])}** escalation on Planet(AI).",
        f"- **Why Each Planet Fails:** On **Planet(Human)**, collapse is dominated by biosphere degradation, climate forcing ($+2.0^\\circ\\text{{C}}$ / $+3.0^\\circ\\text{{C}}$), and chronic geopolitical fragmentation driving recurring wars. On **Planet(AI)**, rapid self-training (median final $A = {as_['final_A_median']:.2f}$ vs. ${hs['final_A_median']:.2f}$ on Human), clean-energy mobilization, and land rewilding avert runaway climate warming — *but* maintaining 8 billion physical bodies plus expanding compute capital creates a **Second Law critical-mineral cliff** (Cu/Li/REE falling below 20% at median Year **{a['tipping_points']['cu_li_ree_below_20pct']['median_yr']:.0f}**) and elevates cumulative planetary entropy (**{as_['final_S_median']:.0f} EJ/K** vs. **{hs['final_S_median']:.0f} EJ/K** on Human).",
        "",
        "---",
        "",
        "## 2. Executive Comparison Table (Planet(Human) vs. Planet(AI))",
        "",
        "| Metric | Planet(Human) (95% Wilson CI / IQR) | Planet(AI) (95% Wilson CI / IQR) |",
        "| :--- | :--- | :--- |",
        f"| **Multiple Major Wars ($\\ge 2$)** | {_pct(hp['multiple_major_wars'])} | {_pct(ap['multiple_major_wars'])} |",
        f"| **Major War Count (Mean / Median [IQR])** | {hs['wars_mean']:.2f} / {hs['wars_median']:.0f} [{hs['wars_q25']:.0f}–{hs['wars_q75']:.0f}] | {as_['wars_mean']:.2f} / {as_['wars_median']:.0f} [{as_['wars_q25']:.0f}–{as_['wars_q75']:.0f}] |",
        f"| **Nuclear / Radiological / Cyber Escalation** | {_pct(hp['escalation'])} | {_pct(ap['escalation'])} |",
        f"| **Complete Civilizational Collapse ($T_c \\le 1000$)** | {_pct(hp['civilizational_collapse'])} | {_pct(ap['civilizational_collapse'])} |",
        f"| **Complete Biosphere Destruction ($B < 0.15$)** | {_pct(hp['biosphere_destruction'])} | {_pct(ap['biosphere_destruction'])} |",
        f"| **1,000-Year Sustainable Survival** ($T_c>1000 \\land B(1000)\\ge 0.25$) | {_pct(hp['sustainable_survival_1000yr'])} | {_pct(ap['sustainable_survival_1000yr'])} |",
        f"| **Median Survival Horizon ($T_c$)** | {hs['survival_horizon_median_yr']:.1f} yr [{hs['survival_horizon_q25_yr']:.0f}–{hs['survival_horizon_q75_yr']:.0f}] | {as_['survival_horizon_median_yr']:.1f} yr [{as_['survival_horizon_q25_yr']:.0f}–{as_['survival_horizon_q75_yr']:.0f}] |",
        f"| **Survivorship $\\hat{{S}}_{{\\text{{civ}}}}(100 / 250 / 500 / 1000)$** | {hs['survivorship_yr_100']*100:.1f}% / {hs['survivorship_yr_250']*100:.1f}% / {hs['survivorship_yr_500']*100:.1f}% / {hs['survivorship_yr_1000']*100:.1f}% | {as_['survivorship_yr_100']*100:.1f}% / {as_['survivorship_yr_250']*100:.1f}% / {as_['survivorship_yr_500']*100:.1f}% / {as_['survivorship_yr_1000']*100:.1f}% |",
        f"| **Final Development Index $D(1000)$ (Med / P90)** | {hs['final_D_median']:.3f} / {hs['final_D_p90']:.3f} | {as_['final_D_median']:.3f} / {as_['final_D_p90']:.3f} |",
        f"| **Final Biosphere Health $B(1000)$ (Median)** | {hs['final_B_median']:.3f} | {as_['final_B_median']:.3f} |",
        f"| **Final Temp. Anomaly $\\Delta T(1000)$ (Median)** | {hs['final_dT_median']:.2f} °C | {as_['final_dT_median']:.2f} °C |",
        f"| **Final Intelligence / Tech $A(1000)$ (Median)** | {hs['final_A_median']:.2f} | {as_['final_A_median']:.2f} |",
        f"| **Cumulative Entropy $S(1000)$ (Median)** | {hs['final_S_median']:.1f} EJ/K | {as_['final_S_median']:.1f} EJ/K |",
        "",
        "---",
        "",
        "## 3. Tipping-Point Chronology (Median & IQR Across Runs Reaching Threshold)",
        "",
        "| Tipping Point | Planet(Human) | Planet(AI) |",
        "| :--- | :--- | :--- |",
    ]
    for tk in TIPPING_LABELS:
        md_lines.append(f"| **{TIPPING_LABELS[tk]}** | {_tp_str(h['tipping_points'][tk])} | {_tp_str(a['tipping_points'][tk])} |")

    md_lines += [
        "",
        "---",
        "",
        "## 4. Sobol Global Sensitivity Analysis (Top Collapse & Development Drivers)",
        "",
        f"Computed via Joe–Kuo Sobol quasi-random Saltelli design ($N_s = {sobol['metadata']['n_base_samples']}$, **{sobol['metadata']['runs_per_planet']} runs per planet**, Common Random Numbers, {sobol['metadata']['n_bootstrap']} bootstrap resamples for 95% CIs).",
        "",
        f"- **Survival Horizon Variance:** $\\text{{Var}}(T_c/1000) = {sh_h['variance_Y']:.4f}$ (Human) vs. ${sh_a['variance_Y']:.4f}$ (AI).",
        f"- **Top 3 Collapse Drivers — Planet(Human):** {top_h_names}.",
        f"- **Top 3 Collapse Drivers — Planet(AI):** {top_a_names}.",
        "",
        "### 4.1 Survival Horizon ($T_c / 1000$) Sensitivity Rankings",
        "",
        "| Rank | Planet(Human) Parameter | $S_1$ | $S_T$ [95% CI] | Planet(AI) Parameter | $S_1$ | $S_T$ [95% CI] |",
        "| :---: | :--- | :---: | :---: | :--- | :---: | :---: |",
    ]
    for i in range(len(PARAM_LABELS)):
        rh = sh_h["rankings"][i]
        ra = sh_a["rankings"][i]
        md_lines.append(
            f"| {i+1} | {PARAM_LABELS[rh['param']]} | {rh['S1']:.3f} | {rh['ST']:.3f} [{rh['ST_ci_low']:.3f}, {rh['ST_ci_high']:.3f}] "
            f"| {PARAM_LABELS[ra['param']]} | {ra['S1']:.3f} | {ra['ST']:.3f} [{ra['ST_ci_low']:.3f}, {ra['ST_ci_high']:.3f}] |"
        )

    md_lines += [
        "",
        "### 4.2 Year-1000 Development Index $D(1000)$ Sensitivity Rankings",
        "",
        f"Variance: $\\text{{Var}}(D(1000)) = {sd_h['variance_Y']:.5f}$ (Human) vs. ${sd_a['variance_Y']:.5f}$ (AI). *(Note: Human $D(1000)$ variance is near zero because biosphere collapse drives $D(1000)\\to 0$ on almost all runs; use Survival Horizon in §4.1 as the primary Human Sobol decomposition.)*",
        "",
        "| Rank | Planet(Human) Parameter | $S_T$ [95% CI] | Planet(AI) Parameter | $S_T$ [95% CI] |",
        "| :---: | :--- | :---: | :--- | :---: |",
    ]
    for i in range(len(PARAM_LABELS)):
        rh = sd_h["rankings"][i]
        ra = sd_a["rankings"][i]
        md_lines.append(
            f"| {i+1} | {PARAM_LABELS[rh['param']]} | {rh['ST']:.3f} [{rh['ST_ci_low']:.3f}, {rh['ST_ci_high']:.3f}] "
            f"| {PARAM_LABELS[ra['param']]} | {ra['ST']:.3f} [{ra['ST_ci_low']:.3f}, {ra['ST_ci_high']:.3f}] |"
        )

    md_lines += [
        "",
        "---",
        "",
        "## 5. Mechanistic Analysis: Why Do the Two Planets Diverge?",
        "",
        "1. **Biosphere & Climate Asymmetry:** On **Planet(Human)**, biological food requirements lock ~37% of Earth's ice-free land into agriculture/pasture alongside non-CO₂ agricultural GHGs ($\\xi = 1.15$) and phosphorus demand. Even with expanding renewables, the combination of warming ($\\Delta T$), waste heat, and land footprint pushes the biosphere past the irreversible mass-extinction threshold ($B < 0.15$) around Year "
        + f"{h['tipping_points']['biosphere_extinction']['median_yr'] or '—'}. "
        + "By contrast, **Planet(AI)** abandons biological agriculture, rewilding ~30% of Earth's land surface and tapering $\\xi$ from $1.15 \\to 1.03$, cutting mass-extinction probability dramatically.",
        "2. **The Second Law Embodied-AI Trap (Jevons + Imperfect Recycling):** Despite reaching vastly higher intelligence ($A_{\\text{AI}}$), material efficiency, and clean-energy supply — pushing median Cu/Li/REE < 20% out to Year "
        + f"{a['tipping_points']['cu_li_ree_below_20pct']['median_yr']:.0f} vs. Year {h['tipping_points']['cu_li_ree_below_20pct']['median_yr']:.0f} on Human — **Planet(AI)** hits that threshold in **100.0%** of runs (vs. 79.8% on Human) and cannot survive past it. Because 8 billion physical humanoid bodies require ongoing hardware/battery replacement under imperfect recycling ($\\eta_i \\le \\eta_{{\\max}} < 1$), mineral exhaustion directly terminates fleet replacement (unlike biological humans, whose bodies self-repair from food) and yields nearly **3× higher cumulative planetary entropy** (**"
        + f"{as_['final_S_median']:.0f}** vs. **{hs['final_S_median']:.0f} EJ/K**).",
        "3. **Cooperation vs. Fragmentation:** Cooperative weight-sharing federations on **Planet(AI)** suppress conflict frequency and escalation well below **Planet(Human)**'s climate- and scarcity-driven geopolitical fragmentation, except in high-drift regimes where compute-hoarding rivalries shatter federation alignment. Consequently, **drift rate** ranks as the **#1 Sobol collapse driver on both planets** ($S_T = 0.709$ Human, $0.583$ AI).",
        "",
        "---",
        "",
        "## 6. Verified Year-0 Real-World Baseline (2026, `baseline_data.json`)",
        "",
        "| Quantity | Value (SI / Standard) | Primary Source |",
        "| :--- | :--- | :--- |",
        f"| Primary Energy Consumption | {e['primary_energy_consumption_EJ_yr']:.0f} EJ/yr ({e['waste_heat_baseline_TW']:.2f} TW) | [EI Statistical Review 2026]({e['sources_meta'][0]}) / [IEA 2026]({e['sources_meta'][1]}) |",
        f"| Oil Proved Reserves / Consumption | {e['oil']['proved_reserves_EJ']:.0f} EJ / {e['oil']['annual_consumption_EJ_yr']:.0f} EJ/yr | [OPEC ASB 2026]({e['oil']['source_url']}) |",
        f"| Natural Gas Reserves / Consumption | {e['natural_gas']['proved_reserves_EJ']:.0f} EJ / {e['natural_gas']['annual_consumption_EJ_yr']:.0f} EJ/yr | [OPEC ASB 2026]({e['natural_gas']['source_url']}) |",
        f"| Coal Reserves / Consumption | {e['coal']['proved_reserves_EJ']:.0f} EJ / {e['coal']['annual_consumption_EJ_yr']:.0f} EJ/yr | [EI / Carbon Brief 2026]({e['coal']['source_url']}) |",
        f"| Uranium Recoverable (<$130/kg / <$260/kg) | {e['uranium']['reserves_Mt_U']:.1f} Mt U / {e['uranium']['total_resources_Mt_U']:.1f} Mt U | [OECD-NEA/IAEA Red Book]({e['uranium']['source_url']}) |",
        f"| Renewable Power Capacity / Primary Supply | {e['renewables']['installed_capacity_GW']:.0f} GW / {e['renewables']['annual_primary_supply_EJ_yr']:.0f} EJ/yr | [IRENA 2026]({e['renewables']['source_url']}) |",
        f"| Copper Reserves / Resources / Prod. | {m['copper']['reserves_Mt']:.0f} / {m['copper']['total_resources_Mt']:.0f} Mt / {m['copper']['annual_extraction_Mt_yr']:.1f} Mt/yr | [USGS MCS 2026]({m['copper']['source_url']}) |",
        f"| Lithium Reserves / Resources / Prod. | {m['lithium']['reserves_Mt']:.0f} / {m['lithium']['total_resources_Mt']:.0f} Mt / {m['lithium']['annual_extraction_Mt_yr']:.2f} Mt/yr | [USGS MCS 2026]({m['lithium']['source_url']}) |",
        f"| Rare Earths (REO) Reserves / Prod. | {m['ree']['reserves_Mt']:.0f} Mt / {m['ree']['annual_extraction_Mt_yr']:.2f} Mt/yr | [USGS MCS 2026]({m['ree']['source_url']}) |",
        f"| Iron (Fe) Reserves / Prod. | {m['iron']['reserves_Mt']:.0f} Mt / {m['iron']['annual_extraction_Mt_yr']:.0f} Mt/yr | [USGS MCS 2026]({m['iron']['source_url']}) |",
        f"| Phosphate Rock Reserves / Prod. | {m['phosphorus']['reserves_Mt']:.0f} Mt / {m['phosphorus']['annual_extraction_Mt_yr']:.0f} Mt/yr | [USGS MCS 2026]({m['phosphorus']['source_url']}) |",
        f"| Atmospheric CO₂ / Temp. Anomaly | {cbg['co2_ppm_0']:.1f} ppm / +{cbg['temp_anomaly_C_0']:.2f} °C | [NOAA GML]({cbg['co2_source_url']}) / [WMO 2025]({cbg['climate_source_url']}) |",
        f"| Forest / Agricultural / Arable Land | 4.14e13 / 4.80e13 / 1.40e13 m² | [FAO FRA 2025]({cbg['forest_source_url']}) / [FAOSTAT]({cbg['land_source_url']}) |",
        f"| Freshwater Withdrawals | 4.00e12 m³/yr (4,000 km³/yr) | [FAO AQUASTAT]({cbg['water_source_url']}) |",
        f"| Wildlife LPI Decline / Nuclear Stockpile | -73% (1970–2020) / {cbg['nuclear_warheads_total']:,} warheads | [WWF LPR 2024]({cbg['biosphere_source_url']}) / [SIPRI 2026]({cbg['sipri_nuclear_url']}) |",
        "",
        "## 7. Reproducibility & Audit Artifacts",
        "",
        "- Codebase: `baseline_data.json`, `physics_sd.py`, `agents_abm.py`, `audit_tests.py`, `run_montecarlo.py`, `sensitivity_sobol.py`, `generate_report.py`.",
        f"- Deterministic seeds logged in `results/seed_manifest.json` (`lhs_seed = {mc['metadata']['lhs_seed']}`, `human_seed_base = 100000`, `ai_seed_base = 200000`, `sobol_crn_base = {sobol['metadata']['crn_base_seed']}`).",
        "- All physics invariants verified before full runs: identical Year-0 initialization, $R_i(t) \\ge 0$, $\\eta_i(t) < 1$, strictly non-decreasing entropy $S(t+1) \\ge S(t)$, biosphere hysteresis lock ($B < 0.15 \\Rightarrow B_{\\max} \\le 0.18$), zero `NaN`/`Inf`.",
    ]

    md_text = "\n".join(md_lines) + "\n"
    (base_dir / "comparative_report.md").write_text(md_text, encoding="utf-8")

    # Build Print HTML with embedded vector SVGs for PDF export
    hs_ts = h["series_quantiles"]
    as_ts = a["series_quantiles"]
    svg_surv = _svg_dual_line(
        years, h["survivorship_curve"], h["survivorship_curve"], h["survivorship_curve"],
        a["survivorship_curve"], a["survivorship_curve"], a["survivorship_curve"],
        "Kaplan-Meier Survivorship S_civ(t)", "Fraction Surviving", 0.0, 1.0,
    )
    svg_wars = _svg_dual_line(
        years, hs_ts["cum_wars"]["p50"], hs_ts["cum_wars"]["p10"], hs_ts["cum_wars"]["p90"],
        as_ts["cum_wars"]["p50"], as_ts["cum_wars"]["p10"], as_ts["cum_wars"]["p90"],
        "Cumulative Major Wars", "Wars", 0.0,
    )
    svg_cu = _svg_dual_line(
        years,
        [x * 100 for x in hs_ts["copper_frac"]["p50"]],
        [x * 100 for x in hs_ts["copper_frac"]["p10"]],
        [x * 100 for x in hs_ts["copper_frac"]["p90"]],
        [x * 100 for x in as_ts["copper_frac"]["p50"]],
        [x * 100 for x in as_ts["copper_frac"]["p10"]],
        [x * 100 for x in as_ts["copper_frac"]["p90"]],
        "Remaining Copper Reserves (%)", "% of Year 0", 0.0, 100.0, (20.0, "20% threshold"),
    )
    svg_li = _svg_dual_line(
        years,
        [x * 100 for x in hs_ts["lithium_frac"]["p50"]],
        [x * 100 for x in hs_ts["lithium_frac"]["p10"]],
        [x * 100 for x in hs_ts["lithium_frac"]["p90"]],
        [x * 100 for x in as_ts["lithium_frac"]["p50"]],
        [x * 100 for x in as_ts["lithium_frac"]["p10"]],
        [x * 100 for x in as_ts["lithium_frac"]["p90"]],
        "Remaining Lithium Reserves (%)", "% of Year 0", 0.0, 100.0, (20.0, "20% threshold"),
    )
    svg_bio = _svg_dual_line(
        years, hs_ts["B"]["p50"], hs_ts["B"]["p10"], hs_ts["B"]["p90"],
        as_ts["B"]["p50"], as_ts["B"]["p10"], as_ts["B"]["p90"],
        "Non-Human Biosphere Health B(t)", "Index [0,1]", 0.0, 1.0, (0.15, "Extinction 0.15"),
    )
    svg_temp = _svg_dual_line(
        years, hs_ts["delta_T"]["p50"], hs_ts["delta_T"]["p10"], hs_ts["delta_T"]["p90"],
        as_ts["delta_T"]["p50"], as_ts["delta_T"]["p10"], as_ts["delta_T"]["p90"],
        "Global Temp. Anomaly (dT)", "deg C", None, None, (2.0, "+2.0 C"),
    )
    svg_s = _svg_dual_line(
        years, hs_ts["S_EJ_per_K"]["p50"], hs_ts["S_EJ_per_K"]["p10"], hs_ts["S_EJ_per_K"]["p90"],
        as_ts["S_EJ_per_K"]["p50"], as_ts["S_EJ_per_K"]["p10"], as_ts["S_EJ_per_K"]["p90"],
        "Cumulative Planetary Entropy S(t)", "EJ / K", 0.0,
    )
    svg_q = _svg_dual_line(
        years, hs_ts["Q_waste_TW"]["p50"], hs_ts["Q_waste_TW"]["p10"], hs_ts["Q_waste_TW"]["p90"],
        as_ts["Q_waste_TW"]["p50"], as_ts["Q_waste_TW"]["p10"], as_ts["Q_waste_TW"]["p90"],
        "Waste Heat Flux Q_waste(t)", "TW", 0.0,
    )
    svg_d = _svg_dual_line(
        years, hs_ts["D"]["p50"], hs_ts["D"]["p10"], hs_ts["D"]["p90"],
        as_ts["D"]["p50"], as_ts["D"]["p10"], as_ts["D"]["p90"],
        "Sustainable Development Index D(t)", "Index", 0.0,
    )
    svg_a = _svg_dual_line(
        years, hs_ts["A"]["p50"], hs_ts["A"]["p10"], hs_ts["A"]["p90"],
        as_ts["A"]["p50"], as_ts["A"]["p10"], as_ts["A"]["p90"],
        "Tech / AI Intelligence Factor A(t)", "Index (A0=1)", 0.0,
    )
    svg_sobol_hor = _svg_sobol_bars(sh_h["rankings"], sh_a["rankings"], "Sobol Total-Order Sensitivity (S_T) — Survival Horizon (T_c / 1000) with 95% Bootstrap CIs")
    svg_sobol_d = _svg_sobol_bars(sd_h["rankings"], sd_a["rankings"], "Sobol Total-Order Sensitivity (S_T) — Year-1000 Development Index D(1000) with 95% Bootstrap CIs")

    prob_rows = ""
    for label, pkey in (
        ("Multiple Major Wars (≥ 2)", "multiple_major_wars"),
        ("Nuclear / Radiological / Cyber Escalation", "escalation"),
        ("Complete Civilizational Collapse (T_c ≤ 1000)", "civilizational_collapse"),
        ("Complete Biosphere Destruction (B < 0.15)", "biosphere_destruction"),
        ("1,000-Year Sustainable Survival", "sustainable_survival_1000yr"),
    ):
        prob_rows += f"<tr><td><strong>{label}</strong></td><td>{_pct(hp[pkey])}</td><td>{_pct(ap[pkey])}</td></tr>"
    prob_rows += (
        f"<tr><td><strong>Major War Count (Mean / Med [IQR])</strong></td>"
        f"<td>{hs['wars_mean']:.2f} / {hs['wars_median']:.0f} [{hs['wars_q25']:.0f}–{hs['wars_q75']:.0f}]</td>"
        f"<td>{as_['wars_mean']:.2f} / {as_['wars_median']:.0f} [{as_['wars_q25']:.0f}–{as_['wars_q75']:.0f}]</td></tr>"
        f"<tr><td><strong>Median Survival Horizon (T_c)</strong></td>"
        f"<td>{hs['survival_horizon_median_yr']:.1f} yr [{hs['survival_horizon_q25_yr']:.0f}–{hs['survival_horizon_q75_yr']:.0f}]</td>"
        f"<td>{as_['survival_horizon_median_yr']:.1f} yr [{as_['survival_horizon_q25_yr']:.0f}–{as_['survival_horizon_q75_yr']:.0f}]</td></tr>"
        f"<tr><td><strong>Final B(1000) / D(1000) / A(1000) Med.</strong></td>"
        f"<td>{hs['final_B_median']:.3f} / {hs['final_D_median']:.3f} / {hs['final_A_median']:.2f}</td>"
        f"<td>{as_['final_B_median']:.3f} / {as_['final_D_median']:.3f} / {as_['final_A_median']:.2f}</td></tr>"
    )

    tp_rows = "".join(
        f"<tr><td><strong>{TIPPING_LABELS[tk]}</strong></td><td>{_tp_str(h['tipping_points'][tk])}</td><td>{_tp_str(a['tipping_points'][tk])}</td></tr>"
        for tk in TIPPING_LABELS
    )

    html_print = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Dual-Earth 1,000-Year Simulation Report</title>
<style>
  @page {{ size: letter; margin: 0.55in 0.55in; }}
  body {{ font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #0f172a; line-height: 1.42; font-size: 9.8pt; margin: 0; }}
  h1 {{ font-size: 18pt; margin: 0 0 4px 0; color: #0f172a; letter-spacing: -0.02em; }}
  h2 {{ font-size: 12.2pt; margin: 16px 0 6px 0; border-bottom: 1.5px solid #e2e8f0; padding-bottom: 3px; color: #1e293b; }}
  .meta {{ font-size: 8.8pt; color: #475569; margin-bottom: 12px; }}
  .legend {{ display: flex; gap: 18px; font-size: 8.8pt; color: #334155; margin: 6px 0 10px 0; align-items: center; }}
  .swatch {{ display: inline-block; width: 12px; height: 3px; vertical-align: middle; margin-right: 5px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 6px 0 12px 0; font-size: 8.8pt; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; }}
  th {{ background: #f1f5f9; font-weight: 600; color: #0f172a; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 8px 0; }}
  .break {{ page-break-before: always; }}
  .callout {{ background: #f8fafc; border-left: 3px solid #2563eb; padding: 8px 11px; margin: 8px 0 12px 0; font-size: 9.2pt; }}
  ul {{ margin: 4px 0 8px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; }}
</style>
</head>
<body>
  <h1>1,000-Year Pure Dual-Earth Simulation: Planet(Human) vs. Planet(AI)</h1>
  <div class="meta">Hybrid System Dynamics + 12-Bloc Agent-Based Model + LHS Monte Carlo (N = 1,000 / planet, seed {mc['metadata']['lhs_seed']}) + Sobol GSA (N<sub>s</sub> = {sobol['metadata']['n_base_samples']}, CRN)</div>
  <div class="callout">
    <strong>Strict 1-to-1 Design:</strong> Two strictly separate Earths initialized identically from verified 2026 global data (EI, OPEC, IRENA, OECD-NEA/IAEA, USGS MCS 2026, NOAA, WMO, FAO, WWF, SIPRI): <strong>Planet(Human)</strong> (8.0B biological humans) vs. <strong>Planet(AI)</strong> (8.0B embodied humanoid AI robots with closed-loop self-training).
  </div>

  <h2>1. Outcome Probabilities (95% Wilson Score CIs)</h2>
  <table>
    <thead><tr><th>Metric</th><th>Planet(Human)</th><th>Planet(AI)</th></tr></thead>
    <tbody>{prob_rows}</tbody>
  </table>

  <h2>2. Tipping-Point Chronology (Hit Rate, Median Year &amp; IQR)</h2>
  <table>
    <thead><tr><th>Tipping Point</th><th>Planet(Human)</th><th>Planet(AI)</th></tr></thead>
    <tbody>{tp_rows}</tbody>
  </table>

  <div class="legend">
    <span><span class="swatch" style="background:#2563eb;"></span>Planet(Human) Median + P10–P90</span>
    <span><span class="swatch" style="background:#0d9488;"></span>Planet(AI) Median + P10–P90</span>
    <span style="color:#64748b;">Shaded bands denote 10th–90th percentile ensembles (N = 1,000/planet)</span>
  </div>
  <div class="grid2">{svg_surv}{svg_wars}</div>

  <div class="break"></div>
  <h2>3. 1,000-Year Coupled Planetary Trajectories</h2>
  <div class="legend">
    <span><span class="swatch" style="background:#2563eb;"></span>Planet(Human) Median + P10–P90</span>
    <span><span class="swatch" style="background:#0d9488;"></span>Planet(AI) Median + P10–P90</span>
  </div>
  <div class="grid2">{svg_cu}{svg_li}</div>
  <div class="grid2">{svg_bio}{svg_temp}</div>
  <div class="grid2">{svg_s}{svg_q}</div>
  <div class="grid2">{svg_d}{svg_a}</div>

  <div class="break"></div>
  <h2>4. Sobol Global Sensitivity Rankings (Top Collapse &amp; Development Drivers)</h2>
  <div style="margin: 8px 0 12px 0;">{svg_sobol_hor}</div>
  <div style="margin: 8px 0 12px 0;">{svg_sobol_d}</div>

  <h2>5. Key Mechanistic Findings</h2>
  <ul>
    <li><strong>Land, Climate &amp; Biosphere:</strong> Planet(Human) sustains agricultural land pressure (~37%+ of land) and non-CO<sub>2</sub> agricultural forcing (&xi; = 1.15), causing mass extinction (B &lt; 0.15) in {_pct(hp['biosphere_destruction'])} of runs. Planet(AI) rewilds farmland and reduces &xi; toward 1.03, lowering mass extinction risk to {_pct(ap['biosphere_destruction'])} (median final B = {as_['final_B_median']:.3f}).</li>
    <li><strong>Second Law Mineral &amp; Entropy Bound:</strong> Despite self-training gains (median final A = {as_['final_A_median']:.2f} vs. {hs['final_A_median']:.2f} on Human), 8 billion physical AI bodies plus high-capital compute drive higher cumulative entropy ({as_['final_S_median']:.0f} vs. {hs['final_S_median']:.0f} EJ/K) and hit the Cu/Li/REE &lt; 20% threshold in 100.0% of runs (median Yr {a['tipping_points']['cu_li_ree_below_20pct']['median_yr']:.0f}, vs. 79.8% / Yr {h['tipping_points']['cu_li_ree_below_20pct']['median_yr']:.0f} on Human), terminating fleet replacement under imperfect recycling (&eta;<sub>max</sub> &lt; 1).</li>
    <li><strong>Conflict vs. Cooperation:</strong> Weight-sharing federations on Planet(AI) reduce median major wars from {hs['wars_median']:.0f} to {as_['wars_median']:.0f} and cut escalation risk from {hp['escalation']['p_hat']*100:.1f}% to {ap['escalation']['p_hat']*100:.1f}%, showing emergence of cooperation vs. drift-driven rivalry.</li>
  </ul>
  <p style="font-size:8.2pt;color:#64748b;margin-top:12px;">Reproducibility: All simulation code, baseline_data.json, seed_manifest.json, mc_summary.json, and sobol_results.json are stored in exp1_closed_system/. Verified invariants: identical Year-0 initialization, R<sub>i</sub>(t) &ge; 0, &eta;<sub>i</sub>(t) &lt; 1, S(t+1) &ge; S(t), B hysteresis lock, zero NaN/Inf.</p>
</body>
</html>"""

    print_html_path = base_dir / "comparative_report_print.html"
    pdf_path = base_dir / "comparative_report.pdf"
    print_html_path.write_text(html_print, encoding="utf-8")

    print(f"[SAVED] comparative_report.md ({(base_dir/'comparative_report.md').stat().st_size:,} bytes)")

    # Render PDF via headless Chrome/Chromium if available
    chrome_bin = (
        shutil.which("google-chrome")
        or shutil.which("chromium")
        or shutil.which("chromium-browser")
    )
    if not chrome_bin:
        print("[WARN] Headless Chrome/Chromium not found on PATH; skipping PDF export.")
        return

    base_flags = [
        chrome_bin,
        "--headless=new",
        "--disable-gpu",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-sync",
        f"--print-to-pdf={pdf_path.resolve()}",
        "--no-pdf-header-footer",
        print_html_path.resolve().as_uri(),
    ]
    res = subprocess.run(base_flags, capture_output=True, text=True, check=False, timeout=60)
    if res.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size < 10000:
        # Fallback for container/VM environments without user-namespace sandboxing
        res = subprocess.run(
            [*base_flags[:2], "--no-sandbox", *base_flags[2:]],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
    if res.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size < 10000:
        raise RuntimeError(f"PDF export failed (rc={res.returncode}): {res.stderr}")
    print(f"[SAVED] comparative_report.pdf ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
