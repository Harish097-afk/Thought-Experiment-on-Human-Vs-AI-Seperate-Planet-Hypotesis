# 1,000-Year Pure Dual-Earth Simulation: Planet(Human) vs. Planet(AI)

**Architecture:** Hybrid System Dynamics (SD) + 12-Bloc Agent-Based Model (ABM) + Latin Hypercube Monte Carlo ($N = 1,000$ runs/planet) + Sobol Global Sensitivity Analysis ($N_s = 128$, CRN)

> **Strict Comparative Rule:** This report presents a direct, unmixed 1-to-1 comparison between **Planet(Human)** ($8.0 \times 10^9$ biological humans) and **Planet(AI)** ($8.0 \times 10^9$ embodied humanoid AI robots with closed-loop self-training). Both planets initialize from the identical verified 2026 baseline (`baseline_data.json`).

---

## 1. Executive Summary

Across **1,000 independent Monte Carlo trajectories per planet** ($t = 0$ to $1,000$ years, deterministic LHS seed `20260401`), the two civilizations follow fundamentally distinct thermodynamic and geopolitical pathways:

- **Survival Horizon ($T_c$):** Planet(AI) achieves a median horizon of **646.5 yr** (IQR 532–811 yr) vs. **650.5 yr** (IQR 383–880 yr) on Planet(Human).
- **Complete Civilizational Collapse ($T_c \le 1000$):** **83.2% [80.8%, 85.4%]** on Planet(Human) vs. **100.0% [99.6%, 100.0%]** on Planet(AI).
- **Biosphere Preservation vs. Mass Extinction ($B(t) < 0.15$):** Planet(Human) breaches the mass-extinction hysteresis threshold in **100.0% [99.6%, 100.0%]** of runs (median final $B(1000) = 0.000$), whereas Planet(AI) — freed from agricultural land and $\text{CH}_4/\text{N}_2\text{O}$ — triggers mass extinction in **35.5% [32.6%, 38.5%]** of runs (median final $B(1000) = 0.844$).
- **Conflict & Escalation:** Planet(Human) averages **11.51 major wars** (median 9, IQR 6–14) with **30.3% [27.5%, 33.2%]** escalating to nuclear/radiological devastation, compared to **5.03 major wars** (median 4, IQR 2–7) and **12.6% [10.7%, 14.8%]** escalation on Planet(AI).
- **Why Each Planet Fails:** On **Planet(Human)**, collapse is dominated by biosphere degradation, climate forcing ($+2.0^\circ\text{C}$ / $+3.0^\circ\text{C}$), and chronic geopolitical fragmentation driving recurring wars. On **Planet(AI)**, rapid self-training (median final $A = 11.03$ vs. $1.84$ on Human), clean-energy mobilization, and land rewilding avert runaway climate warming — *but* maintaining 8 billion physical bodies plus expanding compute capital creates a **Second Law critical-mineral cliff** (Cu/Li/REE falling below 20% at median Year **380**) and elevates cumulative planetary entropy (**3311 EJ/K** vs. **1158 EJ/K** on Human).

---

## 2. Executive Comparison Table (Planet(Human) vs. Planet(AI))

| Metric | Planet(Human) (95% Wilson CI / IQR) | Planet(AI) (95% Wilson CI / IQR) |
| :--- | :--- | :--- |
| **Multiple Major Wars ($\ge 2$)** | 98.9% [98.0%, 99.4%] | 85.5% [83.2%, 87.5%] |
| **Major War Count (Mean / Median [IQR])** | 11.51 / 9 [6–14] | 5.03 / 4 [2–7] |
| **Nuclear / Radiological / Cyber Escalation** | 30.3% [27.5%, 33.2%] | 12.6% [10.7%, 14.8%] |
| **Complete Civilizational Collapse ($T_c \le 1000$)** | 83.2% [80.8%, 85.4%] | 100.0% [99.6%, 100.0%] |
| **Complete Biosphere Destruction ($B < 0.15$)** | 100.0% [99.6%, 100.0%] | 35.5% [32.6%, 38.5%] |
| **1,000-Year Sustainable Survival** ($T_c>1000 \land B(1000)\ge 0.25$) | 0.0% [0.0%, 0.4%] | 0.0% [0.0%, 0.4%] |
| **Median Survival Horizon ($T_c$)** | 650.5 yr [383–880] | 646.5 yr [532–811] |
| **Survivorship $\hat{S}_{\text{civ}}(100 / 250 / 500 / 1000)$** | 100.0% / 97.4% / 64.8% / 16.8% | 100.0% / 99.6% / 80.1% / 0.0% |
| **Final Development Index $D(1000)$ (Med / P90)** | 0.000 / 0.000 | 0.061 / 0.667 |
| **Final Biosphere Health $B(1000)$ (Median)** | 0.000 | 0.844 |
| **Final Temp. Anomaly $\Delta T(1000)$ (Median)** | 1.38 °C | 0.05 °C |
| **Final Intelligence / Tech $A(1000)$ (Median)** | 1.84 | 11.03 |
| **Cumulative Entropy $S(1000)$ (Median)** | 1158.0 EJ/K | 3311.0 EJ/K |

