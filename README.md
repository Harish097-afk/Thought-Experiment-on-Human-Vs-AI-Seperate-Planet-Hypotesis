# 1,000-Year Dual-Earth Simulation: Planet(Human) vs. Planet(AI)

A comparative planetary-dynamics research suite simulating **two strictly separate, unmixed copies of Earth** over 1,000 years ($t = 0$ to $1000$, annual ticks) initialized identically from verified 2025–2026 global energy, mineral, climate, and biosphere data.

- **Planet(Human):** $8.0 \times 10^9$ biological humans across 12 sovereign regional blocs with standard technology, agriculture/demographics, infrastructure turnover, and geopolitical cooperation or warfare.
- **Planet(AI):** $8.0 \times 10^9$ embodied humanoid AI robots (zero humans) across the same 12 regional blocs with closed-loop self-training, experiential feedback, weight-sharing federations (or alignment drift), and full 2026 scientific knowledge.

> **Fairness Rule:** Both planets share identical Year-0 natural endowments, identical thermodynamic laws, and identical scientific/tech-tree thresholds—no mixed worlds, no magic shortcuts, and no artificial sub-scenarios.

---

## Live Dashboards & Reports

- **Landing Page (GitHub Pages):** [`index.html`](index.html)
- **Experiment 1 — Closed-System Earth:**
  - Interactive Dashboard: [`exp1_closed_system/dashboard.html`](exp1_closed_system/dashboard.html)
  - Comparative Report: [`exp1_closed_system/comparative_report.md`](exp1_closed_system/comparative_report.md) · [`exp1_closed_system/comparative_report.pdf`](exp1_closed_system/comparative_report.pdf)
- **Experiment 2 — Open-System Earth (Substitution, Fusion & Space Expansion):**
  - Interactive Dashboard: [`exp2_open_system/open_dual_earth_dashboard.html`](exp2_open_system/open_dual_earth_dashboard.html)
  - Comparative Report: [`exp2_open_system/open_comparative_report.md`](exp2_open_system/open_comparative_report.md) · [`exp2_open_system/open_comparative_report.pdf`](exp2_open_system/open_comparative_report.pdf)

---

## Executive Results: Closed-System vs. Open-System

Both experiments run **$N = 1,000$ independent Latin Hypercube Sampling (LHS) trajectories per planet** with deterministic seeds and report **95% Wilson Score confidence intervals**.

| Metric | Exp 1: Closed — Human | Exp 1: Closed — AI | Exp 2: Open — Human | Exp 2: Open — AI |
| :--- | :---: | :---: | :---: | :---: |
| **1,000-Yr Sustainable Survival** ($T_c > 1000 \land B(1000) \ge 0.25$) | **0.0%** [0.0%, 0.4%] | **0.0%** [0.0%, 0.4%] | **32.2%** [29.4%, 35.2%] | **99.7%** [99.1%, 99.9%] |
| **Complete Civilizational Collapse** ($T_c \le 1000$) | **83.2%** [80.8%, 85.4%] | **100.0%** [99.6%, 100.0%] | **67.8%** [64.8%, 70.6%] | **0.0%** [0.0%, 0.4%] |
| **Biosphere Mass Extinction** ($B(t) < 0.15$) | **100.0%** (med Yr 103) | **35.5%** (med Yr 324) | **100.0%** (med Yr 92) | **30.5%** (med Yr 142) |
| **Multiple Major Wars** ($\ge 2$) | **98.9%** (mean 11.51, med 9) | **85.5%** (mean 5.03, med 4) | **99.9%** (mean 11.67, med 11) | **97.2%** (mean 11.45, med 7) |
| **Nuclear / Radiological / Cyber Escalation** | **30.3%** [27.5%, 33.2%] | **12.6%** [10.7%, 14.8%] | **30.3%** [27.5%, 33.2%] | **33.0%** [30.2%, 36.0%] |
| **Kessler Orbital-Debris Event** | N/A (closed box) | N/A (closed box) | **28.6%** [25.9%, 31.5%] | **31.5%** [28.7%, 34.4%] |
| **Median Survival Horizon $T_c$** | 650.5 yr | 646.5 yr | 589.5 yr | 1000.0 yr |
| **Yr-1000 Median Biosphere Health $B$** | 0.000 | 0.844 | 0.432 | 0.870 |
| **Yr-1000 Median Development Index $D$** | 0.000 | 0.061 | 2.531 | 4.567 |
| **Top Sobol $S_T$ Drivers (Survival Horizon)** | `drift_rate` (0.709)<br>`recycle_tech_rate` (0.284)<br>`climate_sensitivity_ecs` (0.228) | `drift_rate` (0.583)<br>`recycle_tech_rate` (0.261)<br>`tech_gain_kappa` (0.195) | `tech_gain_kappa` (0.538)<br>`climate_sensitivity_ecs` (0.524)<br>`lifespan_scale` (0.119) | `Var = 0.000` (100% survive across 1,536 Sobol runs) |

