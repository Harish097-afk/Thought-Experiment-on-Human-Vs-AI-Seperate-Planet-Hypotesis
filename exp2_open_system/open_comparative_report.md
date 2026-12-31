# 1,000-Year Open-System Dual-Earth Simulation: Planet(Human) vs. Planet(AI)

**Ensemble:** N = 1,000 LHS trajectories per planet (1,000 annual ticks, deterministic LHS seed `20260402`)  
**Global Sensitivity:** Joe–Kuo 20D Sobol QMC, N_s = 128 (1,536 runs/planet, CRN seed `800000`, 500 bootstrap resamples)  
**Strict Comparison:** Direct 1-to-1 comparison between **Planet(Human)** and **Planet(AI)** only — identical Year-0 (2026) Earth baseline, identical laws of physics, and identical scientific tech-tree thresholds.

---

## 1. Executive Verdict: Does Escaping the Closed-Earth Box Unlock 1,000-Year Survival?

- **Planet(AI):** Opening the system to material substitution, seawater/deep-crust extraction, fusion, lunar/asteroid space mining, and orbital waste-heat rejection yields **99.7%** 1,000-year sustainable survival (`99.7% [99.1%, 99.9%]`), with civilizational collapse in **0.0%** (`0.0% [0.0%, 0.4%]`).
- **Planet(Human):** Under the exact same physics and open-ended tech tree, Human civilization reaches **32.2%** 1,000-year sustainable survival (`32.2% [29.4%, 35.2%]`) and collapses in **67.8%** (`67.8% [64.8%, 70.6%]`).
- **Why the gap persists even with identical physics:** Planet(AI) unlocks all six open-system milestones roughly **2–3× earlier** than Planet(Human) (e.g., Space Mining at median **Yr 106.5** vs. **Yr 227.0**, Active Eco Restoration at **Yr 151.0** vs. **Yr 398.0**), allowing it to offload heat and mining before terrestrial biosphere collapse locks in. Conversely, Planet(Human) peaks near **12.10 B** humans, faces universal biosphere extinction (**100.0%** vs. **30.5%**), and undergoes demographic contraction once warming and early wars suppress fertility below replacement. Nuclear/radiological escalation rates are comparable (**30.3%** Human vs. **33.0%** AI; Kessler events **28.6%** vs. **31.5%**), because Planet(AI) remains intact across all 1,000 years of orbital exposure whereas 67.8% of Human runs collapse earlier.

---

## 2. Executive 1-to-1 Comparison Table (*N* = 1,000/planet, 95% Wilson CIs)

| Metric | Planet(Human) | Planet(AI) |
| :--- | :--- | :--- |
| **Multiple Major Wars (≥ 2)** | 99.9% [99.4%, 100.0%] | 97.2% [96.0%, 98.1%] |
| **Major War Count (Mean / Med [IQR])** | 11.67 / 11 [8–14] | 11.45 / 7 [5–11] |
| **Nuclear / Radiological Escalation** | 30.3% [27.5%, 33.2%] | 33.0% [30.2%, 36.0%] |
| **Kessler Orbital-Debris Event** | 28.6% [25.9%, 31.5%] | 31.5% [28.7%, 34.4%] |
| **Complete Civilizational Collapse (T_c ≤ 1000)** | 67.8% [64.8%, 70.6%] | 0.0% [0.0%, 0.4%] |
| **Biosphere Mass Extinction (B < 0.15)** | 100.0% [99.6%, 100.0%] | 30.5% [27.7%, 33.4%] |
| **1,000-Year Sustainable Survival** | 32.2% [29.4%, 35.2%] | 99.7% [99.1%, 99.9%] |
| **Voluntary Body Consolidation (AI)** | — | 100.0% [99.6%, 100.0%] |
| **Median Survival Horizon (T_c) [IQR]** | 589.5 yr [367–1000] | 1000.0 yr [1000–1000] |
| **Survivorship S_civ (Yr 100 / 250 / 500 / 1000)** | 100.0% / 96.5% / 56.1% / 32.2% | 100.0% / 100.0% / 100.0% / 100.0% |
| **Peak Population / Bodies (Median)** | 12.10 B | 34.00 B bodies (180.0 B minds) |
| **Year-1000 Pop / Bodies / Minds (Median)** | 0.34 B | 34.00 B bodies / 180.0 B minds |
| **Year-1000 Tech Level A(1000) (Median)** | 8.12 | 19.50 |
| **Year-1000 Biosphere B(1000) (Median)** | 0.432 | 0.870 |
| **Year-1000 Open-System Dev. Index D(1000)** | 2.531 (P90 3.749) | 4.567 (P90 5.817) |
| **Year-1000 Warming ΔT(1000) (Median)** | 0.02 °C (peak 4.27 °C) | 0.01 °C (peak 3.69 °C) |
| **Year-1000 Heat Split Q_bio / Q_space (TW)** | 6.9 / 29.9 TW | 6.5 / 70.0 TW |
| **Year-1000 K_orb & Space Mining M_space** | 6.39× K₀ · 441.8 Mt/yr | 13.97× K₀ · 628.8 Mt/yr |
| **Total Open-System Entropy S_total(1000)** | 3,235 EJ/K | 5,885 EJ/K |