---

## 3. Tipping-Point Chronology (Median & IQR Across Runs Reaching Threshold)

| Tipping Point | Planet(Human) | Planet(AI) |
| :--- | :--- | :--- |
| **Warming ≥ +2.0 °C** | 100.0% — Yr 23 (IQR 16–35) | 64.6% — Yr 20 (IQR 16–28) |
| **Warming ≥ +3.0 °C** | 59.2% — Yr 56 (IQR 46–76) | 0.2% — Yr 60 (IQR 57–62) |
| **First Major War** | 99.9% — Yr 91 (IQR 47–146) | 94.8% — Yr 96 (IQR 45–208) |
| **First Nuclear/Cyber Escalation** | 30.3% — Yr 276 (IQR 218–378) | 12.6% — Yr 504 (IQR 309–717) |
| **Biosphere Mass Extinction (B < 0.15)** | 100.0% — Yr 103 (IQR 93–114) | 35.5% — Yr 324 (IQR 275–374) |
| **Critical Minerals (Cu/Li/REE < 20%)** | 79.8% — Yr 276 (IQR 169–399) | 100.0% — Yr 380 (IQR 294–528) |
| **Fossil Reserves < 20%** | 88.5% — Yr 402 (IQR 305–492) | 3.7% — Yr 519 (IQR 445–563) |
| **Civilizational Collapse (T_c)** | 83.2% — Yr 566 (IQR 343–759) | 100.0% — Yr 646 (IQR 532–811) |

---

## 4. Sobol Global Sensitivity Analysis (Top Collapse & Development Drivers)

Computed via Joe–Kuo Sobol quasi-random Saltelli design ($N_s = 128$, **1536 runs per planet**, Common Random Numbers, 500 bootstrap resamples for 95% CIs).

- **Survival Horizon Variance:** $\text{Var}(T_c/1000) = 0.0694$ (Human) vs. $0.0270$ (AI).
- **Top 3 Collapse Drivers — Planet(Human):** **Geopolitical / Alignment Drift Rate** ($S_T=0.709$), **Recycling R&D Rate** ($S_T=0.284$), **Climate Sensitivity (ECS, °C)** ($S_T=0.228$).
- **Top 3 Collapse Drivers — Planet(AI):** **Geopolitical / Alignment Drift Rate** ($S_T=0.583$), **Recycling R&D Rate** ($S_T=0.261$), **Tech / AI Self-Training Gain (κ)** ($S_T=0.195$).

### 4.1 Survival Horizon ($T_c / 1000$) Sensitivity Rankings

| Rank | Planet(Human) Parameter | $S_1$ | $S_T$ [95% CI] | Planet(AI) Parameter | $S_1$ | $S_T$ [95% CI] |
| :---: | :--- | :---: | :---: | :--- | :---: | :---: |
| 1 | Geopolitical / Alignment Drift Rate | 0.483 | 0.709 [0.520, 0.904] | Geopolitical / Alignment Drift Rate | 0.443 | 0.583 [0.473, 0.718] |
| 2 | Recycling R&D Rate | 0.207 | 0.284 [0.196, 0.380] | Recycling R&D Rate | 0.293 | 0.261 [0.192, 0.344] |
| 3 | Climate Sensitivity (ECS, °C) | 0.313 | 0.228 [0.142, 0.334] | Tech / AI Self-Training Gain (κ) | 0.195 | 0.195 [0.140, 0.256] |
| 4 | Hardware/Infra Lifespan Scale (τ) | 0.000 | 0.076 [0.049, 0.108] | Hardware/Infra Lifespan Scale (τ) | 0.043 | 0.042 [0.031, 0.054] |
| 5 | Tech / AI Self-Training Gain (κ) | 0.027 | 0.024 [0.012, 0.037] | Climate Sensitivity (ECS, °C) | 0.009 | 0.004 [0.002, 0.006] |
| 6 | Fossil/U EROI Exponent (α_f) | 0.000 | 0.007 [0.001, 0.016] | Fossil/U EROI Exponent (α_f) | 0.014 | 0.001 [0.000, 0.002] |
| 7 | Conflict Drift Sensitivity (β₂) | 0.000 | 0.002 [0.000, 0.007] | Conflict Drift Sensitivity (β₂) | 0.003 | 0.000 [0.000, 0.001] |
| 8 | Conflict Climate Sensitivity (β₃) | 0.002 | 0.002 [0.000, 0.004] | Conflict Scarcity Sensitivity (β₁) | 0.000 | 0.000 [0.000, 0.000] |
| 9 | Mineral Mining EROI Exp. (α_m) | 0.000 | 0.001 [0.000, 0.002] | Conflict Climate Sensitivity (β₃) | 0.000 | 0.000 [0.000, 0.000] |
| 10 | Conflict Scarcity Sensitivity (β₁) | 0.000 | 0.001 [0.000, 0.001] | Mineral Mining EROI Exp. (α_m) | 0.001 | 0.000 [0.000, 0.000] |