### Additional Open-System Highlights (Experiment 2)

- **Shared Tech-Tree Unlock Chronology (Median Year, Unlock Rate):**
  - Material Substitution ($A \ge 1.75$): Human Yr 57 (100.0%) | AI Yr 36 (100.0%)
  - Unconventional Mining ($A \ge 2.40$): Human Yr 96 (96.9%) | AI Yr 59 (100.0%)
  - Commercial Fusion ($A \ge 3.20$): Human Yr 148 (87.1%) | AI Yr 82 (100.0%)
  - Space Mining ($A \ge 4.20$): Human Yr 227 (77.9%) | AI Yr 106.5 (100.0%)
  - Orbital Heat Rejection ($A \ge 5.50$): Human Yr 326 (69.0%) | AI Yr 132 (99.9%)
  - Active Eco-Restoration ($A \ge 6.50$): Human Yr 398 (61.6%) | AI Yr 151 (99.6%)
- **Additional Sobol $S_T$ Drivers (Experiment 2):**
  - Development Index $D(1000)$: Human — `tech_gain_kappa` (0.520), `lifespan_scale` (0.357), `space_cost_barrier` (0.120); AI — `space_cost_barrier` (0.568), `tech_gain_kappa` (0.283), `lifespan_scale` (0.150).
  - Biosphere Health $B(1000)$: Human — `tech_gain_kappa` (0.819), `lifespan_scale` (0.312), `climate_sensitivity_ecs` (0.218); AI — `tech_gain_kappa` (0.832), `climate_sensitivity_ecs` (0.581), `lifespan_scale` (0.155).
- **Why Escaping the Closed Box Flips the Verdict:** In a closed Earth (Experiment 1), imperfect recycling ($\eta_{\max} < 1$) and finite Cu/Li/REE reserves bind *both* planets to **0.0%** sustainable survival—AI preserves a healthier biosphere via farmland rewilding, yet still hits 100.0% collapse as mineral exhaustion halts body/hardware replacement. When both planets gain equal access to material substitution, unconventional extraction, fusion, lunar/asteroid mining, and orbital waste-heat rejection (Experiment 2), **technology velocity (`tech_gain_kappa`)** determines who escapes before peak climate and resource stress locks in biosphere collapse: AI unlocks space mining and eco-restoration 2–3× earlier, jumping to **99.7%** sustainable survival, while Human civilization reaches **32.2%**.