---

## 3. Shared Open-Ended Tech-Tree Unlock Chronology

| Milestone Threshold | Planet(Human) (% · Med Yr [IQR]) | Planet(AI) (% · Med Yr [IQR]) |
| :--- | :--- | :--- |
| **Abundant-Material Substitution & Synth. Food (A ≥ 1.75)** | 100.0% · Yr 57.0 [IQR 47–75] | 100.0% · Yr 36.0 [IQR 29–47] |
| **Deep-Crust & Seawater Mining (A ≥ 2.40)** | 96.9% · Yr 96.0 [IQR 80–133] | 100.0% · Yr 59.0 [IQR 49–75] |
| **Commercial Fusion & High-Eff. Recycling (A ≥ 3.20)** | 87.1% · Yr 148.0 [IQR 118–238] | 100.0% · Yr 82.0 [IQR 68–105] |
| **Lunar/NEA Space Mining & Orbital Solar (A ≥ 4.20)** | 77.9% · Yr 227.0 [IQR 173–359] | 100.0% · Yr 106.5 [IQR 89–139] |
| **Off-Planet Compute & Space Heat Rejection (A ≥ 5.50)** | 69.0% · Yr 326.0 [IQR 245–484] | 99.9% · Yr 132.0 [IQR 110–178] |
| **Active Eco Restoration & Carbon Drawdown (A ≥ 6.50)** | 61.6% · Yr 398.0 [IQR 304–556] | 99.6% · Yr 151.0 [IQR 126–204] |

---

## 4. Tipping-Point Chronology

| Tipping Point | Planet(Human) | Planet(AI) |
| :--- | :--- | :--- |
| **Warming ≥ +2.0 °C** | 100.0% · Yr 23.0 [IQR 16–34] | 100.0% · Yr 37.0 [IQR 21–58] |
| **Warming ≥ +3.0 °C** | 95.2% · Yr 58.0 [IQR 44–83] | 75.7% · Yr 76.0 [IQR 64–94] |
| **First Major War** | 100.0% · Yr 59.0 [IQR 26–101] | 99.6% · Yr 73.0 [IQR 31–122] |
| **First Nuclear / Radiological Escalation** | 30.3% · Yr 206.0 [IQR 152–342] | 33.0% · Yr 202.0 [IQR 141–348] |
| **First Kessler Orbital-Debris Event** | 28.6% · Yr 221.0 [IQR 163–358] | 31.5% · Yr 209.0 [IQR 152–378] |
| **Biosphere Mass Extinction (B < 0.15)** | 100.0% · Yr 92.0 [IQR 83–106] | 30.5% · Yr 142.0 [IQR 130–159] |
| **Cu / Li / REE < 20% Remaining** | 0.0% (0/1,000) | 0.0% (0/1,000) |
| **Fossil Composite < 20% Remaining** | 100.0% · Yr 93.0 [IQR 90–96] | 68.9% · Yr 106.0 [IQR 102–114] |
| **Civilizational Collapse (Tc)** | 67.8% · Yr 418.0 [IQR 327–594] | 0.0% (0/1,000) |

---

## 5. Sobol Global Sensitivity Analysis (Top Drivers by Total-Order S_T)

### Survival Horizon (T_c / 1000)
- Output variance: **Human Var = 0.08084** (mean `0.633`, sum S₁ = `0.946`, sum S_T = `1.222`) · **AI Var = 0.00000** (mean `1.000`, sum S₁ = `0.000`, sum S_T = `0.000`).