### 4.2 Year-1000 Development Index $D(1000)$ Sensitivity Rankings

Variance: $\text{Var}(D(1000)) = 0.00008$ (Human) vs. $0.06486$ (AI). *(Note: Human $D(1000)$ variance is near zero because biosphere collapse drives $D(1000)\to 0$ on almost all runs; use Survival Horizon in §4.1 as the primary Human Sobol decomposition.)*

| Rank | Planet(Human) Parameter | $S_T$ [95% CI] | Planet(AI) Parameter | $S_T$ [95% CI] |
| :---: | :--- | :---: | :--- | :---: |
| 1 | Hardware/Infra Lifespan Scale (τ) | 1.005 [0.000, 1.018] | Geopolitical / Alignment Drift Rate | 0.760 [0.559, 0.995] |
| 2 | Recycling R&D Rate | 0.854 [0.000, 1.200] | Tech / AI Self-Training Gain (κ) | 0.328 [0.209, 0.451] |
| 3 | Tech / AI Self-Training Gain (κ) | 0.760 [0.000, 1.009] | Recycling R&D Rate | 0.202 [0.145, 0.272] |
| 4 | Climate Sensitivity (ECS, °C) | 0.752 [0.000, 1.004] | Hardware/Infra Lifespan Scale (τ) | 0.157 [0.098, 0.223] |
| 5 | Conflict Climate Sensitivity (β₃) | 0.323 [0.000, 1.200] | Climate Sensitivity (ECS, °C) | 0.011 [0.002, 0.026] |
| 6 | Conflict Scarcity Sensitivity (β₁) | 0.293 [0.000, 1.200] | Fossil/U EROI Exponent (α_f) | 0.007 [0.000, 0.020] |
| 7 | Fossil/U EROI Exponent (α_f) | 0.070 [0.000, 0.669] | Conflict Drift Sensitivity (β₂) | 0.001 [0.000, 0.002] |
| 8 | Geopolitical / Alignment Drift Rate | 0.030 [0.000, 1.004] | Mineral Mining EROI Exp. (α_m) | 0.001 [0.000, 0.001] |
| 9 | Mineral Mining EROI Exp. (α_m) | 0.000 [0.000, 0.000] | Conflict Scarcity Sensitivity (β₁) | 0.000 [0.000, 0.000] |
| 10 | Conflict Drift Sensitivity (β₂) | 0.000 [0.000, 0.000] | Conflict Climate Sensitivity (β₃) | 0.000 [0.000, 0.000] |

---

## 5. Mechanistic Analysis: Why Do the Two Planets Diverge?

1. **Biosphere & Climate Asymmetry:** On **Planet(Human)**, biological food requirements lock ~37% of Earth's ice-free land into agriculture/pasture alongside non-CO₂ agricultural GHGs ($\xi = 1.15$) and phosphorus demand. Even with expanding renewables, the combination of warming ($\Delta T$), waste heat, and land footprint pushes the biosphere past the irreversible mass-extinction threshold ($B < 0.15$) around Year 103.0. By contrast, **Planet(AI)** abandons biological agriculture, rewilding ~30% of Earth's land surface and tapering $\xi$ from $1.15 \to 1.03$, cutting mass-extinction probability dramatically.
2. **The Second Law Embodied-AI Trap (Jevons + Imperfect Recycling):** Despite reaching vastly higher intelligence ($A_{\text{AI}}$), material efficiency, and clean-energy supply — pushing median Cu/Li/REE < 20% out to Year 380 vs. Year 276 on Human — **Planet(AI)** hits that threshold in **100.0%** of runs (vs. 79.8% on Human) and cannot survive past it. Because 8 billion physical humanoid bodies require ongoing hardware/battery replacement under imperfect recycling ($\eta_i \le \eta_{\max} < 1$), mineral exhaustion directly terminates fleet replacement (unlike biological humans, whose bodies self-repair from food) and yields nearly **3× higher cumulative planetary entropy** (**3311** vs. **1158 EJ/K**).
3. **Cooperation vs. Fragmentation:** Cooperative weight-sharing federations on **Planet(AI)** suppress conflict frequency and escalation well below **Planet(Human)**'s climate- and scarcity-driven geopolitical fragmentation, except in high-drift regimes where compute-hoarding rivalries shatter federation alignment. Consequently, **drift rate** ranks as the **#1 Sobol collapse driver on both planets** ($S_T = 0.709$ Human, $0.583$ AI).