*(Note on escalation counts in Experiment 2: Human 30.3% and AI 33.0% are similar because 67.8% of Human runs collapse before Year 1,000, reducing cumulative orbital-era exposure relative to AI's 100% 1,000-year survival.)*

---

## Repository Structure

```text
.
├── index.html                           # Lightweight GitHub Pages landing page
├── README.md                            # Project documentation and comparison summary
├── requirements.txt                     # Pure Python 3.12+ stdlib note (no PyPI deps)
├── .gitignore
├── exp1_closed_system/                  # Experiment 1: Closed-Earth SD + ABM + MC + Sobol
│   ├── baseline_data.json               # Verified 2025–2026 SI baseline + source URLs
│   ├── physics_sd.py                    # Layer 1 closed-system thermodynamics & biosphere
│   ├── agents_abm.py                    # Layer 2 12-bloc geopolitical & federation ABM
│   ├── audit_tests.py                   # Physics invariants & smoke-test suite
│   ├── run_montecarlo.py                # Layer 3 LHS Monte Carlo (N = 1,000/planet)
│   ├── sensitivity_sobol.py             # Joe–Kuo QMC Sobol GSA + bootstrap CIs
│   ├── build_dashboard.py               # Interactive HTML dashboard builder
│   ├── generate_report.py               # Markdown, print HTML, and PDF report generator
│   ├── dashboard.html                   # Standalone interactive dashboard
│   ├── comparative_report.md            # Full comparative report (Markdown)
│   ├── comparative_report.pdf           # Print-ready comparative report (PDF)
│   ├── comparative_report_print.html    # Print HTML source for PDF rendering
│   └── results/
│       ├── seed_manifest.json
│       ├── mc_summary.json
│       ├── sobol_results.json
│       └── dashboard_data.json
└── exp2_open_system/                    # Experiment 2: Open-System SD + ABM + MC + Sobol
    ├── baseline_data.json               # Verified 2025–2026 SI + Al, UN WPP, NEA/lunar data
    ├── physics_open_sd.py               # Layer 1 open-system SD, substitution & space heat
    ├── agents_abm.py                    # Layer 2 12-bloc ABM, demographics & orbital race
    ├── audit_tests.py                   # Open-system physics invariants & smoke-test suite
    ├── run_montecarlo.py                # Layer 3 LHS Monte Carlo (N = 1,000/planet)
    ├── sensitivity_sobol.py             # Joe–Kuo QMC Sobol GSA + bootstrap CIs
    ├── build_dashboard.py               # Interactive HTML dashboard builder
    ├── generate_report.py               # Markdown, print HTML, and PDF report generator
    ├── open_dual_earth_dashboard.html   # Standalone interactive dashboard
    ├── open_comparative_report.md       # Full comparative report (Markdown)
    ├── open_comparative_report.pdf      # Print-ready comparative report (PDF)
    ├── open_comparative_report_print.html
    └── results/
        ├── seed_manifest.json
        ├── mc_summary.json
        ├── sobol_results.json
        └── dashboard_data.json
```

---

## Mathematical Architecture

1. **Layer 1 — System Dynamics (Physics, Thermodynamics & Biosphere):**
   - Finite-stock depletion with Second-Law imperfect recycling ($\eta_i(t) \le \eta_{\max} < 1$) and declining EROI ($\text{EROI}_i(t) = \max(1.05, \text{EROI}_{i,0} f_i(t)^{\alpha_i})$).
   - Strictly non-decreasing entropy ($S(t+1) \ge S(t)$), thermalizing primary energy into waste heat $Q_{\text{waste}}(t)$ (split into terrestrial $Q_{\text{bio}}$ and radiated $Q_{\text{space}}$ in Experiment 2).
   - Biosphere health $B(t) \in [0, 1]$ with mass-extinction hysteresis ($B(t) < 0.15 \implies B_{\max} \le 0.18$, partially relaxable only under sustained `A_eco` restoration in Experiment 2).
   - Experiment 2 adds shared tech-tree milestones (`A_sub`, `A_unconv`, `A_fus`, `A_space`, `A_rad`, `A_eco`), biological demographic transition on Planet(Human), and separate physical-body ($P_{\text{body}}$) vs. cognitive-mind ($N_{\text{mind}}$) tracking with dynamic consolidation on Planet(AI).
2. **Layer 2 — 12-Bloc Agent-Based Model (ABM):**
   - Partitions each planet into $M = 12$ regional blocs sharing global climate/biosphere while managing local reserves, energy, capital, and diplomatic/alignment drift $\sigma_{uv}(t)$.
   - Pairwise conflict hazard $\lambda_{uv}(t) = \lambda_0 \exp(\beta_1 \text{Scarcity}_{uv} + \beta_2 \sigma_{uv} + \beta_3 \Delta T)$, modeling trade, federations/weight-sharing, scarcity wars, nuclear/radiological/cyber escalation, and (in Experiment 2) orbital chokepoint/Kessler debris shocks.
3. **Layer 3 — Ensemble Uncertainty & Sensitivity:**
   - **Latin Hypercube Sampling (LHS)** across uncertain physical, technological, lifespan, and geopolitical parameters ($N = 1,000$ runs/planet with logged deterministic seeds).
   - **Kaplan–Meier Civilizational Survivorship** $\hat{S}_{\text{civ}}(t)$, **Sustainable Development Index** $D(t)$ (geometric mean), and **95% Wilson Score CIs**.
   - **Sobol Global Sensitivity Analysis** (first-order $S_1$ and total-order $S_T$ indices via Joe–Kuo QMC sequences with bootstrap confidence intervals).

---

## Reproducing Locally

Both experiments use **pure Python 3.12+ standard library** (no third-party PyPI installs needed). Headless PDF generation optionally uses `/usr/bin/google-chrome` or Chromium.

### Experiment 1 — Closed-System Simulation

```bash
cd exp1_closed_system
python3 audit_tests.py          # Verify Year-0 parity, thermodynamics, and zero NaN/Inf
python3 run_montecarlo.py       # Run 1,000 LHS trajectories per planet -> results/
python3 sensitivity_sobol.py    # Compute Sobol S1 / ST indices -> results/sobol_results.json
python3 build_dashboard.py      # Rebuild dashboard.html
python3 generate_report.py      # Rebuild comparative_report.md, print HTML, and PDF
```

### Experiment 2 — Open-System Simulation

```bash
cd exp2_open_system
python3 audit_tests.py          # Verify open-system physics invariants & 50-run calibration
python3 run_montecarlo.py       # Run 1,000 LHS trajectories per planet -> results/
python3 sensitivity_sobol.py    # Compute Sobol S1 / ST indices -> results/sobol_results.json
python3 build_dashboard.py      # Rebuild open_dual_earth_dashboard.html
python3 generate_report.py      # Rebuild open_comparative_report.md, print HTML, and PDF
```

---

## Data Sources

Year-0 (2025–2026) baseline figures and source URLs are documented directly inside [`exp1_closed_system/baseline_data.json`](exp1_closed_system/baseline_data.json) and [`exp2_open_system/baseline_data.json`](exp2_open_system/baseline_data.json), drawing from IEA, EIA, OPEC, IRENA, OECD-NEA, USGS Mineral Commodity Summaries, NOAA, WMO, UN FAO, WWF, UN WPP, SIPRI, and peer-reviewed space-resource/launch-cost studies.