| Rank | Planet(Human) Top Driver (S₁ / S_T [95% CI]) | Planet(AI) Top Driver (S₁ / S_T [95% CI]) |
| :--- | :--- | :--- |
| 1 | Tech / AI Gain (κ) (`0.362` / `0.538` [0.40, 0.71]) | Fossil/U EROI Exp. (αf) (`0.000` / `0.000` [0.00, 0.00]) |
| 2 | Climate Sensitivity (ECS) (`0.373` / `0.524` [0.39, 0.68]) | Mining EROI Exp. (αm) (`0.000` / `0.000` [0.00, 0.00]) |
| 3 | Lifespan Scale (τ) (`0.079` / `0.119` [0.07, 0.19]) | Climate Sensitivity (ECS) (`0.000` / `0.000` [0.00, 0.00]) |
| 4 | Space Cost Barrier (`0.051` / `0.024` [0.01, 0.05]) | Recycling R&D Rate (`0.000` / `0.000` [0.00, 0.00]) |
| 5 | Geo / Align. Drift Rate (`0.076` / `0.012` [0.00, 0.03]) | Lifespan Scale (τ) (`0.000` / `0.000` [0.00, 0.00]) |

### Year-1000 Open-System Development Index D(1000)
- Output variance: **Human Var = 2.02976** (mean `2.065`, sum S₁ = `0.886`, sum S_T = `1.130`) · **AI Var = 0.86078** (mean `4.567`, sum S₁ = `1.367`, sum S_T = `1.275`).

| Rank | Planet(Human) Top Driver (S₁ / S_T [95% CI]) | Planet(AI) Top Driver (S₁ / S_T [95% CI]) |
| :--- | :--- | :--- |
| 1 | Tech / AI Gain (κ) (`0.466` / `0.520` [0.39, 0.67]) | Space Cost Barrier (`0.748` / `0.568` [0.43, 0.71]) |
| 2 | Lifespan Scale (τ) (`0.218` / `0.357` [0.25, 0.48]) | Tech / AI Gain (κ) (`0.365` / `0.283` [0.21, 0.39]) |
| 3 | Space Cost Barrier (`0.122` / `0.120` [0.08, 0.17]) | Lifespan Scale (τ) (`0.068` / `0.150` [0.11, 0.21]) |
| 4 | Climate Sensitivity (ECS) (`0.053` / `0.111` [0.07, 0.16]) | Geo / Align. Drift Rate (`0.112` / `0.140` [0.09, 0.21]) |
| 5 | Geo / Align. Drift Rate (`0.000` / `0.017` [0.01, 0.03]) | Climate Sensitivity (ECS) (`0.000` / `0.131` [0.09, 0.18]) |

### Year-1000 Biosphere Health B(1000)
- Output variance: **Human Var = 0.03748** (mean `0.279`, sum S₁ = `0.774`, sum S_T = `1.430`) · **AI Var = 0.04366** (mean `0.731`, sum S₁ = `1.315`, sum S_T = `1.843`).

| Rank | Planet(Human) Top Driver (S₁ / S_T [95% CI]) | Planet(AI) Top Driver (S₁ / S_T [95% CI]) |
| :--- | :--- | :--- |
| 1 | Tech / AI Gain (κ) (`0.565` / `0.819` [0.65, 1.01]) | Tech / AI Gain (κ) (`0.743` / `0.832` [0.67, 1.04]) |
| 2 | Lifespan Scale (τ) (`0.111` / `0.312` [0.20, 0.46]) | Climate Sensitivity (ECS) (`0.103` / `0.581` [0.39, 0.76]) |
| 3 | Climate Sensitivity (ECS) (`0.042` / `0.218` [0.13, 0.32]) | Lifespan Scale (τ) (`0.008` / `0.155` [0.07, 0.25]) |
| 4 | Geo / Align. Drift Rate (`0.000` / `0.051` [0.01, 0.10]) | Space Cost Barrier (`0.253` / `0.150` [0.06, 0.24]) |
| 5 | Space Cost Barrier (`0.019` / `0.022` [0.00, 0.05]) | Geo / Align. Drift Rate (`0.136` / `0.107` [0.03, 0.20]) |

### Year-1000 Tech / AI Level A(1000)
- Output variance: **Human Var = 16.26281** (mean `8.335`, sum S₁ = `1.057`, sum S_T = `1.060`) · **AI Var = 4.76309** (mean `18.574`, sum S₁ = `0.297`, sum S_T = `1.291`).