---

## 6. Verified Year-0 Real-World Baseline (2026, `baseline_data.json`)

| Quantity | Value (SI / Standard) | Primary Source |
| :--- | :--- | :--- |
| Primary Energy Consumption | 605 EJ/yr (19.17 TW) | [EI Statistical Review 2026](https://www.energyinst.org/statistical-review) / [IEA 2026](https://www.iea.org/reports/global-energy-review-2026) |
| Oil Proved Reserves / Consumption | 9621 EJ / 199 EJ/yr | [OPEC ASB 2026](https://publications.opec.org/ASSETS/assetdb/asb-2026.pdf) |
| Natural Gas Reserves / Consumption | 8345 EJ / 152 EJ/yr | [OPEC ASB 2026](https://publications.opec.org/ASSETS/assetdb/asb-2026.pdf) |
| Coal Reserves / Consumption | 23628 EJ / 166 EJ/yr | [EI / Carbon Brief 2026](https://www.carbonbrief.org/six-charts-show-how-clean-power-was-worlds-largest-source-of-new-energy-in-2025) |
| Uranium Recoverable (<$130/kg / <$260/kg) | 5.9 Mt U / 7.9 Mt U | [OECD-NEA/IAEA Red Book](https://inis.iaea.org/records/345ad-66066/files/Uranium%202024_%20Resources,%20Production%20and%20Demand.pdf?download=1) |
| Renewable Power Capacity / Primary Supply | 5149 GW / 61 EJ/yr | [IRENA 2026](https://www.irena.org/Publications/2026/Mar/Renewable-capacity-statistics-2026) |
| Copper Reserves / Resources / Prod. | 980 / 5600 Mt / 23.0 Mt/yr | [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-copper.pdf) |
| Lithium Reserves / Resources / Prod. | 37 / 150 Mt / 0.29 Mt/yr | [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lithium.pdf) |
| Rare Earths (REO) Reserves / Prod. | 75 Mt / 0.39 Mt/yr | [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf) |
| Iron (Fe) Reserves / Prod. | 87000 Mt / 1600 Mt/yr | [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-iron-ore.pdf) |
| Phosphate Rock Reserves / Prod. | 73000 Mt / 250 Mt/yr | [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-phosphate.pdf) |
| Atmospheric CO₂ / Temp. Anomaly | 429.2 ppm / +1.43 °C | [NOAA GML](https://gml.noaa.gov/ccgg/trends/) / [WMO 2025](https://wmo.int/publication-series/state-of-global-climate/state-of-global-climate-2025) |
| Forest / Agricultural / Arable Land | 4.14e13 / 4.80e13 / 1.40e13 m² | [FAO FRA 2025](https://www.fao.org/newsroom/detail/global-deforestation-slows--but-forests-remain-under-pressure--fao-report-shows/en) / [FAOSTAT](https://www.fao.org/faostat/) |
| Freshwater Withdrawals | 4.00e12 m³/yr (4,000 km³/yr) | [FAO AQUASTAT](https://www.fao.org/aquastat/en/) |
| Wildlife LPI Decline / Nuclear Stockpile | -73% (1970–2020) / 12,187 warheads | [WWF LPR 2024](https://www.worldwildlife.org/news/press-releases/catastrophic-73-decline-in-the-average-size-of-global-wildlife-populations-in-just-50-years-reveals-a-system-in-peril/) / [SIPRI 2026](https://www.sipri.org/media/press-release/2026/increasing-focus-nuclear-weapons-amid-heightened-escalation-risks-new-sipri-yearbook-out-now) |

## 7. Reproducibility & Audit Artifacts

- Codebase: `baseline_data.json`, `physics_sd.py`, `agents_abm.py`, `audit_tests.py`, `run_montecarlo.py`, `sensitivity_sobol.py`, `generate_report.py`.
- Deterministic seeds logged in `results/seed_manifest.json` (`lhs_seed = 20260401`, `human_seed_base = 100000`, `ai_seed_base = 200000`, `sobol_crn_base = 700000`).
- All physics invariants verified before full runs: identical Year-0 initialization, $R_i(t) \ge 0$, $\eta_i(t) < 1$, strictly non-decreasing entropy $S(t+1) \ge S(t)$, biosphere hysteresis lock ($B < 0.15 \Rightarrow B_{\max} \le 0.18$), zero `NaN`/`Inf`.
