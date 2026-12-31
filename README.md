<div align="center">

# 🌍🤖 1,000-Year Dual-Earth Thought Experiment
### *Planet(Human) vs. Planet(AI) — Closed Planetary Box vs. Open Solar-System Economy*

[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb.svg)](LICENSE)
[![Python 3.12+ Stdlib](https://img.shields.io/badge/Python-3.12%2B%20Pure%20Stdlib-0d9488.svg)](requirements.txt)
[![Dependencies](https://img.shields.io/badge/PyPI%20Dependencies-0%20(Zero%20Supply--Chain%20Risk)-16a34a.svg)](SECURITY.md)
[![Monte Carlo](https://img.shields.io/badge/Monte%20Carlo-4%2C000%20Trajectories%20(4%20%C3%97%201%2C000)-7c3aed.svg)](#3-executive-comparison-matrix)
[![Sensitivity](https://img.shields.io/badge/Sobol%20GSA-Joe--Kuo%20QMC%20%2B%20Bootstrap%20CIs-d97706.svg)](#5-interactive-deep-dives-click-to-expand)
[![Security](https://img.shields.io/badge/Security-CSP%20Locked%20%26%20Audited-059669.svg)](SECURITY.md)

**[🚀 Interactive Landing Page](index.html)** · **[📊 Exp 1 Dashboard (Closed)](exp1_closed_system/dashboard.html)** · **[🛰️ Exp 2 Dashboard (Open)](exp2_open_system/open_dual_earth_dashboard.html)** · **[📄 Exp 1 PDF](exp1_closed_system/comparative_report.pdf)** · **[📄 Exp 2 PDF](exp2_open_system/open_comparative_report.pdf)**

---

**Quick Jump:**
[Description & Hypothesis](#1-project-description--the-separate-planet-hypothesis) ·
[Interactive Architecture](#2-interactive-system-architecture) ·
[Executive Matrix](#3-executive-comparison-matrix) ·
[Why the Verdict Flips](#4-mechanistic-explanation-why-the-verdict-flips) ·
[Interactive Deep-Dives](#5-interactive-deep-dives-click-to-expand) ·
[Reproduce Locally](#6-reproducing-locally) ·
[Security & License](#7-security-audit--mit-license)

</div>

---

## 1. Project Description & The Separate-Planet Hypothesis

Most debates about long-term human and artificial intelligence futures mix both species on the same planet—confounding **thermodynamic and ecological limits** with **human–AI conflict or displacement**. If a mixed civilization collapses or flourishes, is it because of biology, machine self-improvement, Second-Law mineral dispersion, or inter-species rivalry?

This repository isolates those forces cleanly through a **Pure Two-Planet Protocol**:

1. **Clone Earth in Year 0 (2026):** Start two **strictly separate, unmixed copies of Earth** with identical verified 2025–2026 fossil reserves, critical minerals, renewable capacity, atmospheric $\text{CO}_2$ ($424\text{ ppm}$), warming ($\Delta T = +1.35\,^\circ\text{C}$), non-human biosphere health, and 12 regional geopolitical blocs.
2. **Place $8.0 \times 10^9$ inhabitants on each copy:**
   - **🟦 Planet(Human):** $8.0$ billion biological humans across 12 sovereign regional blocs with biological fertility/mortality (demographic transition), agriculture and land-use footprint, standard scientific R&D, infrastructure depreciation ($\tau \approx 24\text{--}30\text{ yr}$), trade, diplomacy, and emergent warfare.
   - **🟩 Planet(AI):** $8.0$ billion embodied humanoid AI robots (**zero humans**) initialized at present-day (2026) AI intelligence and full human scientific knowledge. Equipped with closed-loop **self-training, experiential feedback, and autonomous R&D**—requiring no biological food (freeing agricultural land to rewild), *but* requiring continuous electricity, thermal heat rejection, spare parts, and periodic hardware/battery replacement bounded by real thermodynamics and physical lab latency.
3. **Test two physical boundary conditions over 1,000 annual ticks ($t = 0 \dots 1000$):**
   - **Experiment 1 ([`exp1_closed_system/`](exp1_closed_system/)) — The Closed Planetary Box:** Finite terrestrial crust reserves only, Second-Law imperfect recycling ($\eta_i(t) \le \eta_{\max} < 1$), declining EROI, and zero off-world escape.
   - **Experiment 2 ([`exp2_open_system/`](exp2_open_system/)) — The Open Solar-System Economy:** Both planets share the **exact same 6-stage scientific tech tree**—allowing either civilization, once its capability $A(t)$ and capital cross physical thresholds, to unlock abundant-element material substitution ($\text{C/Si/Fe/Al}$ replacing $\text{Cu/Li/REE}$, plus synthetic food), seawater/deep-crust mining, commercial nuclear fusion, lunar/Near-Earth Asteroid (NEA) space mining, orbital waste-heat rejection, and active ecological restoration.

> [!IMPORTANT]
> **Strict Fairness & Zero-Shortcut Rule:** Both planets obey identical governing equations of physics, identical Year-0 endowments (`baseline_data.json`), and identical tech-tree unlock thresholds ($A_{\text{sub}}=1.75$ through $A_{\text{eco}}=6.50$). On Planet(AI) in Experiment 2, physical bodies $P_{\text{body}}(t)$ and active cognitive minds $N_{\text{mind}}(t)$ are tracked separately so voluntary consolidation into high-efficiency terrestrial/orbital compute is never falsely counted as civilizational collapse.

---

## 2. Interactive System Architecture

*(Use GitHub's built-in diagram controls in the corner of each Mermaid panel to zoom and pan.)*

### A. Three-Layer Hybrid Simulation Engine

```mermaid
flowchart TB
    B0["Verified 2025-2026 Baseline (baseline_data.json)<br/>IEA / OPEC / USGS / NOAA / WMO / FAO / WWF / UN WPP / SIPRI"]
    B0 --> PH["Planet(Human) Year 0<br/>8.0B Humans across 12 Regional Blocs"]
    B0 --> PAI["Planet(AI) Year 0<br/>8.0B Humanoid AI Units across 12 Regional Blocs"]

    subgraph L1["Layer 1: System Dynamics (Global Physics & Thermodynamics)"]
        SD1["Resource Depletion & Imperfect Recycling (eta < eta_max < 1)"]
        SD2["Declining Terrestrial EROI vs. Clean / Fusion / Orbital Energy"]
        SD3["Second-Law Entropy S(t+1) >= S(t) & Waste Heat (Q_bio + Q_space)"]
        SD4["Climate Anomaly dT(t) & Biosphere B(t) with Hysteresis (B < 0.15)"]
    end

    subgraph L2["Layer 2: 12-Bloc Agent-Based Model (Annual Game-Theoretic Ticks)"]
        ABM1["6-Way Bloc Allocation: Maintenance, Capital, R&D, Space, Eco, Defense"]
        ABM2["Trade & Federations (Treaties / AI Weight-Sharing) vs. Drift sigma_uv(t)"]
        ABM3["Conflict Hazard lambda_uv(t): Scarcity Wars, Nuclear/Cyber & Kessler Debris"]
    end

    subgraph L3["Layer 3: Uncertainty & Global Sensitivity"]
        MC1["Latin Hypercube Ensemble: N = 1,000 Runs / Planet (Deterministic Seeds)"]
        MC2["Kaplan-Meier Survivorship S_civ(t), Dev Index D(t) & 95% Wilson CIs"]
        MC3["Joe-Kuo Quasi-Monte Carlo Sobol GSA (S1 & ST + Bootstrap CIs)"]
    end

    PH --> L1
    PAI --> L1
    L1 <--> L2
    L2 --> L3
```

### B. Causal Divergence Map: Closed Box vs. Open Solar System

```mermaid
flowchart LR
    subgraph EXP1["Experiment 1: Closed Planetary Box"]
        C1["Imperfect Recycling (6-16% Virgin Loss/yr)"] --> C2["Cu / Li / REE Exhaustion<br/>Human Yr 276.5 | AI Yr 380.0"]
        H1["Human Ag Footprint (~37%+ Land) + Warming"] --> H2["100.0% Biosphere Extinction (Med Yr 103)"]
        A1["AI Farmland Rewilding (Zero Bio Food)"] --> A2["64.5% Avoid Extinction (Med Final B = 0.844)"]
        C2 --> OUT1["0.0% 1,000-Yr Sustainable Survival on BOTH Planets<br/>(Human 83.2% Collapse | AI 100.0% Fleet Collapse)"]
        H2 --> OUT1
        A2 --> C2
    end

    subgraph EXP2["Experiment 2: Open Solar-System Economy"]
        O1["Shared 6-Stage Tech Tree<br/>(Subst -> Unconv -> Fusion -> Space -> Radiators -> Eco)"]
        O1 --> OH["Human R&D + Demographic Transition (Peak 12.10B)<br/>Space Yr 227 | Eco Yr 398 (After Yr 92 Bio Bottleneck)"]
        O1 --> OAI["AI Closed-Loop Self-Training + Lab Latency<br/>Space Yr 106.5 | Radiators Yr 132 | Eco Yr 151"]
        OH --> OUTH["Planet(Human): 32.2% Sustainable Survival<br/>(67.8% Collapse; Survivors Restore B = 0.432)"]
        OAI --> OUTAI["Planet(AI): 99.7% Sustainable Survival<br/>(0.0% Collapse; 70 TW Space Heat; B = 0.870; 180B Minds)"]
    end
```

---

## 3. Executive Comparison Matrix

All outcome probabilities are computed across **$N = 1,000$ independent LHS runs per planet** ($4,000$ primary trajectories plus $5,632$ Sobol QMC trajectories) with **95% Wilson Score confidence intervals**.

| Outcome / Metric ($t = 0 \dots 1000$) | Exp 1: Closed — Human | Exp 1: Closed — AI | Exp 2: Open — Human | Exp 2: Open — AI |
| :--- | :---: | :---: | :---: | :---: |
| **1,000-Yr Sustainable Survival**<br>($T_c > 1000 \land B(1000) \ge 0.25$) | `░░░░░░░░░░` **0.0%**<br>*[0.0%, 0.4%]* | `░░░░░░░░░░` **0.0%**<br>*[0.0%, 0.4%]* | `███░░░░░░░` **32.2%**<br>*[29.4%, 35.2%]* | `██████████` **99.7%**<br>*[99.1%, 99.9%]* |
| **Complete Civilizational Collapse**<br>($T_c \le 1000$) | `████████░░` **83.2%**<br>*[80.8%, 85.4%]* | `██████████` **100.0%**<br>*[99.6%, 100.0%]* | `███████░░░` **67.8%**<br>*[64.8%, 70.6%]* | `░░░░░░░░░░` **0.0%**<br>*[0.0%, 0.4%]* |
| **Biosphere Mass Extinction**<br>($\min_t B(t) < 0.15$) | `██████████` **100.0%**<br>*Med Yr 103 [93–114]* | `████░░░░░░` **35.5%**<br>*Med Yr 324 [275–374]* | `██████████` **100.0%**<br>*Med Yr 92 [83–106]* | `███░░░░░░░` **30.5%**<br>*Med Yr 142 [130–159]* |
| **Multiple Major Wars** ($\ge 2$) | **98.9%**<br>*Mean 11.51 · Med 9* | **85.5%**<br>*Mean 5.03 · Med 4* | **99.9%**<br>*Mean 11.67 · Med 11* | **97.2%**<br>*Mean 11.45 · Med 7* |
| **Nuclear / Radiological / Cyber Escalation** | **30.3%** *[27.5%, 33.2%]* | **12.6%** *[10.7%, 14.8%]* | **30.3%** *[27.5%, 33.2%]* | **33.0%** *[30.2%, 36.0%]* |
| **Kessler Orbital-Debris Shock** | *N/A (closed box)* | *N/A (closed box)* | **28.6%** *(Med Yr 221)* | **31.5%** *(Med Yr 209)* |
| **Kaplan–Meier $\hat{S}_{\text{civ}}$ (Yr 250 / 500 / 1000)** | 97.4% / 64.8% / **16.8%** | 99.6% / 80.1% / **0.0%** | 96.5% / 56.1% / **32.2%** | 100% / 100% / **100.0%** |
| **Median Survival Horizon $T_c$ [IQR]** | **650.5 yr** *[383–880]* | **646.5 yr** *[532–811]* | **589.5 yr** *[367–1000]* | **1000.0 yr** *[1000–1000]* |
| **Yr-1000 Median Tech / Intelligence $A$** | $1.84$ | $11.03$ | $8.12$ | $19.50$ |
| **Yr-1000 Median Biosphere Health $B$** | $0.000$ | $0.844$ | $0.432$ | $0.870$ |
| **Yr-1000 Median Development Index $D$** | $0.000$ | $0.061$ | $2.531$ *(P90: 3.749)* | $4.567$ *(P90: 5.817)* |
| **Yr-1000 Heat: $Q_{\text{bio}}$ / $Q_{\text{space}}$ (TW)** | $0.87$ / $0.0$ | $0.09$ / $0.0$ | $6.95$ / **$29.91$** | $6.51$ / **$69.98$** |
| **Top Sobol $S_T$ Driver (Survival / Dev)** | `drift_rate` ($0.709$) | `drift_rate` ($0.583$) | `tech_gain_kappa` ($0.538$) | `space_cost_barrier` ($0.568$ for $D$) |

---

## 4. Mechanistic Explanation: Why the Verdict Flips

### Act I — Inside a Closed Earth, Second-Law Dispersion Defeats Both Biology and Superintelligence
In **Experiment 1**, neither civilization achieves 1,000-year sustainable survival (**0.0%** vs. **0.0%**), but they fail through completely different physical channels:

- **Planet(Human)'s Ecological & Geopolitical Squeeze:** Feeding $8\text{B}+$ biological humans locks up $\sim 37\%+$ of Earth's land surface and sustains agricultural non-$\text{CO}_2$ forcing ($\xi = 1.15$). Combined with fossil combustion, warming crosses $+2.0\,^\circ\text{C}$ by **median Year 23** and pushes biosphere health $B(t)$ below the $0.15$ mass-extinction hysteresis threshold in **100.0%** of runs (median **Year 103**), permanently capping ecological recovery at $B_{\max} \le 0.18$. Even in the **16.8%** of human runs where capital and population avoid outright collapse through Year 1,000, the degraded biosphere locks $D(1000) \approx 0$.
- **Planet(AI)'s Mineral Dispersion Trap:** Because embodied AI units require no biological food, Planet(AI) rewilds former agricultural land and avoids $+3.0\,^\circ\text{C}$ warming in **99.8%** of runs—preserving a thriving non-human biosphere in **64.5%** of trajectories (median $B(1000) = 0.844$). Furthermore, weight-sharing AI federations cut median major wars from **9** to **4** and escalation risk from **30.3%** to **12.6%**. Yet intelligence ($A \to 11.03$) cannot violate the Second Law of Thermodynamics: every hardware replacement cycle ($\tau_{\text{AI}}$) loses $1 - \eta_i(t) \ge 6\text{--}10\%$ of Copper, Lithium, and Rare Earths to irreversible dispersion. By **median Year 380**, critical minerals drop below 20% in **100.0%** of AI runs, starving actuator/battery replacement and causing **100.0%** fleet collapse by **median Year 646.5**.

### Act II — In an Open Solar System, Survival Becomes a Century-Scale Velocity Race
In **Experiment 2**, allowing abundant-element redesign ($\text{C/Si/Fe/Al}$), seawater/crustal mining, fusion, asteroid/lunar mining, and orbital heat radiators completely eliminates critical-mineral exhaustion (`Cu/Li/REE < 20%` falls from **79.8% / 100.0%** to **0.0% / 0.0%**). Why, then, does **Planet(AI)** reach **99.7%** sustainable survival while **Planet(Human)** reaches **32.2%** under the exact same physics and tech thresholds?

1. **The Century-1 Biosphere Bottleneck:** The race is decided in the first 90–150 years. On Planet(Human), population grows naturally via demographic transition to a realistic median peak of **12.10 billion** while fossil combustion drives peak median warming to **$+4.27\,^\circ\text{C}$**. Every human run crosses $B(t) < 0.15$ around **median Year 92**—*before* human R&D unlocks commercial fusion (**Year 148**), space mining (**Year 227**), or active ecological restoration (**Year 398**).
2. **Closed-Loop Self-Training Clears the Thresholds 2–3× Earlier:** Even with physical-experiment latency preventing instant singularity jumps, Planet(AI) unlocks material substitution at **Year 36** (vs. **57**), fusion at **Year 82** (vs. **148**), space mining at **Year 106.5** (vs. **227**), orbital heat rejection at **Year 132** (vs. **326**), and active eco-restoration at **Year 151** (vs. **398**). By moving heavy industry and compute off-world—radiating **70.0 TW** of waste heat directly to space while keeping terrestrial biosphere waste heat to just **6.5 TW**—AI avoids mass extinction altogether in **69.5%** of runs and actively restores the remaining runs to median $B(1000) = 0.870$.
3. **Cognitive Consolidation vs. Demographic Contraction:** Planet(AI) dynamically decouples cognitive growth from terrestrial material drag in **100.0%** of runs, stabilizing at **34.0 billion** physical bodies while scaling to **180.0 billion** active mind-equivalents across high-efficiency terrestrial and orbital substrates. On Planet(Human), food/climate stress and post-transition sub-replacement fertility contract median Year-1000 population to **0.34 billion** across the **32.2%** of runs that successfully industrialize space ($441.8\text{ Mt/yr}$ off-world mining, $29.9\text{ TW}$ space heat rejection) and rehabilitate Earth's biosphere ($B(1000) = 0.432$).
4. **Why Escalation & Kessler Rates Converge (~30%) in Experiment 2:** Planet(AI) still fights fewer median wars than Planet(Human) (**7** vs. **11**), yet exhibits slightly higher cumulative nuclear/cyber escalation (**33.0%** vs. **30.3%**) and Kessler orbital-debris shocks (**31.5%** vs. **28.6%**). This is a **survivorship-exposure effect**: **100%** of AI runs remain active, high-energy spacefaring civilizations across all 1,000 years (~890 years of orbital chokepoint exposure per run), whereas **67.8%** of Human runs collapse around median Year 418 and exit the conflict hazard pool early.

---

## 5. Interactive Deep-Dives (Click to Expand)

<details>
<summary><strong>🎛️ A. Interactive HTML Dashboards — Features & Controls Guide</strong></summary>
<br>

Both standalone dashboards ([`exp1_closed_system/dashboard.html`](exp1_closed_system/dashboard.html) and [`exp2_open_system/open_dual_earth_dashboard.html`](exp2_open_system/open_dual_earth_dashboard.html)) run 100% client-side in any modern browser (light/dark adaptive, strict CSP, zero external data fetches):

- **Tab 1 — 1,000-Year Trajectories:** Side-by-side vector SVG plots with **median curves + toggleable P10–P90 uncertainty bands**, interactive hover tooltips, time-horizon zoom (`0–250 yr`, `0–500 yr`, `500–1,000 yr`, `0–1,000 yr`), and mineral selector (`Copper`, `Lithium`, `Rare Earths`, `Aluminum`, `Fossil Composite`, `Uranium`, `Phosphorus`).
- **Tab 2 — Outcomes, Tech Milestones & Tipping Points:** Visual 95% Wilson CI bar charts, IQR timeline whiskers for every tipping point (`+2°C`, `+3°C`, first war, escalation, Kessler debris, biosphere extinction, mineral depletion, collapse), and (in Exp 2) the 6 shared tech-milestone unlock distributions.
- **Tab 3 — Sobol Global Sensitivity Analysis:** Interactive target switcher (`Survival Horizon`, `Development Index D(1000)`, `Biosphere Health B(1000)`, `Tech Level A(1000)`) comparing Saltelli first-order $S_1$ and Jansen total-order $S_T$ indices with 95% bootstrap confidence whiskers.

> **Tip:** Clone or download the repo and open [`index.html`](index.html) directly in your browser, or enable **GitHub Pages** (`Settings → Pages → Deploy from branch → / (root)`) to browse everything online.

</details>

<details>
<summary><strong>🚀 B. Shared 6-Stage Scientific Tech Tree & Unlock Chronology (Experiment 2)</strong></summary>
<br>

Both Planet(Human) and Planet(AI) start at $A(0) = 1.0$ (2026 baseline) with ceiling $A_{\max} = 20.0$ and must cross the exact same physical capability thresholds:

| Stage | Threshold | Capability Unlocked (Identical Rules for Both Planets) | Planet(Human)<br>Unlock % · Med Yr [IQR] | Planet(AI)<br>Unlock % · Med Yr [IQR] |
| :--- | :---: | :--- | :---: | :---: |
| **1. Material Substitution** | $A_{\text{sub}} = 1.75$ | Shifts scarce $\text{Cu/Li/REE}$ intensity toward $\psi_{\min} \in [0.05, 0.20]$ using abundant $\text{C/Si/Fe/Al}$; unlocks synthetic/vertical food for Humans | **100.0%**<br>Yr **57.0** *[47–75]* | **100.0%**<br>Yr **36.0** *[29–47]* |
| **2. Unconventional Mining** | $A_{\text{unconv}} = 2.40$ | High-energy deep-crustal & seawater mineral extraction ($M_{\text{unconv},i}$) when net energy surplus exists | **96.9%**<br>Yr **96.0** *[80–133]* | **100.0%**<br>Yr **59.0** *[49–75]* |
| **3. Commercial Fusion** | $A_{\text{fus}} = 3.20$ | High-EROI commercial fusion power + advanced closed-loop recycling efficiency | **87.1%**<br>Yr **148.0** *[118.5–238]* | **100.0%**<br>Yr **82.0** *[68–105]* |
| **4. Space & Asteroid Mining** | $A_{\text{space}} = 4.20$ | Lunar & Near-Earth Asteroid (NEA) metal harvesting ($M_{\text{space},i}$) + orbital solar & manufacturing capital $K_{\text{orb}}(t)$ | **77.9%**<br>Yr **227.0** *[173–359]* | **100.0%**<br>Yr **106.5** *[89–139]* |
| **5. Orbital Heat Rejection** | $A_{\text{rad}} = 5.50$ | Off-planet compute/heavy industry radiating waste heat $Q_{\text{space}}(t) = \phi_{\text{space}} Q_{\text{waste}}$ directly to deep space ($T_{\text{rad}} = 380\text{ K}$) | **69.0%**<br>Yr **326.0** *[245–484]* | **99.9%**<br>Yr **132.0** *[110.5–177.5]* |
| **6. Active Eco-Restoration** | $A_{\text{eco}} = 6.50$ | Atmospheric carbon drawdown + assisted biome restoration $R_{\text{eco}}(A, K_{\text{eco}})$, partially relaxing post-extinction hysteresis up to $B_{\max} \le 0.45$ | **61.6%**<br>Yr **398.0** *[304–555.5]* | **99.6%**<br>Yr **151.0** *[126–204]* |

</details>

<details>
<summary><strong>📐 C. Governing Equations & Thermodynamic Invariants</strong></summary>
<br>

Every simulation tick enforces strict conservation and Second-Law bounds tested automatically by `audit_tests.py`:

1. **Resource Depletion, Substitution & Off-World Inflow ($R_i(t) \ge 0$, $\eta_i(t) \le \eta_{\max} < 1$):**
   $$R_i(t+1) = \max\Big(0,\; R_i(t) - \big(1 - \eta_i(t)\big)\,\psi_i\big(A(t)\big)\,D_i(t) + M_{\text{unconv},i}(t) + M_{\text{space},i}(t)\Big)$$
   *(In Experiment 1, $\psi_i \equiv 1$ and $M_{\text{unconv},i} = M_{\text{space},i} \equiv 0$.)*

2. **Declining Terrestrial EROI ($\text{EROI}_i \ge 1.05$):**
   $$\text{EROI}_i(t) = \max\Big(1.05,\; \text{EROI}_{i,0} \cdot \big(R_i(t) / R_i(0)\big)^{\alpha_i}\Big), \qquad E_{\text{net}}(t) = \sum_i E_{\text{gross},i}(t)\left(1 - \frac{1}{\text{EROI}_i(t)}\right)$$

3. **Universal Second-Law Entropy ($S_{\text{total}}(t+1) \ge S_{\text{total}}(t)$):**
   $$S_{\text{total}}(t+1) = S_{\text{total}}(t) + \frac{Q_{\text{bio}}(t)}{T_{\text{surf}}(t)} + \frac{Q_{\text{space}}(t)}{T_{\text{rad}}} + \Delta S_{\text{dispersion}}(t)$$
   where $Q_{\text{bio}}(t) = (1 - \phi_{\text{space}}(t)) Q_{\text{waste}}(t)$ heats Earth's biosphere and $Q_{\text{space}}(t) = \phi_{\text{space}}(t) Q_{\text{waste}}(t)$ is radiated off-planet.

4. **Biosphere Dynamics & Mass-Extinction Hysteresis ($B(t) \in [0, 1]$):**
   $$B(t+1) = B(t) + r B(t)\left(1 - \frac{B(t)}{B_{\max}(t)}\right) + R_{\text{eco}}\big(A(t), K_{\text{eco}}(t)\big) - \gamma_T (\Delta T(t))^2 - \gamma_Q Q_{\text{bio}}(t) - \gamma_L L_{\text{use}}(t)$$
   Crossing $B(t) < 0.15$ triggers permanent biodiversity hysteresis ($B_{\max} \le 0.18$), partially relaxable (to at most $0.45$) only under sustained `A_eco` investment in Experiment 2.

5. **Fair Civilizational Survivorship & Open-System Development Index $D(t)$:**
   - **Planet(Human) Collapse:** $T_c = \inf\{t : K_{\text{total}}(t) < 0.15 K_0 \lor P_H(t) < 0.10 P_0\}$ *(Exp 1 threshold: $0.15 P_0$)*
   - **Planet(AI) Collapse:** $T_c = \inf\{t : K_{\text{total}}(t) < 0.15 K_0 \lor N_{\text{mind}}(t) < 0.10 N_0\}$
   - **Open-System Development Index:**
     $$D(t) = \left(\frac{K_{\text{terr}}(t) + K_{\text{orb}}(t)}{K_0}\right)^{w_1} \cdot \left(\frac{A(t)}{A_0}\right)^{w_2} \cdot \left(\frac{E_{\text{net}}(t)}{E_{\text{net}}(t) + Q_{\text{bio}}(t)}\right)^{w_3} \cdot \big(B(t)\big)^{w_4}, \quad \sum_{k=1}^4 w_k = 1$$

</details>

<details>
<summary><strong>🌐 D. 12-Bloc Agent-Based Model: Federations, Warfare & Kessler Syndrome</strong></summary>
<br>

Neither planet is modeled as a single homogeneous decision-maker. Both planets partition resources, capital, and population across **12 empirical regional blocs** initialized from real 2025–2026 shares:
`North America`, `Europe`, `China`, `South Asia (India+)`, `Developed Asia-Pacific`, `Russia & Eurasia`, `Middle East & North Africa`, `Sub-Saharan Africa`, `Latin America`, `Southeast Asia`, `Central Asia`, and `Oceania & Pacific`.

- **Annual 6-Way Decision Allocation:** Each bloc adaptively allocates net energy and minerals across (1) population/body maintenance & reproduction, (2) terrestrial industrial/compute capital, (3) scientific R&D / AI self-training, (4) orbital & space-mining capital $K_{\text{orb}}$, (5) recycling & ecological restoration, and (6) military defense & diplomacy.
- **Pairwise Conflict Hazard:** For every bloc pair $(u, v)$, annual war probability follows:
  $$\lambda_{uv}(t) = \lambda_0 \exp\big(\beta_1 \text{Scarcity}_{uv}(t) + \beta_2 \sigma_{uv}(t) + \beta_3 \Delta T(t)\big), \qquad P(\text{War}_{uv}) = 1 - e^{-\lambda_{uv}(t)}$$
- **Cooperation vs. Drift:** Low diplomatic/alignment drift $\sigma_{uv}(t)$ enables free resource trade, pooled R&D, and (on Planet AI) **model-weight synchronization federations**. High compute asymmetry or resource hoarding accelerates objective/geopolitical drift.
- **Escalation & Orbital Chokepoints:** Major wars destroy physical capital $W_{\text{dmg}}(t)$ and population/units, and carry an escalation hazard to **nuclear/radiological winter** (injecting stratospheric soot that depresses human agricultural yield) or **cyber-physical EMP shocks**—plus **Kessler-syndrome orbital debris cascades** once space infrastructure ($A \ge A_{\text{space}}$) is active, temporarily throttling off-world mineral deliveries $M_{\text{space}}(t)$.

</details>

<details>
<summary><strong>📊 E. Sobol Global Sensitivity Analysis — What Drives Survival vs. Collapse?</strong></summary>
<br>

Using **Joe–Kuo quasi-Monte Carlo Sobol sequences** with Common Random Numbers (CRN) and 500 bootstrap resamples, we decompose output variance across uncertain physical, technological, and geopolitical parameters:

| Target Metric | Experiment 1 (Closed Box) — Top $S_T$ Drivers | Experiment 2 (Open Solar System) — Top $S_T$ Drivers |
| :--- | :--- | :--- |
| **Survival Horizon ($T_c$)** | **Human:** `drift_rate` ($0.709$), `recycle_tech_rate` ($0.284$), `climate_sensitivity_ecs` ($0.228$)<br>**AI:** `drift_rate` ($0.583$), `recycle_tech_rate` ($0.261$), `tech_gain_kappa` ($0.195$) | **Human:** `tech_gain_kappa` ($0.538$), `climate_sensitivity_ecs` ($0.524$), `lifespan_scale` ($0.119$)<br>**AI:** `Var = 0.0000` *(100% of all 1,536 Sobol QMC runs survive to Year 1,000)* |
| **Development Index $D(1000)$** | **Human:** `lifespan_scale`, `recycle_tech_rate`, `tech_gain_kappa` *(near-zero variance at $D \approx 0$)*<br>**AI:** `drift_rate` ($0.760$), `tech_gain_kappa` ($0.328$), `recycle_tech_rate` ($0.202$) | **Human:** `tech_gain_kappa` ($0.520$), `lifespan_scale` ($0.357$), `space_cost_barrier` ($0.120$)<br>**AI:** `space_cost_barrier` ($0.568$), `tech_gain_kappa` ($0.283$), `lifespan_scale` ($0.150$) |
| **Biosphere Health $B(1000)$** | **Human:** Locked at $B \approx 0$ ($100\%$ extinction)<br>**AI:** `drift_rate` ($0.897$), `recycle_tech_rate` ($0.144$), `tech_gain_kappa` ($0.128$) | **Human:** `tech_gain_kappa` ($0.819$), `lifespan_scale` ($0.312$), `climate_sensitivity_ecs` ($0.218$)<br>**AI:** `tech_gain_kappa` ($0.832$), `climate_sensitivity_ecs` ($0.581$), `lifespan_scale` ($0.155$) |

**Key Structural Insight:** In a **closed world**, **geopolitical/alignment drift (`drift_rate`)** and **recycling R&D (`recycle_tech_rate`)** govern how long a civilization stretches its finite crust endowment before inevitable depletion. In an **open solar system**, **technology velocity (`tech_gain_kappa`)**, **climate sensitivity (`climate_sensitivity_ecs`)**, and **space launch/orbital capital barriers (`space_cost_barrier`)** become the master variables governing who escapes Earth's century-1 ecological bottleneck.

</details>

<details>
<summary><strong>📚 F. Verified 2025–2026 Year-0 Baseline Data & Primary Sources</strong></summary>
<br>

Every figure and exact source URL is logged in [`exp1_closed_system/baseline_data.json`](exp1_closed_system/baseline_data.json) and [`exp2_open_system/baseline_data.json`](exp2_open_system/baseline_data.json):

- **Energy & Fossil Reserves (IEA, EIA, OPEC, IRENA, OECD-NEA):** Primary energy consumption ($\sim 620\text{--}650\text{ EJ/yr}$), oil, natural gas, coal, conventional uranium reserves, and global renewable electricity capacity.
- **Critical & Structural Minerals (USGS Mineral Commodity Summaries 2025–2026):** Reserves, total resources, annual extraction, and baseline/ceiling recycling rates for **Copper**, **Lithium**, **Rare Earth Elements (REO)**, **Silicon**, **Iron**, **Aluminum** ($29\text{ Gt}$ bauxite reserves / $7,250\text{ Mt}$ contained $\text{Al}$), and **Phosphorus**.
- **Off-World & Unconventional Potentials (Exp 2 — NASA, Cambridge/PNAS Nexus 2026, Chennamangalam et al. 2025, Elvis 2014):** LEO launch cost baseline (\$3,868/kg 2025 global average; Falcon 9 \$3,140/kg; post-1989 learning curve), accessible low-$\Delta v$ NEA and lunar crater PGM/metal/water-ice reserves, and seawater/deep-crust extraction energy bounds ($\text{GJ/t}$).
- **Climate, Biosphere & Demographics (NOAA, WMO, UN FAO, WWF Living Planet, UN WPP, SIPRI):** Atmospheric $\text{CO}_2$ ($\sim 424\text{ ppm}$), $\Delta T$ ($+1.35\,^\circ\text{C}$ vs. 1850–1900), forest & agricultural land shares, freshwater withdrawals, biodiversity index, global TFR ($2.25$), CBR/CDR, military expenditure, and nuclear warhead inventories.

</details>

<details>
<summary><strong>📂 G. Complete Repository File Map</strong></summary>
<br>

```text
.
├── index.html                           # Zero-JS, CSP-locked GitHub Pages landing page
├── README.md                            # Interactive documentation, diagrams & deep-dives
├── LICENSE                              # MIT License
├── SECURITY.md                          # Security architecture, CSP & audit summary
├── requirements.txt                     # Pure Python 3.12+ stdlib note (0 external packages)
├── .gitignore
├── exp1_closed_system/                  # Experiment 1: Closed-Earth Thermodynamic Box
│   ├── baseline_data.json               # Verified 2025–2026 SI baseline + URLs
│   ├── physics_sd.py                    # Layer 1 closed-system SD, EROI, entropy & hysteresis
│   ├── agents_abm.py                    # Layer 2 12-bloc geopolitics & AI federations
│   ├── audit_tests.py                   # 10-run invariant audit + 50-run calibration check
│   ├── run_montecarlo.py                # Layer 3 1,000-run/planet LHS Monte Carlo engine
│   ├── sensitivity_sobol.py             # Joe–Kuo QMC Sobol S1/ST sensitivity engine
│   ├── build_dashboard.py               # CSP-hardened interactive dashboard generator
│   ├── generate_report.py               # Markdown, print HTML & headless PDF exporter
│   ├── dashboard.html                   # Standalone interactive HTML dashboard
│   ├── comparative_report.md            # Full comparative report (Markdown)
│   ├── comparative_report.pdf           # Print-ready comparative report (PDF)
│   ├── comparative_report_print.html    # Print HTML source
│   └── results/                         # Deterministic seed_manifest, mc_summary, sobol, dashboard JSON
└── exp2_open_system/                    # Experiment 2: Open Solar-System Economy
    ├── baseline_data.json               # Verified 2025–2026 SI + Al, UN WPP & NEA/lunar baseline
    ├── physics_open_sd.py               # Layer 1 open-system SD, substitution & space heat
    ├── agents_abm.py                    # Layer 2 12-bloc ABM, demographics & orbital race
    ├── audit_tests.py                   # Open-system invariant audit + 50-run calibration check
    ├── run_montecarlo.py                # Layer 3 1,000-run/planet LHS Monte Carlo engine
    ├── sensitivity_sobol.py             # Joe–Kuo QMC Sobol S1/ST sensitivity engine
    ├── build_dashboard.py               # CSP-hardened interactive dashboard generator
    ├── generate_report.py               # Markdown, print HTML & headless PDF exporter
    ├── open_dual_earth_dashboard.html   # Standalone interactive HTML dashboard
    ├── open_comparative_report.md       # Full comparative report (Markdown)
    ├── open_comparative_report.pdf      # Print-ready comparative report (PDF)
    ├── open_comparative_report_print.html
    └── results/                         # Deterministic seed_manifest, mc_summary, sobol, dashboard JSON
```

</details>

---

## 6. Reproducing Locally

> [!TIP]
> **Zero Installation Required:** Both simulation engines run entirely on the **Python 3.12+ standard library** (`0` third-party PyPI dependencies). Headless Chrome/Chromium is only optionally used if you re-export PDFs via `generate_report.py`.

```bash
# Clone the repository
git clone https://github.com/Harish097-afk/Thought-Experiment-on-Human-Vs-AI-Seperate-Planet-Hypotesis.git
cd Thought-Experiment-on-Human-Vs-AI-Seperate-Planet-Hypotesis
```

### Run Physics & Numerical Invariant Audits (~50s each)
Verifies identical Year-0 initialization, $R_i(t) \ge 0$, $\eta_i(t) < 1$, strictly non-decreasing Second-Law entropy $S(t+1) \ge S(t)$, mass-extinction hysteresis, Wilson CI analytical benchmarks, zero `NaN`/`Inf` values, and 50-run calibration sanity:

```bash
python3 exp1_closed_system/audit_tests.py
python3 exp2_open_system/audit_tests.py
```

### Re-Run Full 1,000-Trajectory Monte Carlo, Sobol GSA & Dashboards

```bash
# Experiment 1: Closed-System Dual-Earth (~4 min MC + ~4 min Sobol on 4 cores)
cd exp1_closed_system
python3 run_montecarlo.py
python3 sensitivity_sobol.py
python3 build_dashboard.py
python3 generate_report.py

# Experiment 2: Open-System Dual-Earth (~3.8 min MC + ~5.5 min Sobol on 4 cores)
cd ../exp2_open_system
python3 run_montecarlo.py
python3 sensitivity_sobol.py
python3 build_dashboard.py
python3 generate_report.py
```

---

## 7. Security Audit & MIT License

### Security Posture (See [`SECURITY.md`](SECURITY.md))
- **Zero PyPI Supply-Chain Attack Surface:** Pure Python 3.12+ standard library; no third-party packages, no `eval`/`exec`/`pickle`/`shell=True`, and zero outbound network calls in the simulation codebase.
- **CSP-Locked Interactive HTML:** `index.html` and both interactive dashboards enforce strict `Content-Security-Policy` (`connect-src 'none'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'none'`) and `referrer="no-referrer"`, with validated/escaped `<script>` JSON serialization and HTML entity sanitization (`escHtml`).
- **Hardened Headless PDF Export:** `generate_report.py` resolves Chromium via `shutil.which`, disables extensions/sync/background-networking, enforces a 60s timeout, and attempts sandboxed rendering first.
- **Verified Clean Tree:** Scanned for leaked credentials, API tokens, personal emails, local filesystem paths, and large binary blobs (`0` findings; total repo size $\sim 3.6\text{ MB}$).

### License
Released under the **[MIT License](LICENSE)** — Copyright © 2026 Harsh Sinha (`Harish097-afk`). Free to use, modify, reproduce, and build upon with attribution.