| Rank | Planet(Human) Top Driver (S₁ / S_T [95% CI]) | Planet(AI) Top Driver (S₁ / S_T [95% CI]) |
| :--- | :--- | :--- |
| 1 | Tech / AI Gain (κ) (`0.809` / `0.754` [0.60, 0.91]) | Tech / AI Gain (κ) (`0.227` / `0.677` [0.43, 1.08]) |
| 2 | Lifespan Scale (τ) (`0.144` / `0.175` [0.13, 0.23]) | Geo / Align. Drift Rate (`0.000` / `0.423` [0.25, 0.67]) |
| 3 | Climate Sensitivity (ECS) (`0.071` / `0.101` [0.07, 0.14]) | Lifespan Scale (τ) (`0.000` / `0.107` [0.06, 0.15]) |
| 4 | Space Cost Barrier (`0.019` / `0.021` [0.01, 0.03]) | Space Cost Barrier (`0.002` / `0.049` [0.02, 0.09]) |
| 5 | Geo / Align. Drift Rate (`0.009` / `0.008` [0.00, 0.01]) | Climate Sensitivity (ECS) (`0.000` / `0.034` [0.02, 0.06]) |

---

## 6. Mechanistic Interpretation & Key Differences from Closed-Earth Constraints

1. **Escaping the Second Law Mineral Cliff:** Allowing material substitution (C/Si/Fe/Al replacing Cu/Li/REE), seawater/deep-crust extraction, and lunar/NEA space mining eliminates the closed-Earth turnover death spiral that caused 100% collapse of Planet(AI) inside 1,000 years under fixed reserves. Total open-system entropy S_total(t) strictly increases on both planets, but heat rejected off-world at T_rad ≈ 380 K no longer forces Earth's troposphere.
2. **Tech Velocity vs. Biosphere Hysteresis Race:** The decisive survival variable is whether a civilization unlocks `A_space`, `A_rad`, and `A_eco` before warming, agricultural land use, and nuclear/radiological war push B(t) below the 0.15 mass-extinction threshold. Active restoration (`A ≥ A_eco`) can partially relax the hysteresis lock up to `B_max ≤ 0.45`, but cannot undo permanent biodiversity loss.
3. **Orbital Chokepoints & Kessler Syndrome:** Even in open-system space economies, high diplomatic/alignment drift triggers orbital rivalries and anti-satellite escalations during nuclear crises, inflicting Kessler debris shocks that damage K_orb and temporarily choke off space mining and orbital solar power.
4. **Demographic Inertia on Planet(Human):** Biological humans experience a multi-decade demographic transition; birth rates fall as technology rises while early wars, soot pulses, and biosphere degradation spike mortality—causing many Human trajectories to lose population momentum before reaching `A_space`/`A_eco`.

---

## 7. Verified Year-0 Data Sources (2025–2026 SI Baseline)

- **Primary Energy & Fossils:** Energy Institute Statistical Review / IEA 2026 (`605 EJ/yr`, `19.17 TW`), OPEC ASB 2026 (`9,621 EJ` oil, `8,345 EJ` gas), coal (`23,628 EJ`), OECD-NEA/IAEA Red Book (`5.9 Mt U <$130/kg`), IRENA 2026 (`5,149 GW` renewables).
- **Critical & Abundant Minerals:** USGS Mineral Commodity Summaries 2026 (`Cu 980 Mt`, `Li 37 Mt`, `REE 75 Mt`, `Si 50,000 Mt`, `Fe 87,000 Mt`, `Bauxite 29,000 Mt / 74 Mt/yr primary Al`, `P 73,000 Mt`).
- **Off-World & Launch Costs:** Cambridge/PNAS Nexus 2026 (`$3,868/kg` 2025 avg LEO cost, `$273/kg` 2040 forecast, `4,900 t/yr`); Chennamangalam et al. (2025, `arXiv:2508.03025v1`) / Elvis (2014) NEA & lunar crater estimates.
- **Unconventional Extraction Bounds:** Stanford PH240 2026 & MDPI Resources (`Cu 50 → 447+ GJ/t`, seawater `Li ~450 GJ/t`, seawater `U ~60,000 GJ/t`).
- **Climate, Biosphere & Demographics:** NOAA GML (`429.2 ppm CO₂`), WMO 2025 (`+1.43 °C`), FAO FRA 2025 / FAOSTAT / AQUASTAT, WWF LPR 2024 (`-73% LPI`), UN WPP 2024/2026 (`TFR 2.25`, `CBR 16.3/1,000`, `CDR 7.8/1,000`), SIPRI Yearbook 2026 (`12,187 warheads`).

Full machine-readable sources and URLs are logged in `baseline_data.json`.
