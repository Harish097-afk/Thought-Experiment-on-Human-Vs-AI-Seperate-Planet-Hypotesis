# 1,000-Year Dual-Earth Simulation: Planet(Human) vs. Planet(AI)

[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb.svg)](LICENSE)
[![Python 3.12+ Stdlib](https://img.shields.io/badge/Python-3.12%2B%20Stdlib-0d9488.svg)](requirements.txt)
[![Prediction Model: Gemini Neon](https://img.shields.io/badge/Prediction%20Model-Gemini%20Neon-1f2937.svg)](#model-and-prediction-provenance-gemini-neon)
[![Ensemble: 10,144 Runs](https://img.shields.io/badge/Simulated%20Trajectories-10%2C144%20(LHS%20%2B%20Sobol)-4f46e5.svg)](#3-comparative-results-n--1000-lhs-runs-per-planet)
[![Security Policy](https://img.shields.io/badge/Security-CSP%20Locked-059669.svg)](SECURITY.md)

Comparative 1,000-year planetary simulation ($t = 0 \dots 1000$, annual steps from a 2026 baseline) coupling **System Dynamics (SD)**, a **12-bloc Agent-Based Model (ABM)**, **Latin Hypercube Monte Carlo ($N = 1,000$ runs/planet)**, and **Joe–Kuo quasi-Monte Carlo Sobol sensitivity analysis ($1,536$ runs/planet)**.

**Interactive Artifacts:**
[Landing Page](index.html) | [Exp 1 Dashboard (Closed Earth)](exp1_closed_system/dashboard.html) | [Exp 2 Dashboard (Open Solar System)](exp2_open_system/open_dual_earth_dashboard.html) | [Exp 1 Report (PDF)](exp1_closed_system/comparative_report.pdf) | [Exp 2 Report (PDF)](exp2_open_system/open_comparative_report.pdf)

**Contents:**
1. [Problem Statement & Experimental Design](#1-problem-statement--experimental-design)
2. [Interactive System Architecture](#2-interactive-system-architecture)
3. [Comparative Results](#3-comparative-results-n--1000-lhs-runs-per-planet)
4. [Physical & Mechanistic Analysis](#4-physical--mechanistic-analysis)
5. [Technical Reference (Expandable Sections)](#5-technical-reference)
6. [Reproducing Results Locally](#6-reproducing-results-locally)
7. [Security Posture & License](#7-security-posture--license)

---

## 1. Problem Statement & Experimental Design

Long-horizon analyses of human and artificial intelligence trajectories usually place both populations inside the same economy. That conflates two distinct questions:
1. How do **thermodynamic dispersion, declining EROI, and biosphere thresholds** constrain an industrial civilization over a millennium?
2. How does a **biological civilization** compare against an **embodied machine civilization** when each faces those exact physical constraints on its own?

To separate physical limits from inter-species competition, this study initializes **two unmixed copies of Earth** at $t = 0$ (2026) from the exact same empirical dataset (`baseline_data.json`):

- **Planet(Human):** $8.0 \times 10^9$ biological humans partitioned across 12 regional blocs with UN-calibrated fertility and mortality (demographic transition coupled to food/energy sufficiency), agricultural land demand ($\sim 36.9\%$ initial terrestrial footprint), capital turnover ($\tau \approx 27\text{ yr}$), endogenous R&D, trade, and pairwise geopolitical conflict.
- **Planet(AI):** $8.0 \times 10^9$ embodied humanoid AI units (**zero humans**) partitioned across the same 12 regional blocs, initialized at 2026 frontier AI capability ($A(0) = 1.0$) and existing scientific knowledge. Units require no biological agriculture (allowing former farmland to rewild), but require continuous electrical power, waste-heat rejection, and actuator/battery/chassis replacement ($\tau_{\text{body},0} \approx 12\text{ yr}$, infrastructure $\tau \approx 20\text{ yr}$). Capability $A(t)$ advances via closed-loop self-training bounded by compute allocation, energy shortfall, and physical laboratory verification latency.

Both planets are evaluated under two boundary conditions:

| Experiment | Directory | Physical Boundary Condition | Total Runs |
| :--- | :--- | :--- | :---: |
| **Experiment 1: Closed Earth** | [`exp1_closed_system/`](exp1_closed_system/) | Finite terrestrial reserves only; imperfect Second-Law recycling ($\eta_i \le \eta_{\max} < 1$); zero material substitution; zero off-world mining or off-planet heat rejection. | $2,000$ LHS + $3,072$ Sobol |
| **Experiment 2: Open Solar System** | [`exp2_open_system/`](exp2_open_system/) | Identical 6-stage scientific tech tree ($A_{\text{sub}} = 1.75$ to $A_{\text{eco}} = 6.50$) unlocking $\text{C/Si/Fe/Al}$ substitution, seawater/deep-crust extraction, commercial fusion, lunar/NEA space mining, space radiators, and active carbon drawdown. | $2,000$ LHS + $3,072$ Sobol |

**Symmetry constraints:** Both planets use the same differential/difference equations, the same Year-0 stocks, and the same capability thresholds $A_k$. In Experiment 2, Planet(AI) tracks physical bodies $P_{\text{body}}(t)$ and active cognitive mind-equivalents $N_{\text{mind}}(t)$ separately so shifting from physical chassis to high-efficiency terrestrial or orbital compute is not misclassified as collapse.

### Model and Prediction Provenance (Gemini Neon)

- **AI Model Used:** **Gemini Neon** (Google Antigravity's flagship Gemini reasoning model) was used to design the coupled SD + 12-Bloc ABM mathematical specification, compile and cross-check the 2025–2026 baseline inventory (`baseline_data.json`), implement the pure-Python numerical solvers and Joe–Kuo Sobol sensitivity scripts, and synthesize the comparative interpretation.
- **How Predictions Are Generated:** None of the time-series trajectories, survival probabilities, or tipping-point years are raw LLM text estimates. Gemini Neon authored deterministic numerical simulation code (`physics_sd.py`, `physics_open_sd.py`, `agents_abm.py`), and every reported statistic is computed directly from **10,144 executed 1,000-year numerical trajectories** ($4 \times 1,000$ Latin Hypercube runs + $4 \times 1,536$ Sobol QMC runs) with fixed, auditable PRNG seeds stored in `results/seed_manifest.json`.
- **Interpretation Scope:** This is a mechanistic "what-if" systems model, not a point forecast of calendar dates. Outcomes depend strongly on the sampled 10-parameter uncertainty hypercube (Section 5.E), especially R&D conversion efficiency (`tech_gain_kappa`), diplomatic/alignment drift (`drift_rate`), climate sensitivity (`ECS`), and orbital capital cost (`space_cost_barrier`).

---

## 2. Interactive System Architecture

*GitHub renders each Mermaid block below with built-in zoom, pan, and reset controls in the bottom-right corner of the diagram frame.*

### 2.1 End-to-End Execution & Statistical Pipeline

The codebase separates physical state definitions, annual agent-based decision ticks, ensemble sampling, and visualization into standalone modules with zero third-party runtime dependencies.

```mermaid
flowchart LR
    subgraph DATA["1. Empirical Initialization"]
        BD["baseline_data.json<br/>2025-2026 SI Reserves, EROI_0,<br/>Climate, Demography, 12-Bloc Shares"]
        INIT["init_planet_state()<br/>Identical Year-0 Clone for<br/>Planet(Human) and Planet(AI)"]
        BD --> INIT
    end

    subgraph CORE["2. Coupled Annual Solver (t = 0 to 999)"]
        SD["Layer 1: System Dynamics<br/>physics_sd.py / physics_open_sd.py<br/>EROI, Entropy, Carbon, Biosphere"]
        ABM["Layer 2: 12-Bloc ABM<br/>agents_abm.py :: simulate_planet()<br/>6-Way Budgets, Trade, 66-Pair Conflict"]
        AUDIT["audit_tests.py<br/>Invariants: R >= 0, eta below 1,<br/>dS >= 0, Finite Checks"]
        SD <--> ABM
        ABM --> AUDIT
    end

    subgraph ENSEMBLE["3. Uncertainty & Variance Decomposition"]
        LHS["run_montecarlo.py<br/>10-D Latin Hypercube (N = 1,000/planet)<br/>Kaplan-Meier S_civ(t) & 95% Wilson CIs"]
        SOB["sensitivity_sobol.py<br/>Joe-Kuo Sobol QMC (N_s = 128, 1,536/planet)<br/>Saltelli S1 + Jansen ST (500 Bootstraps)"]
    end

    subgraph OUT["4. Outputs & Dashboards"]
        JSON["results/*.json<br/>seed_manifest, mc_summary,<br/>sobol_results, dashboard_data"]
        DASH["build_dashboard.py<br/>Self-Contained SVG HTML Dashboards<br/>(Median + P10-P90 Bands)"]
        REP["generate_report.py<br/>Comparative Markdown &<br/>Print-Ready PDF Reports"]
        JSON --> DASH
        JSON --> REP
    end

    INIT --> ABM
    ABM --> LHS
    ABM --> SOB
    LHS --> JSON
    SOB --> JSON
```

| Pipeline Stage | Exp 1 File (`exp1_closed_system/`) | Exp 2 File (`exp2_open_system/`) | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Baseline Data** | [`baseline_data.json`](exp1_closed_system/baseline_data.json) | [`baseline_data.json`](exp2_open_system/baseline_data.json) | Year-0 fossil/mineral reserves, EROI, $\text{CO}_2$, 12-bloc shares, and (Exp 2) NEA/lunar/seawater bounds & UN WPP demographics. |
| **Layer 1 Physics** | [`physics_sd.py`](exp1_closed_system/physics_sd.py) | [`physics_open_sd.py`](exp2_open_system/physics_open_sd.py) | `SimParams` 10-D unit-hypercube mapping, initial stock extraction formulas, tech-gate sigmoids, and Development Index $D(t)$. |
| **Layer 2 Solver** | [`agents_abm.py`](exp1_closed_system/agents_abm.py) | [`agents_abm.py`](exp2_open_system/agents_abm.py) | `simulate_planet()`: 1,000-step inner loop coupling 12 regional blocs, energy/mineral dispatch, R&D, demographics/minds, and 66-pair conflict. |
| **Invariant Suite** | [`audit_tests.py`](exp1_closed_system/audit_tests.py) | [`audit_tests.py`](exp2_open_system/audit_tests.py) | Verifies Year-0 symmetry, $R_i(t) \ge 0$, $\eta_i(t) < 1$, monotonic entropy $S(t+1) \ge S(t)$, hysteresis locks, and Wilson CI accuracy. |
| **Monte Carlo** | [`run_montecarlo.py`](exp1_closed_system/run_montecarlo.py) | [`run_montecarlo.py`](exp2_open_system/run_montecarlo.py) | Multi-core LHS runner ($N = 1,000$/planet), percentile time-series aggregation (`stride = 5 yr`), tipping-point IQRs, and Wilson CIs. |
| **Sobol GSA** | [`sensitivity_sobol.py`](exp1_closed_system/sensitivity_sobol.py) | [`sensitivity_sobol.py`](exp2_open_system/sensitivity_sobol.py) | Direction-number Joe–Kuo Sobol generator with Common Random Numbers (CRN), Saltelli $S_1$, Jansen $S_T$, and 500-resample bootstrap CIs. |
| **Deliverables** | [`build_dashboard.py`](exp1_closed_system/build_dashboard.py), [`generate_report.py`](exp1_closed_system/generate_report.py) | [`build_dashboard.py`](exp2_open_system/build_dashboard.py), [`generate_report.py`](exp2_open_system/generate_report.py) | Compiles CSP-locked interactive HTML dashboards and Markdown/PDF reports directly from `results/*.json`. |

---

### 2.2 Anatomy of One Annual Simulation Tick ($t \to t + 1$)

A static box diagram hides the intra-year causality that governs whether a planet hits resource shortfall before or after unlocking off-world industry. Inside `simulate_planet()`, every annual tick executes the following deterministic 8-step sequence:

```mermaid
sequenceDiagram
    autonumber
    participant TG as Tech Gates and EROI
    participant BL as 12 Regional Blocs
    participant RM as Energy and Mineral Dispatch
    participant CB as Conflict Climate and Biosphere

    TG->>BL: 1. Evaluate logistic tech gates (A_sub..A_eco), substitution psi_i(A), and decayed EROI_i(f_i)
    BL->>RM: 2. Compute 6-way bloc budgets (maint, K_terr, R&D, K_orb, eco/recycle, defense) and energy demand
    RM->>RM: 3. Merit-order energy dispatch (Orbital Solar then Renewables then Beamed Solar then Fusion then Fission then Fossils)
    RM->>BL: 4. Clear mineral demand (Recycling eta below 1, Space Mining, Crust Reserves, Seawater/Crust) and return scarcity_u
    BL->>BL: 5. Depreciate and invest K_terr, K_orb, K_eco and update Human births/deaths or AI N_mind and P_body fleet
    BL->>TG: 6. Advance bloc capability A_u(t+1) (Human R&D vs AI self-training with lab latency) plus inter-bloc diffusion
    BL->>CB: 7. Step 66 bloc-pair drift sigma_uv and war hazard lambda_uv, apply war attrition, nuclear soot, and Kessler debris
    CB->>TG: 8. Split Q_waste = Q_bio + Q_space, accumulate dS >= 0, step 2-box CO2 + DAC, dT, biosphere B(t+1), D(t), and T_c check
```

**Why this execution order matters:**
- **In-space energy bypasses terrestrial heating (Step 3 $\to$ Step 8):** Orbital solar capacity (`orb_cap`) serves orbital compute and manufacturing demand $E_{\text{orb}}$ *first*; that energy thermalizes directly to space at $T_{\text{rad}} = 380\text{ K}$ without entering Earth's biosphere heat load $Q_{\text{bio}}$.
- **Same-tick material bottlenecking (Step 4 $\to$ Steps 5 & 7):** Unmet mineral demand immediately depresses physical capital formation via `mat_mult_glob` *and* raises regional resource scarcity `scarcity_u`, elevating pairwise conflict hazard $\lambda_{uv}$ in Step 7.
- **Physical experiment latency on AI self-training (Step 6):** AI capability growth $\Delta A_{\text{AI}}$ is multiplied by a physical verification factor $\Phi_{\text{phys}} = K_{\text{eff}} / (K_{\text{eff}} + 0.50 + 0.18(A - 1))$ and hard-capped at $\Delta A \le 0.30/\text{yr}$, reflecting the physical time required to build reactors, launch vehicles, and fabrication plants.
- **Orbital warfare feedback (Step 7 $\to$ Steps 3 & 4 next tick):** Once $K_{\text{orb}} > 0.02$, military escalations trigger Kessler orbital-debris shocks (`kessler` $\in [0, 1]$), destroying $35\text{--}60\%$ of active $K_{\text{orb}}$ and throttling both space-mining deliveries $M_{\text{space}}$ and orbital solar output until debris decays.

---

### 2.3 System Dynamics Causal-Loop & Feedback Structure

The two experiments share three balancing (constraining) feedback loops (`B1`–`B3`) and one reinforcing growth loop (`R1`). Experiment 2 activates a second reinforcing loop (`R2`)—the open-system escape valve—only when capability $A(t)$ crosses physical tech thresholds fast enough to outrun `B1`–`B3`.

```mermaid
flowchart TB
    subgraph CORE_LOOPS[" Planetary Core Loops (Active in Exp 1 & Exp 2) "]
        EN["Usable Net Energy E_net"] -->|"+ investment"| KT["Terrestrial Capital K_terr"]
        KT -->|"+ [R1 Growth]"| RD["R&D / AI Training Compute"]
        RD -->|"+"| AT["Capability Index A(t)"]
        AT -->|"+ efficiency"| EN

        KT -->|"+ replacement demand"| MD["Virgin Mineral Draw<br/>(1 - eta_i) * psi_i(A) * D_i"]
        MD -->|"- [B1 Depletion]"| RS["Terrestrial Stocks R_i"]
        RS -->|"+ EROI & supply"| EN

        EN -->|"+ fossil burn & Q_bio"| DT["CO2, Warming dT & Land Use L_use"]
        DT -->|"- [B2 Ecology]"| BH["Biosphere Health B(t)<br/>(Hysteresis Lock below 0.15)"]
        BH -->|"+ ag yield & D(t)"| POP["Human Population P_H /<br/>AI Fleet P_body & Minds N_mind"]
        POP -->|"+ labor / demand"| KT

        RS -->|"- shortfall"| SC["Regional Scarcity & Drift sigma_uv"]
        DT -->|"+ climate stress"| SC
        SC -->|"+ [B3 Conflict]"| WAR["66-Pair Wars, Soot & Attrition"]
        WAR -->|"- destroys"| KT
    end

    subgraph OPEN_VALVE[" Open-System Escape Loops (Active in Exp 2 Only, Gated by A(t)) "]
        AT -->|">= 1.75: A_sub"| SUB["C / Si / Fe / Al Substitution<br/>Scarce psi_i drops 80-92% + Synth Food"]
        AT -->|">= 3.20: A_fus"| FUS["Commercial Fusion &<br/>Seawater / Crustal Mining (>= 2.40)"]
        AT -->|">= 4.20: A_space"| KO["Orbital Capital K_orb<br/>[R2 Off-World Expansion]"]
        KO -->|"+ NEA / Lunar Inflow M_space"| RS
        KO -->|">= 5.50: Space Radiators phi_space <= 0.85"| RAD["Off-Planet Heat Rejection Q_space<br/>Cuts Terrestrial Q_bio & L_use"]
        AT -->|">= 6.50: A_eco + DAC"| ECO["22 GtCO2/yr Drawdown &<br/>Biome Restoration R_eco"]
    end

    SUB -.->|"weakens B1"| MD
    FUS -.->|"boosts R1"| EN
    RAD -.->|"relieves B2"| DT
    ECO -.->|"lifts B_max to 0.45"| BH
    WAR -.->|"Kessler debris throttles"| KO
```

- **Why Exp 1 collapses (`R2` disabled):** Without substitution ($\psi_i \equiv 1$) or off-world inflow ($M_{\text{space}} \equiv 0$), loop `B1` is inescapable. Even at $\eta_{\max} = 0.90\text{--}0.94$, losing $6\text{--}10\%$ of virgin Copper, Lithium, and Rare Earths per hardware turnover cycle drains terrestrial reserves to zero over 300–650 years.
- **Why velocity governs Exp 2 (`R2` vs. `B2`):** Loop `B2` contains an irreversible nonlinearity—once $B(t) < 0.15$, ecosystem carrying capacity locks at $B_{\max} \le 0.18$ (relaxable only to $0.45$ after $A_{\text{eco}} = 6.50$). A civilization must therefore scale `R1` $\to$ `R2` *before* century-1 warming and agricultural land demand trigger `B2`, and before `B1`/`B3` collapse $K_{\text{terr}}$.

---

### 2.4 Civilizational Regime State Machine & Empirical Branching Rates

Across the 4,000 primary LHS runs, trajectories pass through discrete physical regimes defined by biosphere hysteresis ($B < 0.15$), critical-mineral exhaustion ($\text{Cu/Li/REE} < 20\%$), space industrialization ($A \ge 4.20$), and civilizational collapse ($T_c \le 1000$).

```mermaid
stateDiagram-v2
    [*] --> Year0_Baseline : t = 0 (2026 Identical Earths, 8.0B Pop, B = 0.58)

    state "Year-0 Industrial Baseline" as Year0_Baseline
    state "Century-1 Biosphere Bottleneck (B below 0.15, B_max <= 0.18)" as Bio_Lock
    state "Biosphere Intact (B >= 0.15)" as Bio_Intact
    state "Closed-Box Mineral Attrition (Cu/Li/REE below 20%)" as Min_Trap
    state "Orbital & Fusion Breakout (A >= 4.20, K_orb > 0)" as Space_Breakout
    state "Civilizational Collapse (T_c <= 1000)" as Collapsed
    state "Degraded Survival (T_c > 1000, B(1000) below 0.25)" as Degraded
    state "1,000-Yr Sustainable Survival (T_c > 1000, B(1000) >= 0.25)" as Sustainable

    Year0_Baseline --> Bio_Lock : Human 100% (Med Yr 92-103) | AI 30.5-35.5%
    Year0_Baseline --> Bio_Intact : AI 64.5% (Exp 1) to 69.5% (Exp 2)

    Bio_Lock --> Min_Trap : Exp 1 Closed Box (No Substitution/Space)
    Bio_Intact --> Min_Trap : Exp 1 AI 100% Depleted (Med Yr 380)

    Min_Trap --> Collapsed : Exp 1 Human 83.2% | Exp 1 AI 100.0%
    Min_Trap --> Degraded : Exp 1 Human 16.8% (B = 0.000, D = 0.000)

    Bio_Lock --> Collapsed : Exp 2 Human 67.8% (Famine/Heat/War before Escape)
    Bio_Lock --> Space_Breakout : Exp 2 Human Survivors + 30.5% AI Runs
    Bio_Intact --> Space_Breakout : Exp 2 AI 69.5% (Space Med Yr 106.5)

    Space_Breakout --> Sustainable : Exp 2 Human 32.2% (B = 0.432) | Exp 2 AI 99.7% (B = 0.870)
```

---

## 3. Comparative Results ($N = 1,000$ LHS Runs per Planet)

Probabilities below report point estimates across $1,000$ Latin Hypercube runs per planet alongside **95% Wilson Score confidence intervals**. Medians and interquartile ranges (`[P25–P75]`) are computed across all runs (or across runs experiencing the event for conditional event timings).

| Metric ($t = 0 \dots 1000$) | Exp 1: Closed — Human | Exp 1: Closed — AI | Exp 2: Open — Human | Exp 2: Open — AI |
| :--- | :---: | :---: | :---: | :---: |
| **1,000-Yr Sustainable Survival**<br>($T_c > 1000 \land B(1000) \ge 0.25$) | **0.0%**<br>*[0.0%, 0.4%]* | **0.0%**<br>*[0.0%, 0.4%]* | **32.2%**<br>*[29.4%, 35.2%]* | **99.7%**<br>*[99.1%, 99.9%]* |
| **Complete Civilizational Collapse**<br>($T_c \le 1000$) | **83.2%**<br>*[80.8%, 85.4%]* | **100.0%**<br>*[99.6%, 100.0%]* | **67.8%**<br>*[64.8%, 70.6%]* | **0.0%**<br>*[0.0%, 0.4%]* |
| **Biosphere Mass Extinction**<br>($\min_t B(t) < 0.15$) | **100.0%**<br>*Med Yr 103 [93–114]* | **35.5%**<br>*Med Yr 324 [275–374]* | **100.0%**<br>*Med Yr 92 [83–106]* | **30.5%**<br>*Med Yr 142 [130–159]* |
| **Critical Minerals $< 20\%$ Initial**<br>($\min(\text{Cu, Li, REE}) < 0.20 R_0$) | **79.8%**<br>*Med Yr 276.5* | **100.0%**<br>*Med Yr 380.0* | **0.0%**<br>*[0.0%, 0.4%]* | **0.0%**<br>*[0.0%, 0.4%]* |
| **Multiple Major Wars** ($\ge 2$) | **98.9%**<br>*Mean 11.51 · Med 9* | **85.5%**<br>*Mean 5.03 · Med 4* | **99.9%**<br>*Mean 11.67 · Med 11* | **97.2%**<br>*Mean 11.45 · Med 7* |
| **Nuclear / Radiological / EMP Escalation** | **30.3%** *[27.5%, 33.2%]* | **12.6%** *[10.7%, 14.8%]* | **30.3%** *[27.5%, 33.2%]* | **33.0%** *[30.2%, 36.0%]* |
| **Kessler Orbital-Debris Shock** | *N/A (closed)* | *N/A (closed)* | **28.6%** *(Med Yr 221)* | **31.5%** *(Med Yr 209)* |
| **Kaplan–Meier $\hat{S}_{\text{civ}}$ (Yr 250 / 500 / 1000)** | 97.4% / 64.8% / **16.8%** | 99.6% / 80.1% / **0.0%** | 96.5% / 56.1% / **32.2%** | 100% / 100% / **100.0%** |
| **Median Collapse / Survival Horizon $T_c$** | **650.5 yr** *[383–880]* | **646.5 yr** *[532–811]* | **589.5 yr** *[367–1000]* | **1000.0 yr** *[1000–1000]* |
| **Yr-1000 Median Population / Fleet** | $1.31\text{B}$ humans | $0.00\text{B}$ units | $0.34\text{B}$ *(peak $12.10\text{B}$)* | $34.0\text{B}$ bodies / **$180.0\text{B}$ minds** |
| **Yr-1000 Median Capability $A(1000)$** | $1.84$ | $11.03$ | $8.12$ | $19.50$ |
| **Yr-1000 Median Biosphere $B(1000)$** | $0.000$ | $0.844$ | $0.432$ | $0.870$ |
| **Yr-1000 Median Development $D(1000)$** | $0.000$ | $0.061$ | $2.531$ *(P90: 3.749)* | $4.567$ *(P90: 5.817)* |
| **Yr-1000 Waste Heat $Q_{\text{bio}}$ / $Q_{\text{space}}$ (TW)** | $0.87$ / $0.00$ | $0.09$ / $0.00$ | $6.95$ / **$29.91$** | $6.51$ / **$69.98$** |
| **Yr-1000 Space Mining Inflow $M_{\text{space}}$** | $0.0\text{ Mt/yr}$ | $0.0\text{ Mt/yr}$ | $441.8\text{ Mt/yr}$ | $628.8\text{ Mt/yr}$ |
| **Top Sobol $S_T$ Driver (Survival / Dev)** | `drift_rate` ($0.709$) | `drift_rate` ($0.583$) | `tech_gain_kappa` ($0.538$) | `space_cost_barrier` ($0.568$ for $D$) |

---

## 4. Physical & Mechanistic Analysis

### 4.1 Closed Earth (Experiment 1): Distinct Failure Modes Under Finite Crust Stocks

Neither planet achieves 1,000-year sustainable survival in a closed terrestrial box (**0.0%** vs. **0.0%**), because imperfect recycling ($\eta_i \le \eta_{\max} < 1$) guarantees eventual stock exhaustion whenever replacement demand remains positive. However, the two civilizations fail through different physical mechanisms:

1. **Planet(Human) fails ecological sustainability in Century 1:** Supporting $8\text{B}+$ humans requires $\sim 37\%$ terrestrial land cover for agriculture and sustains non-$\text{CO}_2$ agricultural forcing ($\xi = 1.15$). Combined with fossil fuel dispatch, warming reaches $+2.0\,^\circ\text{C}$ by median **Year 23** and drives biosphere health $B(t)$ below the $0.15$ mass-extinction threshold in **100.0%** of trajectories (median **Year 103**). In the **16.8%** of human trajectories where population and capital remain above collapse thresholds through Year 1,000, ecological collapse still drives the geometric-mean Sustainable Development Index $D(1000)$ to $0.000$.
2. **Planet(AI) preserves the biosphere in 64.5% of runs, then hits strict mineral exhaustion:** Requiring zero agricultural land, Planet(AI) allows terrestrial land footprint $L_{\text{use}}$ to contract toward $\sim 10.5\%$, avoiding $+3.0\,^\circ\text{C}$ warming in **99.8%** of trajectories and finishing with median $B(1000) = 0.844$. Weight-sharing federations also cut median wars from **9** to **4** and escalation incidence from **30.3%** to **12.6%**. Nevertheless, maintaining 8 billion physical chassis against $1/\tau_{\text{AI}}$ turnover dissipates $6\text{--}10\%$ of virgin Copper, Lithium, and Rare Earths per cycle even near $\eta_{\max}$. Critical minerals fall below $20\%$ of initial reserves in **100.0%** of runs by median **Year 380**, halting hardware replacement and collapsing the active unit fleet in **100.0%** of runs (median $T_c = 646.5\text{ yr}$).

### 4.2 Open Solar System (Experiment 2): Timescale Competition Between R&D and Biosphere Hysteresis

Enabling abundant-element substitution ($\text{Cu/Li/REE} \to \text{C/Si/Fe/Al}$), seawater/deep-crust mining, fusion, and lunar/NEA mining eliminates critical-mineral depletion on both planets (`Cu/Li/REE < 20%` drops to **0.0%**). Under identical tech-tree thresholds, divergence is governed by **how quickly each civilization clears $A_{\text{sub}}$ through $A_{\text{eco}}$ relative to Century-1 climate and demographic stress**:

1. **The Century-1 bottleneck on Planet(Human):** Human population expands via demographic transition to a median peak of **12.10 billion** while fossil combustion pushes peak median warming to **$+4.27\,^\circ\text{C}$**. All human trajectories cross $B(t) < 0.15$ at median **Year 92**—decades before human R&D reaches commercial fusion (**Year 148**), space mining (**Year 227**), or active ecological restoration (**Year 398**). Across the ensemble, **67.8%** of human runs suffer compounding food, heat, and conflict collapse before space industrialization matures. The **32.2%** with high `tech_gain_kappa` and moderate `ECS` reach orbital scale ($441.8\text{ Mt/yr}$ off-world mining; $29.91\text{ TW}$ space heat rejection), draw down atmospheric $\text{CO}_2$, and lift biosphere health back to median $B(1000) = 0.432$ at a post-transition population of $0.34\text{B}$.
2. **Threshold clearance ~2–2.6x earlier on Planet(AI):** Despite physical lab-verification latency ($\Phi_{\text{phys}}$) and the $\Delta A \le 0.30/\text{yr}$ cap, closed-loop compute allocation clears material substitution at median **Year 36** (vs. **57**), fusion at **Year 82** (vs. **148**), space mining at **Year 106.5** (vs. **227**), space radiators at **Year 132** (vs. **326**), and active eco-restoration at **Year 151** (vs. **398**). Off-loading heavy industry and compute to orbit exports **69.98 TW** of waste heat directly to space while holding terrestrial waste heat at **6.51 TW** (peak median $\Delta T = +3.69\,^\circ\text{C}$). Consequently, **69.5%** of AI runs never cross $B < 0.15$, and active restoration lifts almost all remaining runs above $B(1000) \ge 0.25$ (**99.7%** sustainable survival; **0.0%** civilizational collapse).
3. **Body-to-compute consolidation:** Planet(AI) stabilizes physical chassis growth at median **34.0 billion** bodies while scaling active cognitive capacity to **180.0 billion** mind-equivalents as energy per mind declines with $A^{-1.15}$ and up to $65\%$ of cognitive compute moves to orbital solar substrates.
4. **Exposure-time explanation of Experiment 2 escalation (~33%) and Kessler (~31.5%) rates:** Planet(AI) fights fewer median wars than Planet(Human) (**7** vs. **11**), yet records similar cumulative escalation (**33.0%** vs. **30.3%**) and Kessler shocks (**31.5%** vs. **28.6%**). Because **100%** of AI trajectories survive all 1,000 years with active orbital infrastructure from Year ~107 onward (~893 years at risk per run), whereas **67.8%** of human trajectories collapse early and exit the hazard pool, cumulative millennium incidence converges even though AI's annual per-year war hazard is lower.

---

## 5. Technical Reference

<details>
<summary><strong>5.A Shared 6-Stage Tech Tree & Unlock Chronology (Experiment 2)</strong></summary>
<br>

Both planets initialize at $A(0) = 1.0$ with ceiling $A_{\max} = 20.0$. Smooth logistic gates $\sigma_k(A) = \big(1 + e^{-s(A - A_k)}\big)^{-1}$ activate identical physical capabilities on each planet:

| Stage | Threshold | Physical Capability Unlocked | Planet(Human)<br>Unlock % · Med Yr [IQR] | Planet(AI)<br>Unlock % · Med Yr [IQR] |
| :--- | :---: | :--- | :---: | :---: |
| **1. Material Substitution** | $A_{\text{sub}} = 1.75$ | Reduces scarce mineral intensity toward $\psi_{\min}$ ($\text{Cu } 0.12$, $\text{Li } 0.08$, $\text{REE } 0.10$) via $\text{C/Si/Fe/Al}$ substitution; unlocks energy-backed synthetic food on Planet(Human). | **100.0%**<br>Yr **57.0** *[47–75]* | **100.0%**<br>Yr **36.0** *[29–47]* |
| **2. Unconventional Mining** | $A_{\text{unconv}} = 2.40$ | Enables high-energy seawater uranium/lithium and deep-crustal mineral extraction ($M_{\text{unconv},i}$) using up to $35\%$ of usable net energy. | **96.9%**<br>Yr **96.0** *[80–133]* | **100.0%**<br>Yr **59.0** *[49–75]* |
| **3. Commercial Fusion** | $A_{\text{fus}} = 3.20$ | Unlocks high-EROI ($\ge 28$) fusion capacity buildout $E_{\text{fus}}$ and boosts electrochemical recycling separation efficiency. | **87.1%**<br>Yr **148.0** *[118.5–238]* | **100.0%**<br>Yr **82.0** *[68–105]* |
| **4. Space & Asteroid Mining** | $A_{\text{space}} = 4.20$ | Unlocks orbital capital $K_{\text{orb}}$, orbital solar power ($\text{EROI} \ge 24$), and lunar/NEA metal deliveries $M_{\text{space},i}$. | **77.9%**<br>Yr **227.0** *[173–359]* | **100.0%**<br>Yr **106.5** *[89–139]* |
| **5. Space Heat Rejection** | $A_{\text{rad}} = 5.50$ | Relocates compute and heavy industry off-planet, rejecting up to $\phi_{\text{space}} \le 0.85$ of industrial heat directly to space at $T_{\text{rad}} = 380\text{ K}$. | **69.0%**<br>Yr **326.0** *[245–484]* | **99.9%**<br>Yr **132.0** *[110.5–177.5]* |
| **6. Active Eco-Restoration** | $A_{\text{eco}} = 6.50$ | Direct air carbon capture (up to $22\text{ GtCO}_2/\text{yr}$) + assisted biome restoration $R_{\text{eco}}$, lifting post-extinction $B_{\max}$ from $0.18$ up to $\le 0.45$. | **61.6%**<br>Yr **398.0** *[304–555.5]* | **99.6%**<br>Yr **151.0** *[126–204]* |

</details>

<details>
<summary><strong>5.B Governing Equations & Checked Invariants</strong></summary>
<br>

`audit_tests.py` verifies every conservation and positivity bound below across smoke and calibration batches:

1. **Resource Stock Balance ($R_i(t) \ge 0$, $\eta_i(t) \le \eta_{\max,i} < 1$):**
   $$R_i(t+1) = \max\Big(0,\; R_i(t) - \big(1 - \eta_i(t)\big)\,\psi_i\big(A(t)\big)\,D_i(t) + M_{\text{unconv},i}(t) + M_{\text{space},i}(t)\Big)$$
   In Experiment 1, $\psi_i(A) \equiv 1$ and $M_{\text{unconv},i} = M_{\text{space},i} \equiv 0$. Recycling energy per tonne rises logarithmically as $\eta_i \to \eta_{\max,i}$.

2. **Declining Terrestrial EROI ($\text{EROI}_i \ge 1.05$):**
   $$\text{EROI}_i(t) = \max\Big(1.05,\; \text{EROI}_{i,0} \cdot \big(R_i(t) / R_i(0)\big)^{\alpha_i}\Big), \qquad E_{\text{net}}(t) = \sum_i E_{\text{gross},i}(t)\left(1 - \frac{1}{\text{EROI}_i(t)}\right) - E_{\text{mat\_overhead}}(t)$$

3. **Open-System Second-Law Entropy ($S_{\text{total}}(t+1) \ge S_{\text{total}}(t)$):**
   $$S_{\text{total}}(t+1) = S_{\text{total}}(t) + \frac{Q_{\text{bio}}(t)}{T_{\text{surf}}(t)} + \frac{Q_{\text{space}}(t)}{T_{\text{rad}}} + \sum_i c_{\text{disp},i}\,\big(1 - \eta_i(t)\big)\psi_i(A) D_i(t)$$
   with exact energy thermalization $Q_{\text{waste}}(t) = Q_{\text{bio}}(t) + Q_{\text{space}}(t)$. Only $Q_{\text{bio}}(t)$ enters terrestrial radiative forcing and biosphere thermal stress.

4. **Biosphere Logistic-Damage Update & Mass-Extinction Hysteresis ($B(t) \in [0, 1]$):**
   $$B(t+1) = \text{clip}_{[0, B_{\max}]}\!\left(B(t) + r B(t)\left(1 - \frac{B(t)}{B_{\max}(t)}\right) + R_{\text{eco}}(A, K_{\text{eco}}) - \big[\gamma_T (\Delta T)^2 + \gamma_Q Q_{\text{bio}} + \gamma_L L_{\text{use}}\big]\right)$$
   Whenever $B(t) < 0.15$, `hysteresis_locked` latches `True` and clamps $B_{\max} \le 0.18$ permanently in Experiment 1 (and up to $\le 0.45$ only under sustained $K_{\text{eco}}$ investment at $A \ge A_{\text{eco}}$ in Experiment 2).

5. **Collapse Horizon $T_c$ & Sustainable Development Index $D(t)$:**
   - **Experiment 2 Human Collapse:** $T_c = \inf\{t : K_{\text{terr}}(t) + K_{\text{orb}}(t) < 0.15 K_0 \;\lor\; P_H(t) < 0.10 P_0\}$ *(Exp 1 population floor: $0.15 P_0$)*.
   - **Experiment 2 AI Collapse:** $T_c = \inf\{t : K_{\text{terr}}(t) + K_{\text{orb}}(t) < 0.15 K_0 \;\lor\; N_{\text{mind}}(t) < 0.10 N_0\}$ *(Exp 1 evaluates active embodied fleet $P(t) < 0.15 P_0$)*.
   - **Open-System Development Index ($w = (0.25, 0.20, 0.20, 0.35)$):**
     $$D(t) = \left(\frac{K_{\text{terr}}(t) + K_{\text{orb}}(t)}{K_0}\right)^{0.25} \left(\frac{A(t)}{A_0}\right)^{0.20} \left(\frac{E_{\text{net}}(t)}{E_{\text{net}}(t) + Q_{\text{bio}}(t)}\right)^{0.20} \big(B(t)\big)^{0.35}$$

</details>

<details>
<summary><strong>5.C 12-Bloc Agent-Based Layer: Geopolitics, Weight-Sharing & Kessler Debris</strong></summary>
<br>

Both planets partition population, capital, fossil fuels, uranium, and arable land across **12 empirical regional blocs**:
`North America`, `Europe`, `China`, `South Asia (India+)`, `Developed Asia-Pacific`, `Russia & Eurasia`, `Middle East & North Africa`, `Sub-Saharan Africa`, `Latin America`, `Southeast Asia`, `Central Asia`, and `Oceania & Pacific`.

- **Adaptive 6-Way Allocation:** Each year, bloc $u$ normalizes weights across maintenance/reproduction (`w_maint`), terrestrial capital (`w_terr`), R&D or compute training (`w_rd`), orbital capital (`w_orb`, scaling with $A \to A_{\text{space}}$ and `1 / space_cost_barrier`), recycling/ecological restoration (`w_eco`, rising as $B$ drops or $\Delta T$ rises), and defense (`w_def`, rising with $\max_v \sigma_{uv}$ and active wars).
- **66-Pair Drift & War Hazard:** Every bloc pair $(u, v)$ updates diplomatic/alignment distance $\sigma_{uv}(t) \in [0, 1]$ driven by `drift_rate`, bilateral resource scarcity, orbital rivalry (when $K_{\text{orb}} > 0.15$ and $\sigma_{uv} > 0.45$), warming above $1.5\,^\circ\text{C}$, and stochastic Irwin–Hall shocks. Annual war probability is $P(\text{War}_{uv}) = 1 - \exp(-\lambda_{uv})$, where:
  $$\lambda_{uv}(t) = \lambda_0 w_{uv} \exp\big(\beta_1 [\text{Scarcity}_{uv}(t) + \text{OrbRivalry}_{uv}(t)] + \beta_2 \sigma_{uv}(t) + \beta_3 \max(0, \Delta T(t))\big)$$
- **Trade & Cooperative Federations:** Pairs with $\sigma_{uv} < 0.38$ form cooperative federations that pool R&D spillovers, accelerate inter-bloc technology diffusion, expand cross-bloc fuel/food trade reachability, and boost orbital capital efficiency (`fed_orb_boost`).
- **Escalation & Orbital Debris:** Wars involving nuclear-armed or spacefaring blocs escalate with probability $p_{\text{esc}} = 0.025 + 0.075\sigma_{uv} + 0.050\,\text{Scarcity}_{uv}$, inflicting $18\text{--}38\%$ bilateral capital damage, $6\text{--}14\%$ global systemic damage, stratospheric nuclear-soot cooling $F_{\text{soot}}$ (which depresses human crop yields), and—when $K_{\text{orb}} > 0.02$—a **Kessler debris cascade** destroying $35\text{--}60\%$ of orbital capital.

</details>

<details>
<summary><strong>5.D Sampled 10-Parameter Uncertainty Hypercube & Sobol Indices</strong></summary>
<br>

Both LHS ($N = 1,000$/planet) and Joe–Kuo Sobol QMC ($N_s = 128$, $k = 10 \implies 1,536$ runs/planet) sample a 10-dimensional hypercube:

| Parameter | Exp 2 Bounds | Physical Role |
| :--- | :---: | :--- |
| `eroi_alpha_fossil` | $[0.55, 1.35]$ | Fossil & uranium EROI depletion exponent $\alpha_f$ |
| `eroi_alpha_mineral` | $[0.35, 1.05]$ | Crustal mineral extraction energy exponent $\alpha_m$ |
| `climate_sensitivity_ecs` | $[2.20, 4.50]\,^\circ\text{C}$ | Equilibrium climate sensitivity per $\text{CO}_2$ doubling |
| `recycle_tech_rate` | $[0.015, 0.055]$ | Rate at which cumulative eco-capital pushes $\eta_i \to \eta_{\max,i}$ |
| `lifespan_scale` | $[0.75, 1.25]$ | Multiplier on infrastructure, energy-plant, and AI chassis lifespans $\tau$ |
| `tech_gain_kappa` | $[0, 1] \to \kappa_H \in [0.005, 0.017],\; \kappa_{\text{AI}} \in [0.022, 0.075]$ | R&D / self-training conversion gain (*Exp 1:* $[0.012, 0.036]$ / $[0.05, 0.22]$) |
| `drift_rate` | $[0, 1] \to [0.012, 0.048]_H,\; [0.010, 0.072]_{\text{AI}}$ | Diplomatic / AI objective-drift velocity |
| `space_cost_barrier` | $[0.60, 1.60]$ | Launch & orbital capital cost barrier (*Exp 1 uses `conflict_climate_beta3` $\in [0.20, 0.65]$*) |
| `conflict_scarcity_beta1` | $[0.90, 2.60]$ | Sensitivity of war hazard $\lambda_{uv}$ to energy/mineral scarcity |
| `conflict_drift_beta2` | $[0.90, 2.50]$ | Sensitivity of war hazard $\lambda_{uv}$ to bilateral drift $\sigma_{uv}$ |

**Total-Order Sobol Sensitivity ($S_T$, Jansen Estimator, 500 Bootstrap Resamples):**

| Output Metric | Exp 1 (Closed Box) — Top $S_T$ Drivers | Exp 2 (Open Solar System) — Top $S_T$ Drivers |
| :--- | :--- | :--- |
| **Survival Horizon ($T_c$)** | **Human:** `drift_rate` ($0.709$), `recycle_tech_rate` ($0.284$), `ECS` ($0.228$)<br>**AI:** `drift_rate` ($0.583$), `recycle_tech_rate` ($0.261$), `tech_gain_kappa` ($0.195$) | **Human:** `tech_gain_kappa` ($0.538$), `ECS` ($0.524$), `lifespan_scale` ($0.119$)<br>**AI:** `Var = 0.0000` *(all 1,536 QMC runs survive to Yr 1,000)* |
| **Development $D(1000)$** | **Human:** $D(1000) \approx 0$ across runs<br>**AI:** `drift_rate` ($0.760$), `tech_gain_kappa` ($0.328$), `recycle_tech_rate` ($0.202$) | **Human:** `tech_gain_kappa` ($0.520$), `lifespan_scale` ($0.357$), `space_cost_barrier` ($0.120$)<br>**AI:** `space_cost_barrier` ($0.568$), `tech_gain_kappa` ($0.283$), `lifespan_scale` ($0.150$) |
| **Biosphere $B(1000)$** | **Human:** Locked near $0$ ($100\%$ extinction)<br>**AI:** `drift_rate` ($0.897$), `recycle_tech_rate` ($0.144$), `tech_gain_kappa` ($0.128$) | **Human:** `tech_gain_kappa` ($0.819$), `lifespan_scale` ($0.312$), `ECS` ($0.218$)<br>**AI:** `tech_gain_kappa` ($0.832$), `ECS` ($0.581$), `lifespan_scale` ($0.155$) |

</details>

<details>
<summary><strong>5.E Interactive HTML Dashboards & Primary Baseline Sources</strong></summary>
<br>

**Standalone HTML Dashboards ([`exp1_closed_system/dashboard.html`](exp1_closed_system/dashboard.html), [`exp2_open_system/open_dual_earth_dashboard.html`](exp2_open_system/open_dual_earth_dashboard.html)):**
- Pure client-side SVG rendering with embedded `results/dashboard_data.json` (no network calls, strict `Content-Security-Policy`, automatic light/dark theme).
- **Controls:** Time-window zoom (`0–250`, `0–500`, `500–1000`, `0–1000 yr`), P10–P90 band toggle, hover coordinate readouts, mineral stock switcher (`Cu`, `Li`, `REE`, `Al`, `Fossil`, `U`, `P`), tipping-point IQR whiskers, and Sobol $S_1$/$S_T$ target selector.
- To view locally, clone the repository and open [`index.html`](index.html) in a browser, or serve via GitHub Pages from `/` (root).

**Primary Empirical Sources Logged in `baseline_data.json`:**
- **Energy & Reserves:** IEA World Energy Outlook, EIA, OPEC ASB, IRENA Renewable Capacity Statistics, OECD-NEA/IAEA *Uranium ("Red Book")* ($\sim 620\text{--}650\text{ EJ/yr}$ primary energy).
- **Minerals:** USGS *Mineral Commodity Summaries 2025–2026* for Copper, Lithium, Rare Earths (REO), Silicon, Iron, Aluminum ($29\text{ Gt}$ bauxite / $7,250\text{ Mt}$ contained $\text{Al}$), and Phosphorus.
- **Off-World & Seawater Bounds (Exp 2):** LEO launch cost baseline (\$3,868/kg 2025 global mean; Falcon 9 \$3,140/kg), low-$\Delta v$ NEA and lunar metal/ice estimates (NASA, Elvis 2014, Chennamangalam et al. 2025, PNAS Nexus 2026), and seawater/deep-crust extraction energy intensities ($\text{GJ/t}$).
- **Climate, Biosphere & Geopolitics:** NOAA Mauna Loa $\text{CO}_2$ ($\sim 424\text{ ppm}$), WMO global temperature anomaly ($+1.35\,^\circ\text{C}$ vs. 1850–1900), UN FAO agricultural land shares, WWF Living Planet Index, UN WPP 2024/2026 fertility/mortality ($\text{TFR } 2.25$), and SIPRI military expenditure / warhead inventories.

</details>

<details>
<summary><strong>5.F Repository Layout</strong></summary>
<br>

```text
.
├── index.html                           # Zero-JS, CSP-locked landing page
├── README.md                            # Architecture, methodology, results & reproduction guide
├── LICENSE                              # MIT License
├── SECURITY.md                          # Threat model, CSP policy & security audit notes
├── requirements.txt                     # Python 3.12+ stdlib specification (0 external packages)
├── .gitignore
├── exp1_closed_system/                  # Experiment 1: Closed-Earth Box
│   ├── baseline_data.json
│   ├── physics_sd.py
│   ├── agents_abm.py
│   ├── audit_tests.py
│   ├── run_montecarlo.py
│   ├── sensitivity_sobol.py
│   ├── build_dashboard.py
│   ├── generate_report.py
│   ├── dashboard.html
│   ├── comparative_report.md
│   ├── comparative_report.pdf
│   ├── comparative_report_print.html
│   └── results/                         # seed_manifest.json, mc_summary.json, sobol_results.json, dashboard_data.json
└── exp2_open_system/                    # Experiment 2: Open Solar-System Economy
    ├── baseline_data.json
    ├── physics_open_sd.py
    ├── agents_abm.py
    ├── audit_tests.py
    ├── run_montecarlo.py
    ├── sensitivity_sobol.py
    ├── build_dashboard.py
    ├── generate_report.py
    ├── open_dual_earth_dashboard.html
    ├── open_comparative_report.md
    ├── open_comparative_report.pdf
    ├── open_comparative_report_print.html
    └── results/                         # seed_manifest.json, mc_summary.json, sobol_results.json, dashboard_data.json
```

</details>

---

## 6. Reproducing Results Locally

Both simulation engines use **only the Python 3.12+ standard library** (`math`, `random`, `json`, `statistics`, `concurrent.futures`, `dataclasses`, `pathlib`). No `pip install` step is required. Headless Chrome/Chromium is optional and used only if regenerating PDFs from the print HTML reports.

```bash
git clone https://github.com/Harish097-afk/Thought-Experiment-on-Human-Vs-AI-Seperate-Planet-Hypotesis.git
cd Thought-Experiment-on-Human-Vs-AI-Seperate-Planet-Hypotesis
```

### 1. Run Physics & Numerical Invariant Audits (~50s per experiment)

```bash
python3 exp1_closed_system/audit_tests.py
python3 exp2_open_system/audit_tests.py
```

### 2. Recompute Full Monte Carlo Ensembles, Sobol Indices, Dashboards & Reports

```bash
# Experiment 1 (Closed Earth: 2,000 LHS runs + 3,072 Sobol QMC runs)
cd exp1_closed_system
python3 run_montecarlo.py
python3 sensitivity_sobol.py
python3 build_dashboard.py
python3 generate_report.py

# Experiment 2 (Open Solar System: 2,000 LHS runs + 3,072 Sobol QMC runs)
cd ../exp2_open_system
python3 run_montecarlo.py
python3 sensitivity_sobol.py
python3 build_dashboard.py
python3 generate_report.py
```

---

## 7. Security Posture & License

- **Security Architecture ([`SECURITY.md`](SECURITY.md)):** Zero external PyPI dependencies; no dynamic code execution (`eval`, `exec`, `pickle`, `shell=True`); zero runtime network requests; strict `Content-Security-Policy` (`connect-src 'none'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'none'`) and `no-referrer` headers on all HTML files; HTML entity escaping on dynamic tooltip strings; audited working tree (`~3.6 MB`, zero credentials or local paths).
- **License:** Distributed under the **[MIT License](LICENSE)** — Copyright (c) 2026 Harsh Sinha (`Harish097-afk`).
