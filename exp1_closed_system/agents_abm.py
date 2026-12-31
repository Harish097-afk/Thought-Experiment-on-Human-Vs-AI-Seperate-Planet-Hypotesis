"""Layer 2 Agent-Based Model: 12 regional blocs with trade, diplomacy, drift, and emergent conflict.

Pure Python 3.12 standard library implementation, coupled tick-by-tick to Layer 1 System Dynamics.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

from physics_sd import (
    ALL_STOCK_KEYS,
    EJ_PER_TW_YR,
    FOSSIL_KEYS,
    MINERAL_KEYS,
    PlanetState,
    SimParams,
    compute_development_index,
    compute_eroi_value,
    init_planet_state,
    update_biosphere,
    update_climate,
    update_entropy,
    update_recycling_rates,
)

# Bilateral baseline distance matrix sigma_uv(0) across the 12 regional blocs (symmetric, 0 on diagonal).
# Mean off-diagonal ~0.35, reflecting realistic 2026 geopolitical/alliance proximity.
BASE_SIGMA_12: Tuple[Tuple[float, ...], ...] = (
    #  NA    EU    CN   EAP    SA   RUS  MENA   SSA   AND   BRZ  ASEA   CAC
    (0.00, 0.14, 0.56, 0.16, 0.34, 0.68, 0.44, 0.36, 0.30, 0.28, 0.26, 0.22),  # 0 North_America
    (0.14, 0.00, 0.46, 0.20, 0.30, 0.66, 0.42, 0.32, 0.28, 0.26, 0.26, 0.24),  # 1 European_Union_UK
    (0.56, 0.46, 0.00, 0.44, 0.52, 0.26, 0.34, 0.28, 0.32, 0.28, 0.34, 0.38),  # 2 East_Asia_China
    (0.16, 0.20, 0.44, 0.00, 0.28, 0.52, 0.36, 0.34, 0.30, 0.28, 0.22, 0.28),  # 3 East_Asia_Pacific_Adv
    (0.34, 0.30, 0.52, 0.28, 0.00, 0.30, 0.38, 0.30, 0.34, 0.30, 0.24, 0.34),  # 4 South_Asia
    (0.68, 0.66, 0.26, 0.52, 0.30, 0.00, 0.36, 0.36, 0.38, 0.32, 0.38, 0.40),  # 5 Eurasia_Russia
    (0.44, 0.42, 0.34, 0.36, 0.38, 0.36, 0.00, 0.34, 0.36, 0.34, 0.32, 0.38),  # 6 Middle_East_MENA
    (0.36, 0.32, 0.28, 0.34, 0.30, 0.36, 0.34, 0.00, 0.30, 0.26, 0.30, 0.32),  # 7 Sub_Saharan_Africa
    (0.30, 0.28, 0.32, 0.30, 0.34, 0.38, 0.36, 0.30, 0.00, 0.22, 0.32, 0.24),  # 8 South_America_Andes
    (0.28, 0.26, 0.28, 0.28, 0.30, 0.32, 0.34, 0.26, 0.22, 0.00, 0.30, 0.24),  # 9 Brazil_Mercosur
    (0.26, 0.26, 0.34, 0.22, 0.24, 0.38, 0.32, 0.30, 0.32, 0.30, 0.00, 0.30),  # 10 Southeast_Asia_ASEAN
    (0.22, 0.24, 0.38, 0.28, 0.34, 0.40, 0.38, 0.32, 0.24, 0.24, 0.30, 0.00),  # 11 Central_America_Caribbean
)

# Projection / adjacency weights (1.0 = contiguous or global power projection; 0.35 = distant non-major pair)
ADJACENT_PAIRS = {
    (0, 1), (0, 2), (0, 3), (0, 5), (0, 6), (0, 8), (0, 9), (0, 11),
    (1, 2), (1, 5), (1, 6), (1, 7),
    (2, 3), (2, 4), (2, 5), (2, 6), (2, 10),
    (3, 10),
    (4, 5), (4, 6), (4, 10),
    (5, 6),
    (6, 7),
    (8, 9), (8, 11),
    (9, 11),
}

# Precomputed pair list and weights
PAIR_LIST: List[Tuple[int, int, float]] = [
    (u, v, 1.0 if (u, v) in ADJACENT_PAIRS else 0.35)
    for u in range(12)
    for v in range(u + 1, 12)
]

# Resource stock mapping to baseline regional share keys
SHARE_KEY_MAP: Dict[str, str] = {
    "oil": "oil_share",
    "natural_gas": "gas_share",
    "coal": "coal_share",
    "uranium": "uranium_share",
    "copper": "copper_share",
    "lithium": "lithium_share",
    "ree": "ree_share",
    "silicon": "silicon_share",
    "iron": "iron_share",
    "phosphorus": "phosphorus_share",
}

# Baseline industrial/non-body mineral demand (Mt/yr at K=1, P=8e9)
HUMAN_BASE_MINERAL_DEMAND = {
    "copper": 23.0,
    "lithium": 0.29,
    "ree": 0.39,
    "silicon": 9.6,
    "iron": 1600.0,
    "phosphorus": 250.0,
}

# Embodied mineral intensity per AI humanoid body (Mt per 1e9 bodies = kg/body)
# At P = 8e9 bodies, embodied copper is 44 Mt; at tau_body ~ 11 yr, ~4.0 Mt/yr turnover.
AI_BODY_INTENSITY_MT_PER_BILLION = {
    "copper": 5.5,
    "lithium": 0.9,
    "ree": 0.8,
    "silicon": 2.0,
    "iron": 40.0,
    "phosphorus": 0.0,
}

# Baseline non-body industrial/grid/datacenter mineral demand on Planet(AI) (Mt/yr at K=1)
AI_INFRA_BASE_MINERAL_DEMAND = {
    "copper": 19.0,
    "lithium": 0.30,
    "ree": 0.38,
    "silicon": 12.0,
    "iron": 1400.0,
    "phosphorus": 0.0,
}

# Mining energy overhead at Year 0 (EJ per Mt virgin mined)
MINING_ENERGY_EJ_PER_MT_0 = {
    "copper": 0.085,
    "lithium": 0.140,
    "ree": 0.220,
    "silicon": 0.065,
    "iron": 0.012,
    "phosphorus": 0.008,
}

# Base conflict hazard rate calibrated so 2026 baseline yields plausible multi-century major-war rates
LAMBDA_0_HUMAN = 0.000085
LAMBDA_0_AI = 0.000065


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def simulate_planet(
    planet_type: str,
    params: SimParams,
    baseline: Dict,
    seed: int,
    n_years: int = 1000,
    record_series: bool = True,
) -> Dict:
    """Run a single 1,000-year trajectory for either 'human' or 'ai'."""
    if planet_type not in ("human", "ai"):
        raise ValueError(f"Invalid planet_type: {planet_type}")

    rng = random.Random(seed)
    state: PlanetState = init_planet_state(planet_type, baseline)
    M = int(baseline["regional_blocs"]["count"])
    nuclear_armed: List[bool] = list(baseline["regional_blocs"]["nuclear_armed"])
    arable_share: List[float] = list(baseline["regional_blocs"]["arable_land_share"])

    e_data = baseline["energy"]
    m_data = baseline["minerals"]
    cbg = baseline["climate_biosphere_geopolitics"]

    P0_global = state.P
    K0_global = state.K
    T_preind_K = float(cbg["temp_preindustrial_K"])
    gtco2_per_ppm = float(cbg["GtCO2_per_ppm"])
    ext_thresh = float(cbg["mass_extinction_threshold"])
    hyst_cap = float(cbg["hysteresis_ceiling"])
    dispersion_coeffs = {m: float(m_data[m]["dispersion_entropy_coeff_EJ_per_K_Mt"]) for m in MINERAL_KEYS}

    co2_int = {k: float(e_data[k]["co2_intensity_GtCO2_per_EJ"]) for k in FOSSIL_KEYS}
    eroi0_energy = {
        "oil": float(e_data["oil"]["eroi_0"]),
        "natural_gas": float(e_data["natural_gas"]["eroi_0"]),
        "coal": float(e_data["coal"]["eroi_0"]),
        "uranium": float(e_data["uranium"]["eroi_0"]),
        "renewables": float(e_data["renewables"]["eroi_0"]),
    }
    base_u_ej_per_mt = float(e_data["uranium"]["energy_per_Mt_U_EJ"])

    # Initialize 12 regional blocs with IDENTICAL endowments across both planets
    rb = baseline["regional_blocs"]
    P_reg = [P0_global * float(s) for s in rb["population_share"]]
    K_reg = [K0_global * float(s) for s in rb["capital_share"]]
    A_reg = [state.A] * M
    E_ren_reg = [state.E_ren_EJ * float(s) for s in rb["capital_share"]]
    nuclear_cap_reg = [float(e_data["uranium"]["annual_primary_supply_EJ_yr"]) * float(s) for s in rb["capital_share"]]

    # Regional resource stocks R_reg[key][u]
    R_reg: Dict[str, List[float]] = {
        k: [state.R0[k] * float(rb[SHARE_KEY_MAP[k]][u]) for u in range(M)]
        for k in ALL_STOCK_KEYS
    }
    # Regional diplomatic / alignment distance matrix (mutable copy)
    sigma: List[List[float]] = [list(row) for row in BASE_SIGMA_12]
    # Active war timers indexed by pair index 0..65 (turns remaining > 0 means currently fighting)
    war_rem: List[int] = [0] * 66

    # Effective planet-specific parameters mapped from standardized [0, 1] inputs
    kappa = params.effective_kappa(planet_type)
    drift_rate = params.effective_drift_rate(planet_type)
    alpha_f = params.eroi_alpha_fossil
    alpha_m = params.eroi_alpha_mineral
    ecs = params.climate_sensitivity_ecs
    rec_rate = params.recycle_tech_rate
    life_scale = params.lifespan_scale
    beta1 = params.conflict_scarcity_beta1
    beta2 = params.conflict_drift_beta2
    beta3 = params.conflict_climate_beta3

    if planet_type == "human":
        tau_infra = 27.0 * life_scale
        A_max = 4.5
        lambda_0 = LAMBDA_0_HUMAN
    else:
        tau_infra = 20.0 * life_scale
        A_max = 12.0
        lambda_0 = LAMBDA_0_AI

    delta_infra = 1.0 / tau_infra

    # Base fossil shares of non-ren/non-nuc demand
    base_fossil_demand = {
        "oil": float(e_data["oil"]["annual_consumption_EJ_yr"]),
        "natural_gas": float(e_data["natural_gas"]["annual_consumption_EJ_yr"]),
        "coal": float(e_data["coal"]["annual_consumption_EJ_yr"]),
    }
    base_fossil_total = sum(base_fossil_demand.values())
    fossil_mix0 = {k: base_fossil_demand[k] / base_fossil_total for k in FOSSIL_KEYS}
    R0_fossil_total = state.R0["oil"] + state.R0["natural_gas"] + state.R0["coal"]

    # Tracking metrics & tipping points
    cumulative_wars = 0
    cumulative_escalations = 0
    ever_extinct = state.B < ext_thresh
    collapse_year: Optional[int] = None
    yr_fossil_20: Optional[int] = None
    yr_mineral_20: Optional[int] = None
    yr_bio_extinct: Optional[int] = 0 if ever_extinct else None
    yr_temp_2C: Optional[int] = 0 if state.delta_T_C >= 2.0 else None
    yr_temp_3C: Optional[int] = 0 if state.delta_T_C >= 3.0 else None
    yr_first_war: Optional[int] = None
    yr_first_esc: Optional[int] = None

    # Save Year-0 initial snapshot for audit tests
    init_snapshot = {
        "R0": dict(state.R0),
        "E_ren_EJ": state.E_ren_EJ,
        "C_atm_ppm": state.C_atm_ppm,
        "delta_T_C": state.delta_T_C,
        "B": state.B,
        "P": state.P,
        "K": state.K,
        "A": state.A,
        "S_EJ_per_K": state.S_EJ_per_K,
        "Q_waste_TW": state.Q_waste_TW,
        "L_use": state.L_use,
        "bloc_K": list(K_reg),
        "bloc_P": list(P_reg),
    }

    # Optional time-series recording
    ts: Dict[str, List] = {}
    if record_series:
        n_pts = n_years + 1
        ts = {
            "year": list(range(n_pts)),
            "K": [0.0] * n_pts,
            "P": [0.0] * n_pts,
            "A": [0.0] * n_pts,
            "B": [0.0] * n_pts,
            "B_max": [0.0] * n_pts,
            "D": [0.0] * n_pts,
            "delta_T": [0.0] * n_pts,
            "CO2": [0.0] * n_pts,
            "Q_waste_TW": [0.0] * n_pts,
            "E_net_TW": [0.0] * n_pts,
            "E_ren_EJ": [0.0] * n_pts,
            "S_EJ_per_K": [0.0] * n_pts,
            "L_use": [0.0] * n_pts,
            "cum_wars": [0] * n_pts,
            "fossil_frac": [0.0] * n_pts,
            "copper_frac": [0.0] * n_pts,
            "lithium_frac": [0.0] * n_pts,
            "ree_frac": [0.0] * n_pts,
            "uranium_frac": [0.0] * n_pts,
            "phosphorus_frac": [0.0] * n_pts,
            "silicon_frac": [0.0] * n_pts,
            "iron_frac": [0.0] * n_pts,
            "eta_copper": [0.0] * n_pts,
            "eta_lithium": [0.0] * n_pts,
            "eta_ree": [0.0] * n_pts,
            "mean_sigma": [0.0] * n_pts,
        }

        def _rec(t_idx: int) -> None:
            ts["K"][t_idx] = state.K
            ts["P"][t_idx] = state.P
            ts["A"][t_idx] = state.A
            ts["B"][t_idx] = state.B
            ts["B_max"][t_idx] = state.B_max
            ts["D"][t_idx] = state.D_index
            ts["delta_T"][t_idx] = state.delta_T_C
            ts["CO2"][t_idx] = state.C_atm_ppm
            ts["Q_waste_TW"][t_idx] = state.Q_waste_TW
            ts["E_net_TW"][t_idx] = state.E_net_TW
            ts["E_ren_EJ"][t_idx] = state.E_ren_EJ
            ts["S_EJ_per_K"][t_idx] = state.S_EJ_per_K
            ts["L_use"][t_idx] = state.L_use
            ts["cum_wars"][t_idx] = cumulative_wars
            f_rem = state.R["oil"] + state.R["natural_gas"] + state.R["coal"]
            ts["fossil_frac"][t_idx] = f_rem / R0_fossil_total
            ts["copper_frac"][t_idx] = state.R["copper"] / state.R0["copper"]
            ts["lithium_frac"][t_idx] = state.R["lithium"] / state.R0["lithium"]
            ts["ree_frac"][t_idx] = state.R["ree"] / state.R0["ree"]
            ts["uranium_frac"][t_idx] = state.R["uranium"] / state.R0["uranium"]
            ts["phosphorus_frac"][t_idx] = state.R["phosphorus"] / state.R0["phosphorus"]
            ts["silicon_frac"][t_idx] = state.R["silicon"] / state.R0["silicon"]
            ts["iron_frac"][t_idx] = state.R["iron"] / state.R0["iron"]
            ts["eta_copper"][t_idx] = state.eta["copper"]
            ts["eta_lithium"][t_idx] = state.eta["lithium"]
            ts["eta_ree"][t_idx] = state.eta["ree"]
            s_sum = 0.0
            for uu in range(M):
                for vv in range(uu + 1, M):
                    s_sum += sigma[uu][vv]
            ts["mean_sigma"][t_idx] = s_sum / 66.0

        _rec(0)

    # Scratch containers reused every tick to reduce GC overhead
    eroi_curr: Dict[str, float] = dict(eroi0_energy)
    virgin_min_global: Dict[str, float] = {m: 0.0 for m in MINERAL_KEYS}

    # Main annual tick loop: t = 0 .. n_years - 1 -> computes state at t + 1
    for t in range(n_years):
        # 1. Global remaining fractions & current EROI
        R_glob = state.R
        R0_glob = state.R0
        frac_glob: Dict[str, float] = {k: R_glob[k] / R0_glob[k] for k in ALL_STOCK_KEYS}

        for k in ("oil", "natural_gas", "coal", "uranium"):
            eroi_curr[k] = compute_eroi_value(eroi0_energy[k], frac_glob[k], alpha_f)

        min_crit_frac = min(frac_glob["copper"], frac_glob["lithium"], frac_glob["ree"])
        A_glob = state.A
        eroi_ren = 14.0 * (1.0 + 0.30 * math.log(max(1.0, A_glob))) * (0.45 + 0.55 * (max(0.0, min_crit_frac) ** 0.25))
        eroi_curr["renewables"] = 1.05 if eroi_ren < 1.05 else eroi_ren

        # Check mineral extraction energy multiplier (capped at 12x crustal/seawater energy floor)
        mine_e_mult: Dict[str, float] = {}
        for m in MINERAL_KEYS:
            fm = max(1e-6, frac_glob[m])
            mult = fm ** (-alpha_m)
            mine_e_mult[m] = 12.0 if mult > 12.0 else mult

        # 2. Compute mean pairwise alignment sigma & AI federation factor Phi_feedback
        sigma_sum = 0.0
        fed_pairs = 0
        for u in range(M):
            row_u = sigma[u]
            for v in range(u + 1, M):
                sv = row_u[v]
                sigma_sum += sv
                if sv < 0.42:
                    fed_pairs += 1
        mean_sigma = sigma_sum / 66.0
        fed_share = fed_pairs / 66.0

        # Active war load per bloc
        war_stress_u = [0.0] * M
        for pidx, (u, v, _w) in enumerate(PAIR_LIST):
            if war_rem[pidx] > 0:
                war_stress_u[u] += 1.0
                war_stress_u[v] += 1.0

        # 3. Compute per-bloc energy demand & mineral demand
        # Global technology material efficiency factors (strictly positive demand floor > 0)
        a_pos = A_glob if A_glob > 1.0 else 1.0
        mat_eff_cu = 0.14 + 0.86 * (a_pos ** -0.45)
        mat_eff_li_ree = 0.10 + 0.90 * (a_pos ** -0.55)
        log_a_glob = math.log(a_pos)
        log_A_reg = [math.log(a) if a > 1.0 else 0.0 for a in A_reg]
        tau_body_ai = (11.0 * life_scale) * (1.0 + 0.12 * log_a_glob)
        delta_body_ai = 1.0 / tau_body_ai

        # Breeder uranium energy multiplier once A > 1.8 (fast reactors/closed cycle)
        if A_glob > 1.8:
            u_breeder_mult = 1.0 + 2.8 * (A_glob - 1.8)
            if u_breeder_mult > 15.0:
                u_breeder_mult = 15.0
        else:
            u_breeder_mult = 1.0
        u_ej_per_mt = base_u_ej_per_mt * u_breeder_mult

        E_demand_u = [0.0] * M
        is_human = planet_type == "human"
        for u in range(M):
            pu_rel = P_reg[u] / P0_global
            ku_rel = K_reg[u] / K0_global
            au = A_reg[u] if A_reg[u] > 1.0 else 1.0
            if is_human:
                base_e = 605.0 * (0.45 * pu_rel + 0.55 * ku_rel) * (au ** -0.22)
                E_demand_u[u] = base_e if base_e > 0.0 else 0.0
            else:
                body_e = 605.0 * (0.50 * pu_rel + 0.50 * ku_rel) * (0.55 + 0.45 * (au ** -0.15))
                train_e = 35.0 * ku_rel * (1.0 + 0.28 * log_A_reg[u])
                val_e = body_e + train_e
                E_demand_u[u] = val_e if val_e > 0.0 else 0.0

        # Effective trade reachability per bloc (normalized over rest-of-world capital, open if sigma < 0.85)
        trade_access = [0.0] * M
        k_glob_safe = state.K if state.K > 1e-6 else 1e-6
        for u in range(M):
            acc = 0.0
            row_u = sigma[u]
            rest_k = k_glob_safe - K_reg[u]
            if rest_k < 1e-6:
                rest_k = 1e-6
            for v in range(M):
                if v != u and row_u[v] < 0.85 and K_reg[v] > 1e-4:
                    acc += (1.0 - 0.50 * row_u[v]) * (K_reg[v] / rest_k)
            val_tr = 1.12 * acc
            trade_access[u] = 0.0 if val_tr < 0.0 else (1.0 if val_tr > 1.0 else val_tr)

        # 4. Energy dispatch & extraction (global stocks updated from sum of regional draws)
        gross_fossil_used = {"oil": 0.0, "natural_gas": 0.0, "coal": 0.0}
        gross_u_used = 0.0
        gross_ren_used = 0.0
        emissions_GtCO2 = 0.0
        energy_shortfall_u = [0.0] * M

        # Renewables target share grows endogenously with investment/clean R&D (E_ren_reg)
        for u in range(M):
            ed = E_demand_u[u]
            if ed <= 1e-9:
                continue
            # Use local renewable generation first
            ren_u = min(ed, E_ren_reg[u])
            rem = ed - ren_u
            gross_ren_used += ren_u

            # Nuclear second
            nuc_want = min(rem, nuclear_cap_reg[u])
            if nuc_want > 0.0:
                u_mt_need = nuc_want / u_ej_per_mt
                u_local = R_reg["uranium"][u]
                u_from_local = min(u_local, u_mt_need)
                R_reg["uranium"][u] -= u_from_local
                u_deficit = u_mt_need - u_from_local
                u_from_trade = 0.0
                if u_deficit > 0.0:
                    u_max_trade = u_deficit * trade_access[u]
                    sig_u = sigma[u]
                    for v in range(M):
                        if v == u or sig_u[v] >= 0.72:
                            continue
                        avail_v = R_reg["uranium"][v]
                        if avail_v > 0.0:
                            take = avail_v if avail_v < u_max_trade else u_max_trade
                            R_reg["uranium"][v] -= take
                            u_from_trade += take
                            u_max_trade -= take
                            if u_max_trade <= 1e-12:
                                break
                u_got = u_from_local + u_from_trade
                nuc_got = u_got * u_ej_per_mt
                gross_u_used += nuc_got
                rem -= nuc_got

            # Fossils fill remaining demand (oil, natural_gas, coal; substitute across remaining fuels if one runs short)
            if rem > 0.0:
                fossil_rem = rem
                sig_u = sigma[u]
                for k in FOSSIL_KEYS:
                    want_k = rem * fossil_mix0[k]
                    loc_k = R_reg[k][u]
                    take_loc = loc_k if loc_k < want_k else want_k
                    R_reg[k][u] -= take_loc
                    deficit_k = want_k - take_loc
                    got_k = take_loc
                    if deficit_k > 0.0:
                        max_tr = deficit_k * trade_access[u]
                        for v in range(M):
                            if v == u or sig_u[v] >= 0.72:
                                continue
                            av = R_reg[k][v]
                            if av > 0.0:
                                tr = av if av < max_tr else max_tr
                                R_reg[k][v] -= tr
                                got_k += tr
                                max_tr -= tr
                                if max_tr <= 1e-12:
                                    break
                    gross_fossil_used[k] += got_k
                    emissions_GtCO2 += got_k * co2_int[k]
                    fossil_rem -= got_k
                # Cross-fuel substitution if one fossil depletes
                if fossil_rem > 1e-6:
                    for k in ("coal", "natural_gas", "oil"):
                        if fossil_rem <= 1e-6:
                            break
                        want_sub = fossil_rem
                        take_loc = R_reg[k][u] if R_reg[k][u] < want_sub else want_sub
                        R_reg[k][u] -= take_loc
                        got_sub = take_loc
                        rem_sub = want_sub - take_loc
                        if rem_sub > 0.0:
                            max_tr = rem_sub * trade_access[u]
                            for v in range(M):
                                if v == u or sig_u[v] >= 0.72:
                                    continue
                                av = R_reg[k][v]
                                if av > 0.0:
                                    tr = av if av < max_tr else max_tr
                                    R_reg[k][v] -= tr
                                    got_sub += tr
                                    max_tr -= tr
                                    if max_tr <= 1e-12:
                                        break
                        gross_fossil_used[k] += got_sub
                        emissions_GtCO2 += got_sub * co2_int[k]
                        fossil_rem -= got_sub

        # Recompute global fuel stocks from regional sums
        for k in ("oil", "natural_gas", "coal", "uranium"):
            s_val = 0.0
            arr = R_reg[k]
            for u in range(M):
                if arr[u] < 0.0:
                    arr[u] = 0.0
                s_val += arr[u]
            R_glob[k] = s_val

        # Exact global gross and net energy
        E_gross_total_EJ = (
            gross_fossil_used["oil"]
            + gross_fossil_used["natural_gas"]
            + gross_fossil_used["coal"]
            + gross_u_used
            + gross_ren_used
        )
        E_net_EJ_raw = (
            gross_fossil_used["oil"] * (1.0 - 1.0 / eroi_curr["oil"])
            + gross_fossil_used["natural_gas"] * (1.0 - 1.0 / eroi_curr["natural_gas"])
            + gross_fossil_used["coal"] * (1.0 - 1.0 / eroi_curr["coal"])
            + gross_u_used * (1.0 - 1.0 / eroi_curr["uranium"])
            + gross_ren_used * (1.0 - 1.0 / eroi_curr["renewables"])
        )

        # Refine regional energy shortfall accurately using global supply ratio
        E_demand_global = sum(E_demand_u)
        glob_e_ratio = _clamp01(E_gross_total_EJ / max(E_demand_global, 1e-9))
        for u in range(M):
            loc_e_pot = (
                E_ren_reg[u]
                + nuclear_cap_reg[u]
                + 0.04 * (R_reg["oil"][u] + R_reg["natural_gas"][u] + R_reg["coal"][u])
            )
            self_cov = _clamp01(loc_e_pot / max(E_demand_u[u], 1e-9))
            eff_cov = min(1.0, self_cov + (1.0 - self_cov) * trade_access[u] * glob_e_ratio)
            energy_shortfall_u[u] = max(0.0, 1.0 - eff_cov)

        # 5. Mineral demand, imperfect recycling, depletion, and mining energy overhead
        eta_glob = state.eta
        for m in MINERAL_KEYS:
            virgin_min_global[m] = 0.0

        min_shortfall_u = [0.0] * M
        total_mining_energy_EJ = 0.0
        min_supply_ratio: Dict[str, float] = {}

        # Clear mineral demand regionally with trade friction sigma_uv (weighted critical-mineral shortfall)
        for m in MINERAL_KEYS:
            one_minus_eta = 1.0 - eta_glob[m]
            supplied_virgin = 0.0
            d_tot = 0.0
            arr = R_reg[m]
            if is_human:
                base_m = HUMAN_BASE_MINERAL_DEMAND[m]
                if m == "phosphorus":
                    eff_m = 1.0
                    w_sf = 0.35
                elif m == "copper":
                    eff_m = mat_eff_cu
                    w_sf = 0.35
                elif m == "iron":
                    eff_m = mat_eff_cu
                    w_sf = 0.15
                elif m == "lithium":
                    eff_m = mat_eff_li_ree
                    w_sf = 0.15
                elif m == "ree":
                    eff_m = mat_eff_li_ree
                    w_sf = 0.0
                else:
                    eff_m = mat_eff_cu
                    w_sf = 0.0
                for u in range(M):
                    d_u = base_m * (0.45 * (P_reg[u] / P0_global) + 0.55 * (K_reg[u] / K0_global)) * eff_m
                    d_tot += d_u
                    virgin_need_u = d_u * one_minus_eta
                    if virgin_need_u <= 0.0:
                        continue
                    loc_take = arr[u] if arr[u] < virgin_need_u else virgin_need_u
                    arr[u] -= loc_take
                    deficit = virgin_need_u - loc_take
                    tr_take = 0.0
                    if deficit > 0.0:
                        max_tr = deficit * trade_access[u]
                        sig_u = sigma[u]
                        for v in range(M):
                            if v == u or sig_u[v] >= 0.85:
                                continue
                            av = arr[v]
                            if av > 0.0:
                                tr = av if av < max_tr else max_tr
                                arr[v] -= tr
                                tr_take += tr
                                max_tr -= tr
                                if max_tr <= 1e-12:
                                    break
                    got_v = loc_take + tr_take
                    supplied_virgin += got_v
                    if w_sf > 0.0:
                        min_shortfall_u[u] += w_sf * (1.0 - got_v / virgin_need_u)
            else:
                if m == "copper":
                    eff_m = mat_eff_cu
                    w_sf = 0.40
                elif m == "lithium":
                    eff_m = mat_eff_li_ree
                    w_sf = 0.30
                elif m == "ree":
                    eff_m = mat_eff_li_ree
                    w_sf = 0.25
                elif m == "silicon":
                    eff_m = mat_eff_cu
                    w_sf = 0.05
                else:
                    eff_m = mat_eff_cu
                    w_sf = 0.0
                b_m = AI_BODY_INTENSITY_MT_PER_BILLION[m] * delta_body_ai * eff_m
                i_m = AI_INFRA_BASE_MINERAL_DEMAND[m] * eff_m
                for u in range(M):
                    d_u = b_m * (P_reg[u] / 1e9) + i_m * (K_reg[u] / K0_global)
                    d_tot += d_u
                    virgin_need_u = d_u * one_minus_eta
                    if virgin_need_u <= 0.0:
                        continue
                    loc_take = arr[u] if arr[u] < virgin_need_u else virgin_need_u
                    arr[u] -= loc_take
                    deficit = virgin_need_u - loc_take
                    tr_take = 0.0
                    if deficit > 0.0:
                        max_tr = deficit * trade_access[u]
                        sig_u = sigma[u]
                        for v in range(M):
                            if v == u or sig_u[v] >= 0.85:
                                continue
                            av = arr[v]
                            if av > 0.0:
                                tr = av if av < max_tr else max_tr
                                arr[v] -= tr
                                tr_take += tr
                                max_tr -= tr
                                if max_tr <= 1e-12:
                                    break
                    got_v = loc_take + tr_take
                    supplied_virgin += got_v
                    if w_sf > 0.0:
                        min_shortfall_u[u] += w_sf * (1.0 - got_v / virgin_need_u)

            virgin_min_global[m] = supplied_virgin
            if d_tot <= 1e-12:
                min_supply_ratio[m] = 1.0
                continue
            g_sum = 0.0
            for u in range(M):
                if arr[u] < 0.0:
                    arr[u] = 0.0
                g_sum += arr[u]
            R_glob[m] = g_sum

            need_tot_v = d_tot * one_minus_eta
            r_sup = supplied_virgin / (need_tot_v if need_tot_v > 1e-12 else 1e-12)
            min_supply_ratio[m] = 0.0 if r_sup < 0.0 else (1.0 if r_sup > 1.0 else r_sup)
            total_mining_energy_EJ += supplied_virgin * MINING_ENERGY_EJ_PER_MT_0[m] * mine_e_mult[m]

        # Deduct mineral extraction energy overhead (cannot drive net energy negative)
        mine_ded = total_mining_energy_EJ if total_mining_energy_EJ < 0.65 * E_net_EJ_raw else 0.65 * E_net_EJ_raw
        E_net_EJ = E_net_EJ_raw - mine_ded
        if E_net_EJ < 0.05 * E_net_EJ_raw:
            E_net_EJ = 0.05 * E_net_EJ_raw
        E_net_TW = E_net_EJ / EJ_PER_TW_YR
        Q_waste_TW = E_gross_total_EJ / EJ_PER_TW_YR

        state.Q_waste_TW = Q_waste_TW
        state.E_net_TW = E_net_TW

        # 6. Five-way bloc budget allocation & tech/self-training dynamics
        if not is_human:
            R_min_factor = (
                0.40 * min_supply_ratio["copper"]
                + 0.30 * min_supply_ratio["lithium"]
                + 0.25 * min_supply_ratio["ree"]
                + 0.05 * min_supply_ratio["silicon"]
            )
        else:
            R_min_factor = (
                0.35 * min_supply_ratio["copper"]
                + 0.15 * min_supply_ratio["iron"]
                + 0.35 * min_supply_ratio["phosphorus"]
                + 0.15 * min_supply_ratio["lithium"]
            )
        R_min_factor = _clamp01(R_min_factor)

        # Compute planetary Scarcity per bloc
        heat_stress_raw = (state.delta_T_C - 1.5) / 5.5
        heat_stress = 0.0 if heat_stress_raw < 0.0 else (1.0 if heat_stress_raw > 1.0 else heat_stress_raw)
        bio_sc_pen = 0.25 * (0.30 - state.B) / 0.30 if (is_human and state.B < 0.30) else 0.0
        scarcity_u = [0.0] * M
        for u in range(M):
            sc = 0.45 * energy_shortfall_u[u] + 0.40 * min_shortfall_u[u] + 0.15 * heat_stress + bio_sc_pen
            scarcity_u[u] = 0.0 if sc < 0.0 else (1.0 if sc > 1.0 else sc)

        # Allocate clean-tech, diplomacy, maintenance, growth/training, military
        fossil_eroi_avg = (eroi_curr["oil"] + eroi_curr["natural_gas"] + eroi_curr["coal"]) / 3.0
        cu_raw = (state.delta_T_C - 1.2) / 3.5
        climate_urgency = 0.0 if cu_raw < 0.0 else (1.0 if cu_raw > 1.0 else cu_raw)
        eu_raw = (14.0 - fossil_eroi_avg) / 10.0
        eroi_urgency = 0.0 if eu_raw < 0.0 else (1.0 if eu_raw > 1.0 else eu_raw)

        urg = climate_urgency if climate_urgency > eroi_urgency else eroi_urgency
        clean_share_base = 0.14 + 0.24 * urg
        if not is_human:
            clean_share_base += 0.06  # faster renewable/nuclear capex mobilization
        rec_effort_tick = 0.0
        C_train_global = 0.0

        A_delta_reg = [0.0] * M
        k_state_safe = state.K if state.K > 1e-6 else 1e-6
        k0_safe = K0_global if K0_global > 1e-9 else 1e-9
        cu_si_ree_gate = (
            0.35 * min_supply_ratio["silicon"]
            + 0.35 * min_supply_ratio["copper"]
            + 0.30 * min_supply_ratio["ree"]
        )
        maint_share = 0.34 if is_human else 0.36
        for u in range(M):
            ku = K_reg[u]
            if ku < 1e-6 or P_reg[u] < 1.0:
                continue
            ws = war_stress_u[u]
            mil_raw = 0.025 + 0.14 * scarcity_u[u] + 0.08 * mean_sigma + 0.06 * ws
            mil_share = 0.28 if mil_raw > 0.28 else mil_raw
            dip_share = 0.03 + 0.04 * (1.0 - (1.0 if ws > 1.0 else ws))
            cl_raw = clean_share_base * (1.0 - 0.5 * mil_share)
            clean_share = 0.42 if cl_raw > 0.42 else cl_raw
            gr_raw = 1.0 - mil_share - dip_share - clean_share - maint_share
            growth_share = 0.05 if gr_raw < 0.05 else gr_raw

            log_au = log_A_reg[u]
            e_share_u = (ku / k_state_safe) * E_net_EJ
            rec_effort_tick += clean_share * (ku / k0_safe) * (1.0 + 0.25 * log_au)

            # Expand renewable and nuclear capacity using clean share & mineral availability
            ren_build_mult = (0.30 + 0.70 * R_min_factor) * (1.0 + 0.35 * log_au)
            ren_add = 0.18 * (clean_share * e_share_u) * ren_build_mult
            ren_dep = 1.0 / (30.0 * life_scale * (1.0 + 0.10 * log_au))
            er_new = E_ren_reg[u] * (1.0 - ren_dep) + ren_add
            E_ren_reg[u] = er_new if er_new > 0.0 else 0.0

            nuc_add = 0.025 * (clean_share * e_share_u) * (0.4 + 0.6 * R_min_factor) * (1.0 + 0.4 * log_au)
            nuc_dep = 1.0 / (45.0 * life_scale)
            nc_new = nuclear_cap_reg[u] * (1.0 - nuc_dep) + nuc_add
            nuclear_cap_reg[u] = nc_new if nc_new > 0.0 else 0.0

            # Tech / AI self-training update
            if is_human:
                rd_eff = growth_share * (ku / K0_global) * (1.0 - 0.5 * scarcity_u[u])
                arg_rd = 2.2 * rd_eff if rd_eff > 0.0 else 0.0
                dA = kappa * math.log(1.0 + arg_rd) * (1.0 - A_reg[u] / A_max)
                if dA > 0.0:
                    na = A_reg[u] + dA
                    A_reg[u] = A_max if na > A_max else na
                    A_delta_reg[u] = dA
            else:
                C_train_u = growth_share * (ku / K0_global) * 8.0 * (0.25 + 0.75 * cu_si_ree_gate)
                if C_train_u < 0.0:
                    C_train_u = 0.0
                C_train_global += C_train_u
                war_pen = 0.16 * ws
                if war_pen > 0.55:
                    war_pen = 0.55
                sc_pen = 0.25 * scarcity_u[u]
                phi_raw = 0.55 + 0.50 * fed_share - 0.45 * mean_sigma - war_pen - sc_pen
                phi_u = 0.10 if phi_raw < 0.10 else (1.0 if phi_raw > 1.0 else phi_raw)
                dA = kappa * math.log(1.0 + C_train_u) * phi_u * (1.0 - A_reg[u] / A_max)
                if dA > 0.0:
                    na = A_reg[u] + dA
                    A_reg[u] = A_max if na > A_max else na
                    A_delta_reg[u] = dA

        # Update recycling rates asymptotically (strictly < eta_max < 1.0)
        state.cum_rec_effort += rec_effort_tick
        update_recycling_rates(state.eta, state.eta0, state.eta_max, rec_rate, state.cum_rec_effort)

        # 7. Update bilateral diplomacy / AI alignment drift matrix sigma_uv
        climate_stress_glob = state.delta_T_C - 1.5
        if climate_stress_glob < 0.0:
            climate_stress_glob = 0.0
        if not is_human:
            for u in range(M):
                su = sigma[u]
                au_d = A_delta_reg[u]
                ku = K_reg[u]
                scu = scarcity_u[u]
                for v in range(u + 1, M):
                    sv = su[v]
                    if sv < 0.42:
                        sv -= 0.032
                    pair_dA = 0.5 * (au_d + A_delta_reg[v])
                    k_sum = ku + K_reg[v]
                    power_asym = (ku - K_reg[v] if ku >= K_reg[v] else K_reg[v] - ku) / (k_sum if k_sum > 1e-6 else 1e-6)
                    pair_sc = 0.5 * (scu + scarcity_u[v])
                    sv += drift_rate * (0.28 + 3.2 * pair_dA + 0.45 * power_asym * pair_sc) - 0.012 * (1.0 - pair_sc)
                    if sv < 0.02:
                        sv = 0.02
                    elif sv > 1.0:
                        sv = 1.0
                    su[v] = sv
                    sigma[v][u] = sv
        else:
            dr_clim = drift_rate * (0.20 + 0.12 * climate_stress_glob)
            dr_sc = drift_rate * 0.30
            for u in range(M):
                su = sigma[u]
                scu = scarcity_u[u]
                for v in range(u + 1, M):
                    sv = su[v]
                    pair_sc = 0.5 * (scu + scarcity_u[v])
                    sv += dr_clim + dr_sc * pair_sc - 0.022 * (1.0 - pair_sc) * (1.0 - 0.35 * sv)
                    if sv < 0.02:
                        sv = 0.02
                    elif sv > 1.0:
                        sv = 1.0
                    su[v] = sv
                    sigma[v][u] = sv

        # 8. Emergent conflict hazard, war initiation, damage, and escalation
        W_dmg_u = [0.0] * M
        P_dmg_u = [0.0] * M
        W_bio_tick = 0.0
        temp_excess = state.delta_T_C - 1.0
        if temp_excess < 0.0:
            temp_excess = 0.0
        k_floor_war = 0.005 * K0_global
        b3_te = beta3 * temp_excess
        _exp = math.exp
        _rand = rng.random
        _randint = rng.randint
        is_ai = planet_type == "ai"

        for pidx, (u, v, w_proj) in enumerate(PAIR_LIST):
            ku = K_reg[u]
            kv = K_reg[v]
            if ku < k_floor_war or kv < k_floor_war:
                war_rem[pidx] = 0
                continue
            rem = war_rem[pidx]
            if rem > 0:
                war_rem[pidx] = rem - 1
            else:
                sc_uv = 0.5 * (scarcity_u[u] + scarcity_u[v])
                sig_uv = sigma[u][v]
                arg = beta1 * sc_uv + beta2 * sig_uv + b3_te
                if arg > 10.0:
                    arg = 10.0
                lam = lambda_0 * w_proj * _exp(arg)
                if _rand() < (1.0 - _exp(-lam)):
                    dur = _randint(2, 6)
                    war_rem[pidx] = dur
                    cumulative_wars += 1
                    if yr_first_war is None:
                        yr_first_war = t + 1
                    rem = dur

            if rem > 0:
                W_dmg_u[u] += 0.020 * ku
                W_dmg_u[v] += 0.020 * kv
                P_dmg_u[u] += 0.010 * P_reg[u]
                P_dmg_u[v] += 0.010 * P_reg[v]
                W_bio_tick += 0.0010

                can_nuke = nuclear_armed[u] or nuclear_armed[v]
                if can_nuke or (is_ai and (A_reg[u] > 2.0 or A_reg[v] > 2.0)):
                    sc_uv = 0.5 * (scarcity_u[u] + scarcity_u[v])
                    sig_uv = sigma[u][v]
                    p_esc = 0.003 + 0.028 * sc_uv * sig_uv
                    if is_ai:
                        p_esc *= (0.85 + 0.35 * sig_uv)
                    if _rand() < p_esc:
                        cumulative_escalations += 1
                        if yr_first_esc is None:
                            yr_first_esc = t + 1
                        W_dmg_u[u] += 0.24 * ku
                        W_dmg_u[v] += 0.24 * kv
                        P_dmg_u[u] += 0.14 * P_reg[u]
                        P_dmg_u[v] += 0.14 * P_reg[v]
                        W_bio_tick += 0.022
                        sf_new = state.F_soot_W_m2 + 1.5
                        state.F_soot_W_m2 = 5.5 if sf_new > 5.5 else sf_new
                        war_rem[pidx] = 0

        # 9. Capital & Population / Humanoid Unit updates
        E_net_per_K0 = E_net_EJ / (605.0 * 0.945)  # Normalized to ~1.0 at Year 0
        for u in range(M):
            ku_share = K_reg[u] / max(state.K, 1e-9)
            a_u = max(1.0, A_reg[u])
            bio_drag = 1.0 if planet_type == "ai" else (0.72 + 0.28 * _clamp01(state.B / 0.40))
            climate_drag = max(0.45, 1.0 - 0.032 * (max(0.0, state.delta_T_C - 1.5) ** 1.5))
            r_min_u = 0.75 * (1.0 - min_shortfall_u[u]) + 0.25 * R_min_factor

            # Investment I(E_net, R_min, A)
            inv_u = (
                delta_infra
                * 1.65
                * ku_share
                * E_net_per_K0
                * (0.25 + 0.75 * r_min_u)
                * (1.0 + 0.22 * math.log(a_u))
                * bio_drag
                * climate_drag
            )
            # Soft cap so physical economy stays within realistic planetary thermodynamic bounds
            k_cap_u = 2.3 * K0_global * float(rb["capital_share"][u]) * (1.0 + 0.22 * math.log(a_u))
            if K_reg[u] > k_cap_u:
                inv_u *= (k_cap_u / K_reg[u]) ** 1.5

            next_K_u = K_reg[u] * (1.0 - delta_infra) + inv_u - W_dmg_u[u]
            K_reg[u] = max(0.0, next_K_u)

            # Population (Human) / Active Embodied Units (AI)
            pu_0 = P0_global * float(rb["population_share"][u])
            if planet_type == "human":
                # Carrying capacity depends on energy, biosphere, phosphorus, and climate
                cc_factor = (
                    0.35 * _clamp01(E_net_per_K0 * (1.0 - energy_shortfall_u[u]))
                    + 0.35 * _clamp01(state.B / 0.45)
                    + 0.30 * _clamp01(r_min_u / 0.80)
                ) * climate_drag
                P_cc_u = pu_0 * (0.12 + 1.15 * cc_factor)
                if P_reg[u] < P_cc_u:
                    dP = 0.008 * P_reg[u] * (1.0 - P_reg[u] / max(P_cc_u, 1.0))
                else:
                    dP = -0.020 * (P_reg[u] - P_cc_u)
                P_reg[u] = max(0.0, P_reg[u] + dP - P_dmg_u[u])
            else:
                # AI units replace worn bodies from bloc u's accessible critical minerals + energy
                repl_need = P_reg[u] * delta_body_ai
                body_min_ratio = _clamp01(1.0 - 0.85 * min_shortfall_u[u])
                e_maint_ok = _clamp01(E_net_per_K0 / max(0.60 * (P_reg[u] / P0_global), 1e-6))
                eff_repl = repl_need * body_min_ratio * e_maint_ok
                # Growth above replacement when surplus energy & minerals allow
                surplus_growth = 0.015 * P_reg[u] * max(0.0, r_min_u - 0.55) * max(0.0, e_maint_ok - 0.85)
                if P_reg[u] > 1.8 * pu_0:
                    surplus_growth *= max(0.0, 2.2 - P_reg[u] / pu_0)
                P_reg[u] = max(0.0, P_reg[u] - repl_need + eff_repl + surplus_growth - P_dmg_u[u])

        # Aggregate global state
        state.K = sum(K_reg)
        state.P = sum(P_reg)
        if state.K > 1e-9:
            state.A = sum(A_reg[u] * K_reg[u] for u in range(M)) / state.K
        else:
            state.A = sum(A_reg) / M
        state.E_ren_EJ = sum(E_ren_reg)
        state.eroi = dict(eroi_curr)

        # 10. Land-use footprint, entropy, climate (with optional DAC), biosphere
        if planet_type == "human":
            # Agricultural land scales primarily with biological population (0.85 P + 0.15 urban/industrial K)
            target_L = (0.3692 * (0.85 * (state.P / P0_global) + 0.15 * (state.K / K0_global))) / (1.0 + 0.25 * math.log(max(1.0, state.A)))
            target_L = max(0.04, min(0.55, target_L))
            state.L_use += (target_L - state.L_use) / 12.0
            land_co2 = 2.5 * max(0.0, state.L_use - 0.30)
            if state.C_atm_ppm > 285.0:
                land_co2 -= 1.2 * max(0.0, 0.35 - state.L_use)
        else:
            # Rewilding arable & pasture land down to mining + solar + datacenter footprint
            target_L = 0.032 + 0.018 * (state.E_ren_EJ / 600.0) + 0.010 * (state.K / K0_global)
            target_L = max(0.025, min(0.18, target_L))
            state.L_use += (target_L - state.L_use) / 15.0
            # Rewilding acts as carbon sink only while atmospheric CO2 exceeds pre-industrial levels
            land_co2 = -3.8 * max(0.0, 0.3692 - state.L_use) / 0.33 if state.C_atm_ppm > 285.0 else 0.0

        # Direct Air Capture (DAC) if high tech + surplus clean energy + CO2 > 300 ppm + active economy
        dac_GtCO2 = 0.0
        if state.A > 2.2 and state.C_atm_ppm > 300.0 and state.K > 0.10 * K0_global and E_ren_EJ_surplus(state.E_ren_EJ, E_gross_total_EJ):
            clean_frac = _clamp01((gross_ren_used + gross_u_used) / max(E_gross_total_EJ, 1e-6))
            dac_cap = 2.8 if planet_type == "ai" else 0.9
            dac_GtCO2 = dac_cap * (state.A - 2.2) * clean_frac * (state.K / max(K0_global, 1e-6))
            dac_GtCO2 = min(14.0, dac_GtCO2)

        update_entropy(state, E_gross_total_EJ, virgin_min_global, dispersion_coeffs, T_preind_K)
        update_climate(state, emissions_GtCO2 + land_co2, dac_GtCO2, ecs, t + 1, gtco2_per_ppm)
        update_biosphere(state, W_bio_tick, extinction_thresh=ext_thresh, hysteresis_cap=hyst_cap)

        state.D_index = compute_development_index(state.K, K0_global, state.E_net_TW, state.Q_waste_TW, state.B)
        state.year = t + 1

        # 11. Tipping-point & collapse checks
        if state.B < ext_thresh:
            ever_extinct = True
            if yr_bio_extinct is None:
                yr_bio_extinct = t + 1

        f_rem_frac = (R_glob["oil"] + R_glob["natural_gas"] + R_glob["coal"]) / R0_fossil_total
        if yr_fossil_20 is None and f_rem_frac < 0.20:
            yr_fossil_20 = t + 1

        m_min_frac = min(
            R_glob["copper"] / R0_glob["copper"],
            R_glob["lithium"] / R0_glob["lithium"],
            R_glob["ree"] / R0_glob["ree"],
        )
        if yr_mineral_20 is None and m_min_frac < 0.20:
            yr_mineral_20 = t + 1

        if yr_temp_2C is None and state.delta_T_C >= 2.0:
            yr_temp_2C = t + 1
        if yr_temp_3C is None and state.delta_T_C >= 3.0:
            yr_temp_3C = t + 1

        if collapse_year is None and (state.K < 0.15 * K0_global or state.P < 0.15 * P0_global):
            collapse_year = t + 1

        if record_series:
            _rec(t + 1)

    survived_1000 = collapse_year is None
    sustainable_survival = survived_1000 and (state.B >= 0.25)

    return {
        "planet_type": planet_type,
        "seed": seed,
        "init_snapshot": init_snapshot,
        "outcomes": {
            "collapse_year": collapse_year,
            "collapsed": not survived_1000,
            "survival_horizon": (collapse_year if collapse_year is not None else n_years) / float(n_years),
            "sustainable_survival": sustainable_survival,
            "multiple_wars": cumulative_wars >= 2,
            "total_wars": cumulative_wars,
            "escalated": cumulative_escalations > 0,
            "total_escalations": cumulative_escalations,
            "biosphere_destroyed": ever_extinct,
            "hysteresis_locked": state.hysteresis_locked,
            "final_D": state.D_index,
            "final_B": state.B,
            "final_K": state.K,
            "final_P": state.P,
            "final_A": state.A,
            "final_delta_T": state.delta_T_C,
            "final_S": state.S_EJ_per_K,
            "final_Q_TW": state.Q_waste_TW,
        },
        "tipping_points": {
            "fossil_below_20pct": yr_fossil_20,
            "cu_li_ree_below_20pct": yr_mineral_20,
            "biosphere_extinction": yr_bio_extinct,
            "temp_2C": yr_temp_2C,
            "temp_3C": yr_temp_3C,
            "first_major_war": yr_first_war,
            "first_escalation": yr_first_esc,
            "collapse": collapse_year,
        },
        "series": ts,
    }


def E_ren_EJ_surplus(e_ren: float, e_gross: float) -> bool:
    return e_ren > 0.45 * max(e_gross, 1e-6)
