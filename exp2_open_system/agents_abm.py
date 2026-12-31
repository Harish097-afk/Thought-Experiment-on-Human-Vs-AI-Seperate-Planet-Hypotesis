"""Layer 2 Open-System Agent-Based Model: 12 regional blocs with trade, diplomacy,
demographic/mind reproduction, material substitution, space mining, Kessler debris,
and emergent conflict.

Pure Python 3.12 standard library implementation, optimized with flat arrays for
fast 1,000-run Monte Carlo and Sobol QMC ensembles.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

from physics_open_sd import (
    A_ECO,
    A_FUS,
    A_MAX,
    A_RAD,
    A_SPACE,
    A_SUB,
    A_UNCONV,
    CONFLICT_CLIMATE_BETA3,
    EJ_PER_TW_YR,
    FOSSIL_KEYS,
    MILESTONE_THRESHOLDS,
    MINERAL_KEYS,
    PSI_MIN,
    RECYCLE_BASE_ENERGY_EJ_PER_MT,
    OpenPlanetState,
    SimParams,
    compute_open_D,
    init_open_planet_state,
    smooth_sig,
)

# Bilateral baseline distance matrix sigma_uv(0) across the 12 regional blocs (symmetric, 0 on diagonal).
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

PAIR_LIST: Tuple[Tuple[int, int, float], ...] = tuple(
    (u, v, 1.0 if (u, v) in ADJACENT_PAIRS else 0.35)
    for u in range(12)
    for v in range(u + 1, 12)
)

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
    "aluminum": "aluminum_share",
    "phosphorus": "phosphorus_share",
}

# Indexed mineral order: 0=copper, 1=lithium, 2=ree, 3=silicon, 4=iron, 5=aluminum, 6=phosphorus
N_MIN = 7
IDX_CU, IDX_LI, IDX_REE, IDX_SI, IDX_FE, IDX_AL, IDX_P = range(N_MIN)

HUMAN_BASE_DEM_LIST: Tuple[float, ...] = (23.0, 0.29, 0.39, 9.6, 1600.0, 74.0, 250.0)
AI_BODY_INT_LIST: Tuple[float, ...] = (5.5, 0.9, 0.8, 2.0, 40.0, 14.0, 0.0)
AI_INFRA_DEM_LIST: Tuple[float, ...] = (19.0, 0.30, 0.38, 12.0, 1400.0, 68.0, 0.0)
MINE_E0_LIST: Tuple[float, ...] = (0.050, 0.140, 0.220, 0.065, 0.012, 0.055, 0.008)
UNCONV_E_LIST: Tuple[float, ...] = (0.450, 0.450, 0.600, 0.110, 0.045, 0.320, 0.055)
M_MAX_SPACE_LIST: Tuple[float, ...] = (40.0, 2.0, 2.5, 250.0, 4000.0, 350.0, 180.0)
REC_BASE_E_LIST: Tuple[float, ...] = tuple(RECYCLE_BASE_ENERGY_EJ_PER_MT[m] for m in MINERAL_KEYS)

M_MAX_SPACE_U = 0.25
LAMBDA_0_HUMAN = 0.00011
LAMBDA_0_AI = 0.000085
SERIES_STRIDE = 5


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
    """Run a single 1,000-year open-system trajectory for either 'human' or 'ai'."""
    if planet_type not in ("human", "ai"):
        raise ValueError(f"Invalid planet_type: {planet_type}")

    is_human = planet_type == "human"
    rng = random.Random(seed)
    rand = rng.random
    randint = rng.randint
    uniform = rng.uniform
    m_exp = math.exp
    m_log = math.log
    m_log1p = math.log1p
    m_isfinite = math.isfinite

    state: OpenPlanetState = init_open_planet_state(planet_type, baseline)

    rb = baseline["regional_blocs"]
    M = 12
    nuclear_armed = list(rb["nuclear_armed"])
    arable_share = [float(s) for s in rb["arable_land_share"]]
    pop_shares = [float(s) for s in rb["population_share"]]
    cap_shares = [float(s) for s in rb["capital_share"]]
    birth_mult_0 = [float(x) for x in baseline["demographics"]["regional_birth_multiplier"]]

    e_data = baseline["energy"]
    m_data = baseline["minerals"]
    cbg = baseline["climate_biosphere_geopolitics"]

    P0_global = float(baseline["metadata"]["population_initial"])
    K0_global = float(baseline["metadata"]["capital_index_K0"])
    A0_global = float(baseline["metadata"]["tech_index_A0"])
    T_preind_K = float(cbg["temp_preindustrial_K"])
    gtco2_per_ppm = float(cbg["GtCO2_per_ppm"])
    ext_thresh = float(cbg["mass_extinction_threshold"])
    hyst_cap = float(cbg["hysteresis_ceiling"])
    inv_gtco2 = 1.0 / gtco2_per_ppm

    disp_list = [float(m_data[m]["dispersion_entropy_coeff_EJ_per_K_Mt"]) for m in MINERAL_KEYS]
    co2_int = [float(e_data[k]["co2_intensity_GtCO2_per_EJ"]) for k in FOSSIL_KEYS]
    eroi0_f = [float(e_data[k]["eroi_0"]) for k in FOSSIL_KEYS]
    eroi0_u = float(e_data["uranium"]["eroi_0"])
    base_u_ej_per_mt = float(e_data["uranium"]["energy_per_Mt_U_EJ"])
    u_seawater_ej_per_mt = float(baseline["offworld_and_unconventional"]["extraction_energy_GJ_per_t"]["uranium_seawater"]) * 0.001

    # Flat stock arrays
    R_f = [state.R[k] for k in FOSSIL_KEYS]
    R0_f = [state.R0[k] for k in FOSSIL_KEYS]
    R_u = state.R["uranium"]
    R0_u = state.R0["uranium"]
    U_u_sea = state.U_unconv["uranium"]
    U_sp_u = state.U_space["uranium"]

    R_m = [state.R[m] for m in MINERAL_KEYS]
    R0_m = [state.R0[m] for m in MINERAL_KEYS]
    U_un_m = [state.U_unconv[m] for m in MINERAL_KEYS]
    U_sp_m = [state.U_space[m] for m in MINERAL_KEYS]
    eta_m = [state.eta[m] for m in MINERAL_KEYS]
    eta0_m = [state.eta0[m] for m in MINERAL_KEYS]
    eta_max_m = [state.eta_max[m] for m in MINERAL_KEYS]

    # Regional energy stock lists [3][12] and uranium [12]
    R_f_reg = [
        [R0_f[fi] * float(rb[SHARE_KEY_MAP[FOSSIL_KEYS[fi]]][u]) for u in range(M)]
        for fi in range(3)
    ]
    R_u_reg = [R0_u * float(rb["uranium_share"][u]) for u in range(M)]

    # Regional bloc states (IDENTICAL Year-0 endowments)
    P_human_reg = [P0_global * s if is_human else 0.0 for s in pop_shares]
    P_body_reg = [0.0 if is_human else P0_global * s for s in pop_shares]
    N_mind_reg = [0.0 if is_human else P0_global * s for s in pop_shares]
    K_terr_reg = [K0_global * s for s in cap_shares]
    K_orb_reg = [0.0] * M
    K_eco_reg = [0.0] * M
    A_reg = [state.A] * M
    E_ren_reg = [state.E_ren_EJ * s for s in cap_shares]
    E_fus_reg = [0.0] * M
    nuc_cap_reg = [float(e_data["uranium"]["annual_primary_supply_EJ_yr"]) * s for s in cap_shares]
    sigma = [list(row) for row in BASE_SIGMA_12]
    war_rem = [0] * 66

    # Effective parameters
    kappa = params.effective_kappa(planet_type)
    drift_rate = params.effective_drift_rate(planet_type)
    alpha_f = params.eroi_alpha_fossil
    alpha_m = params.eroi_alpha_mineral
    ecs = params.climate_sensitivity_ecs
    rec_rate = params.recycle_tech_rate
    life_scale = params.lifespan_scale
    space_barrier = params.space_cost_barrier
    beta1 = params.conflict_scarcity_beta1
    beta2 = params.conflict_drift_beta2
    beta3 = CONFLICT_CLIMATE_BETA3

    inv_tau_infra = 1.0 / ((27.0 if is_human else 20.0) * life_scale)
    inv_tau_orb = 1.0 / (32.0 * life_scale)
    inv_tau_ren = 1.0 / (30.0 * life_scale)
    inv_tau_fus = 1.0 / (35.0 * life_scale)
    inv_tau_nuc = 1.0 / (45.0 * life_scale)
    lambda_0 = LAMBDA_0_HUMAN if is_human else LAMBDA_0_AI

    base_f_dem = [float(e_data[k]["annual_consumption_EJ_yr"]) for k in FOSSIL_KEYS]
    base_f_tot = sum(base_f_dem)
    f_mix0 = [x / base_f_tot for x in base_f_dem]
    R0_fossil_total = sum(R0_f)

    # Human demographics (calibrated to UN WPP 2024/2026: CBR ~16.3/1000, CDR ~7.8/1000)
    b_0 = 0.0205
    b_min = 0.0044
    lambda_b = 0.55
    F_half = 0.35

    # Baseline AI cognitive compute energy per 1e9 minds (EJ/yr)
    e_mind0_per_B = 18.0
    inv_ej_tw = 1.0 / EJ_PER_TW_YR
    inv_soot_tau = m_exp(-1.0 / 6.0)
    ecs_factor = ecs / 3.7

    # Tracking
    cumulative_wars = 0
    cumulative_escalations = 0
    cumulative_kessler = 0
    ever_extinct = state.B < ext_thresh
    collapse_year: Optional[int] = None
    yr_fossil_20: Optional[int] = None
    yr_mineral_20: Optional[int] = None
    yr_bio_extinct: Optional[int] = 0 if ever_extinct else None
    yr_temp_2C: Optional[int] = 0 if state.delta_T_C >= 2.0 else None
    yr_temp_3C: Optional[int] = 0 if state.delta_T_C >= 3.0 else None
    yr_first_war: Optional[int] = None
    yr_first_esc: Optional[int] = None
    yr_first_kessler: Optional[int] = None
    ms_names = [x[0] for x in MILESTONE_THRESHOLDS]
    ms_thrs = [x[1] for x in MILESTONE_THRESHOLDS]
    ms_years: List[Optional[int]] = [0 if state.A >= thr else None for thr in ms_thrs]
    ever_consolidated = False

    # Scalar state mirrors for fast inner loop
    S_total = state.S_total_EJ_per_K
    C_atm = state.C_atm_ppm
    C_slow = state.C_slow_ppm
    dT = state.delta_T_C
    F_soot = state.F_soot_W_m2
    B = state.B
    B_max = state.B_max
    hyst_locked = state.hysteresis_locked
    L_use = state.L_use
    K_terr = state.K_terr
    K_orb = state.K_orb
    K_eco = state.K_eco
    A_glob = state.A
    P_human = state.P_human
    P_body = state.P_body
    N_mind = state.N_mind
    cum_rec_effort = 0.0
    kessler = 0.0
    Q_waste_TW = state.Q_waste_TW
    Q_bio_TW = state.Q_bio_TW
    Q_space_TW = 0.0
    phi_space = 0.0
    E_net_TW = state.E_net_TW
    M_space_total = 0.0
    M_unconv_total = 0.0
    D_index = state.D_index

    init_snapshot = {
        "R0": dict(state.R0),
        "U_unconv": dict(state.U_unconv),
        "U_space": dict(state.U_space),
        "E_ren_EJ": state.E_ren_EJ,
        "C_atm_ppm": C_atm,
        "delta_T_C": dT,
        "B": B,
        "P_total": P0_global,
        "K_terr": K_terr,
        "K_orb": K_orb,
        "A": A_glob,
        "S_total_EJ_per_K": S_total,
        "Q_waste_TW": Q_waste_TW,
        "L_use": L_use,
        "D_index": D_index,
    }

    ts: Dict[str, List] = {}
    if record_series:
        sample_years = list(range(0, n_years + 1, SERIES_STRIDE))
        if sample_years[-1] != n_years:
            sample_years.append(n_years)
        n_pts = len(sample_years)
        keys_ts = (
            "P_pop_B", "N_mind_B", "copper_frac", "lithium_frac", "ree_frac",
            "aluminum_frac", "fossil_frac", "M_space_Mt", "M_unconv_Mt",
            "A", "K_terr", "K_orb", "Q_bio_TW", "Q_space_TW", "S_total_EJ_per_K",
            "delta_T", "CO2", "B", "D", "cum_wars", "kessler_level",
        )
        ts = {k: [0.0] * n_pts for k in keys_ts}
        ts["year"] = sample_years
        ts_idx = 0
        next_rec_yr = 0

        def _rec(i: int) -> None:
            ts["P_pop_B"][i] = (P_human if is_human else P_body) * 1e-9
            ts["N_mind_B"][i] = (P_human if is_human else N_mind) * 1e-9
            ts["copper_frac"][i] = R_m[IDX_CU] / R0_m[IDX_CU]
            ts["lithium_frac"][i] = R_m[IDX_LI] / R0_m[IDX_LI]
            ts["ree_frac"][i] = R_m[IDX_REE] / R0_m[IDX_REE]
            ts["aluminum_frac"][i] = R_m[IDX_AL] / R0_m[IDX_AL]
            ts["fossil_frac"][i] = (R_f[0] + R_f[1] + R_f[2]) / R0_fossil_total
            ts["M_space_Mt"][i] = M_space_total
            ts["M_unconv_Mt"][i] = M_unconv_total
            ts["A"][i] = A_glob
            ts["K_terr"][i] = K_terr
            ts["K_orb"][i] = K_orb
            ts["Q_bio_TW"][i] = Q_bio_TW
            ts["Q_space_TW"][i] = Q_space_TW
            ts["S_total_EJ_per_K"][i] = S_total
            ts["delta_T"][i] = dT
            ts["CO2"][i] = C_atm
            ts["B"][i] = B
            ts["D"][i] = D_index
            ts["cum_wars"][i] = cumulative_wars
            ts["kessler_level"][i] = kessler

        _rec(0)
        ts_idx = 1
        next_rec_yr = sample_years[1] if n_pts > 1 else n_years + 1
    else:
        sample_years = []
        ts_idx = 0
        next_rec_yr = n_years + 1

    audit_ok = True
    audit_msg = ""

    # Reusable scratch lists
    w_terr = [0.0] * M
    w_rd = [0.0] * M
    w_orb = [0.0] * M
    w_eco = [0.0] * M
    war_stress_u = [0.0] * M
    trade_access = [0.0] * M
    E_terr_dem = [0.0] * M
    E_orb_dem = [0.0] * M
    E_net_u = [0.0] * M
    e_short_u = [0.0] * M
    scarcity_u = [0.0] * M
    psi = [1.0] * N_MIN
    tot_min_dem = [0.0] * N_MIN
    min_short = [0.0] * N_MIN
    unrec_mt = [0.0] * N_MIN
    eroi_f_curr = [0.0, 0.0, 0.0]
    k_eff_u = [0.0] * M
    psi_cu_min = PSI_MIN["copper"]
    psi_li_min = PSI_MIN["lithium"]
    psi_ree_min = PSI_MIN["ree"]
    base_scarce_drop = ((1.0 - psi_cu_min) + (1.0 - psi_li_min) + (1.0 - psi_ree_min)) / 3.0

    for t in range(n_years):
        prev_S = S_total
        log_a = m_log(A_glob) if A_glob > 1.0 else 0.0

        # Tech gates
        gate_sub = smooth_sig(A_glob - A_SUB, 3.0)
        gate_unconv = smooth_sig(A_glob - A_UNCONV, 2.8)
        gate_fus = smooth_sig(A_glob - A_FUS, 2.8)
        gate_space = smooth_sig(A_glob - A_SPACE, 2.8)
        gate_rad = smooth_sig(A_glob - A_RAD, 2.8)
        gate_eco = smooth_sig(A_glob - A_ECO, 2.8)

        # Material substitution psi[0..6]
        p_cu = psi_cu_min + (1.0 - psi_cu_min) * (1.0 - gate_sub)
        p_li = psi_li_min + (1.0 - psi_li_min) * (1.0 - gate_sub)
        p_ree = psi_ree_min + (1.0 - psi_ree_min) * (1.0 - gate_sub)
        p_ab = 1.0 + 0.45 * base_scarce_drop * gate_sub
        psi[IDX_CU] = p_cu
        psi[IDX_LI] = p_li
        psi[IDX_REE] = p_ree
        psi[IDX_SI] = p_ab
        psi[IDX_FE] = p_ab
        psi[IDX_AL] = p_ab
        psi[IDX_P] = 1.0

        # 1. Declining EROI
        for fi in range(3):
            ff = R_f[fi] / R0_f[fi]
            if ff <= 0.0:
                eroi_f_curr[fi] = 1.05
            else:
                v = eroi0_f[fi] * (ff ** alpha_f)
                eroi_f_curr[fi] = 1.05 if v < 1.05 else v
        fu = R_u / R0_u
        eroi_u = 1.05 if fu <= 0.0 else max(1.05, eroi0_u * (fu ** alpha_f))

        eff_crit = min(
            R_m[IDX_CU] / (R0_m[IDX_CU] * max(0.12, p_cu)),
            R_m[IDX_LI] / (R0_m[IDX_LI] * max(0.08, p_li)),
            R_m[IDX_REE] / (R0_m[IDX_REE] * max(0.10, p_ree)),
        )
        if K_orb > 0.2:
            eff_crit += 0.45
        eff_crit = 0.0 if eff_crit < 0.0 else (1.0 if eff_crit > 1.0 else eff_crit)
        eroi_ren = max(1.05, 14.0 * (1.0 + 0.30 * log_a) * (0.45 + 0.55 * (eff_crit ** 0.25)))
        eroi_fus = 28.0 * (1.0 + 0.22 * max(0.0, A_glob - A_FUS))
        eroi_orb = 24.0 * (1.0 + 0.20 * max(0.0, A_glob - A_SPACE))

        # 2. Federation / war stress
        fed_pairs = 0
        for u in range(M):
            row_u = sigma[u]
            for v in range(u + 1, M):
                if row_u[v] < 0.38:
                    fed_pairs += 1
        fed_share = fed_pairs / 66.0

        for u in range(M):
            war_stress_u[u] = 0.0
        for pidx in range(66):
            if war_rem[pidx] > 0:
                pu_i, pv_i, _pw = PAIR_LIST[pidx]
                war_stress_u[pu_i] += 1.0
                war_stress_u[pv_i] += 1.0

        # 3. 6-way bloc allocations
        orb_pull = smooth_sig(A_glob - (A_SPACE - 1.2), 1.4)
        bio_need = max(0.0, 0.72 - B) + 0.12 * max(0.0, dT - 1.5)
        we_base = 0.08 + 0.14 * min(1.0, bio_need) * (0.4 + 0.6 * gate_eco)
        wo_denom = 0.6 + 0.4 * space_barrier
        for u in range(M):
            s_max_u = max(sigma[u])
            wm = 0.24 if is_human else 0.22
            wt = 0.28 if is_human else 0.22
            wr = 0.14 if is_human else 0.22
            wo = (0.04 + 0.18 * orb_pull) / wo_denom
            if is_human:
                wo *= 0.85
            wd = 0.06 + 0.14 * s_max_u + 0.06 * war_stress_u[u]
            inv_tot = 1.0 / (wm + wt + wr + wo + we_base + wd)
            w_terr[u] = wt * inv_tot
            w_rd[u] = wr * inv_tot
            w_orb[u] = wo * inv_tot
            w_eco[u] = we_base * inv_tot

        # 4. Separate terrestrial vs orbital energy demands (fair for both planets)
        e_mind_per_B = e_mind0_per_B * (0.03 + 0.97 * (max(1.0, A_glob) ** -1.15))
        tau_body_ai = (12.0 * life_scale) * (1.0 + 0.35 * log_a)
        delta_body_ai = 1.0 / tau_body_ai
        u_breeder_mult = min(18.0, 1.0 + 3.0 * (A_glob - 1.8)) if A_glob > 1.8 else 1.0
        u_ej_per_mt = base_u_ej_per_mt * u_breeder_mult
        orb_mind_frac = 0.65 * (K_orb / (K_orb + 4.0)) * gate_rad

        for u in range(M):
            ku_t = K_terr_reg[u] / K0_global
            ku_o = K_orb_reg[u] / K0_global
            au = A_reg[u] if A_reg[u] > 1.0 else 1.0
            if is_human:
                pu_rel = P_human_reg[u] / P0_global
                E_terr_dem[u] = max(0.0, 605.0 * (0.42 * pu_rel + 0.58 * ku_t) * (au ** -0.20) + 32.0 * pu_rel * gate_sub)
                E_orb_dem[u] = 48.0 * ku_o * (au ** -0.15)
            else:
                pb_rel = P_body_reg[u] / P0_global
                pb_terr = pb_rel / (1.0 + 0.25 * K_orb)
                pb_orb = pb_rel - pb_terr
                nm_B = N_mind_reg[u] * 1e-9
                nm_terr_B = nm_B * (1.0 - orb_mind_frac)
                nm_orb_B = nm_B * orb_mind_frac
                E_terr_dem[u] = max(
                    0.0,
                    360.0 * pb_terr * (0.35 + 0.65 * (au ** -0.25))
                    + 101.0 * ku_t * (0.50 + 0.50 * (au ** -0.18))
                    + e_mind_per_B * nm_terr_B
                    + 26.0 * ku_t * (1.0 + 0.22 * m_log(au)),
                )
                E_orb_dem[u] = max(
                    0.0,
                    120.0 * pb_orb * (0.35 + 0.65 * (au ** -0.25))
                    + 55.0 * ku_o * (0.50 + 0.50 * (au ** -0.18))
                    + e_mind_per_B * nm_orb_B
                    + 16.0 * ku_o * (1.0 + 0.20 * m_log(au)),
                )

        # Trade reachability
        k_terr_safe = K_terr if K_terr > 1e-6 else 1e-6
        for u in range(M):
            rest_k = max(1e-6, k_terr_safe - K_terr_reg[u])
            row_u = sigma[u]
            acc = 0.0
            for v in range(M):
                if v != u and row_u[v] < 0.85 and K_terr_reg[v] > 1e-4:
                    acc += (1.0 - 0.50 * row_u[v]) * (K_terr_reg[v] / rest_k)
            val_tr = 1.12 * acc
            trade_access[u] = 0.0 if val_tr < 0.0 else (1.0 if val_tr > 1.0 else val_tr)

        # 5. Energy dispatch: orbital solar serves E_orb first (radiates heat directly to space)
        kessler_block = 0.92 if kessler > 0.92 else kessler
        gross_f_used = [0.0, 0.0, 0.0]
        gross_u_used = 0.0
        gross_u_sea = 0.0
        emissions_GtCO2 = 0.0
        E_terr_gross_EJ = 0.0
        E_orb_in_space_EJ = 0.0
        E_net_total_EJ = 0.0
        seawater_u_avail = U_u_sea * gate_unconv
        f_avail = [R_f[0], R_f[1], R_f[2]]
        u_avail = R_u
        orb_e_mult = 220.0 * gate_space * (1.0 - 0.55 * kessler_block)
        inv_eroi_ren = 1.0 - 1.0 / eroi_ren
        inv_eroi_orb = 1.0 - 1.0 / eroi_orb
        inv_eroi_fus = 1.0 - 1.0 / eroi_fus
        inv_eroi_u = 1.0 - 1.0 / eroi_u
        inv_eroi_f = [1.0 - 1.0 / eroi_f_curr[fi] for fi in range(3)]

        for u in range(M):
            orb_cap = orb_e_mult * K_orb_reg[u] if K_orb_reg[u] > 0.001 and gate_space > 0.01 else 0.0
            # Orbital demand served in space (100% heat rejected directly to space)
            o_dem = E_orb_dem[u]
            o_use = min(o_dem, orb_cap)
            orb_cap -= o_use
            E_orb_in_space_EJ += o_use
            e_n_u = o_use * inv_eroi_orb

            # Terrestrial demand
            t_dem = E_terr_dem[u]
            rem = t_dem
            e_tg = 0.0

            # (a) Terrestrial renewables
            ren_use = min(rem, E_ren_reg[u])
            if ren_use > 0.0:
                rem -= ren_use
                e_tg += ren_use
                e_n_u += ren_use * inv_eroi_ren

            # (b) Surplus orbital solar beamed to Earth
            if rem > 0.0 and orb_cap > 0.0:
                b_use = min(rem, orb_cap)
                rem -= b_use
                e_tg += b_use
                e_n_u += b_use * inv_eroi_orb

            # (c) Commercial fusion
            if rem > 0.0 and E_fus_reg[u] > 0.0 and gate_fus > 0.01:
                fus_use = min(rem, E_fus_reg[u] * gate_fus)
                if fus_use > 0.0:
                    rem -= fus_use
                    e_tg += fus_use
                    e_n_u += fus_use * inv_eroi_fus

            # (d) Nuclear fission (conventional + seawater U)
            if rem > 0.0 and nuc_cap_reg[u] > 0.0:
                n_want = min(rem, nuc_cap_reg[u])
                u_need = n_want / u_ej_per_mt
                u_loc = min(u_need, R_u_reg[u])
                R_u_reg[u] -= u_loc
                u_avail -= u_loc
                u_rem = u_need - u_loc
                u_tr = 0.0
                if u_rem > 0.0 and u_avail > 0.0:
                    u_tr = min(u_rem, u_avail * trade_access[u])
                    u_avail -= u_tr
                    u_rem -= u_tr
                u_sea = 0.0
                if u_rem > 0.0 and seawater_u_avail > 0.0 and gate_unconv > 0.05:
                    u_sea = min(u_rem, seawater_u_avail)
                    seawater_u_avail -= u_sea
                    gross_u_sea += u_sea
                    e_tg += u_sea * u_seawater_ej_per_mt
                u_conv = u_loc + u_tr
                gross_u_used += u_conv
                n_got = (u_conv + u_sea) * u_ej_per_mt
                if n_got > 0.0:
                    rem -= n_got
                    e_tg += n_got
                    e_n_u += n_got * inv_eroi_u

            # (e) Fossils (local + trade + cross-substitution)
            if rem > 0.0:
                for fi in range(3):
                    fw = min(rem, rem * f_mix0[fi])
                    fl = min(fw, R_f_reg[fi][u])
                    R_f_reg[fi][u] -= fl
                    f_avail[fi] -= fl
                    ft = min(fw - fl, max(0.0, f_avail[fi]) * trade_access[u])
                    f_avail[fi] -= ft
                    fg = fl + ft
                    if fg > 0.0:
                        gross_f_used[fi] += fg
                        emissions_GtCO2 += fg * co2_int[fi]
                        e_tg += fg
                        e_n_u += fg * inv_eroi_f[fi]
                        rem -= fg
                if rem > 0.0:
                    for fi in (2, 1, 0):
                        if rem <= 0.0:
                            break
                        fl = min(rem, R_f_reg[fi][u])
                        R_f_reg[fi][u] -= fl
                        f_avail[fi] -= fl
                        ft = min(rem - fl, max(0.0, f_avail[fi]) * trade_access[u])
                        f_avail[fi] -= ft
                        fg = fl + ft
                        if fg > 0.0:
                            gross_f_used[fi] += fg
                            emissions_GtCO2 += fg * co2_int[fi]
                            e_tg += fg
                            e_n_u += fg * inv_eroi_f[fi]
                            rem -= fg

            E_terr_gross_EJ += e_tg
            E_net_u[u] = e_n_u
            E_net_total_EJ += e_n_u
            tot_dem_u = t_dem + o_dem
            # Unmet orbital demand only penalizes terrestrial shortfall lightly
            e_short_u[u] = _clamp01((rem + 0.35 * (o_dem - o_use)) / tot_dem_u) if tot_dem_u > 1e-6 else 0.0

        for fi in range(3):
            R_f[fi] = max(0.0, R_f[fi] - gross_f_used[fi])
        R_u = max(0.0, R_u - gross_u_used)
        U_u_sea = max(0.0, U_u_sea - gross_u_sea)

        # 6. Mineral demand, substitution, recycling, unconventional & space mining
        for mi in range(N_MIN):
            tot_min_dem[mi] = 0.0
        if is_human:
            p_mult_P = 0.25 + 0.75 * (1.0 - gate_sub)
            p_frac = P_human / P0_global
            k_frac = K_terr / K0_global
            d_mix = 0.30 * p_frac + 0.70 * k_frac
            for mi in range(N_MIN):
                if mi == IDX_P:
                    tot_min_dem[mi] = HUMAN_BASE_DEM_LIST[mi] * (0.80 * p_frac + 0.20 * k_frac) * p_mult_P
                else:
                    tot_min_dem[mi] = HUMAN_BASE_DEM_LIST[mi] * d_mix * psi[mi]
        else:
            pb_B_terr = (P_body * 1e-9) / (1.0 + 0.25 * K_orb)
            k_frac = K_terr / K0_global
            for mi in range(N_MIN):
                tot_min_dem[mi] = (AI_BODY_INT_LIST[mi] * pb_B_terr * delta_body_ai + AI_INFRA_DEM_LIST[mi] * k_frac) * psi[mi]

        orb_min_factor = (K_orb / (K_orb + 0.55 * space_barrier)) * gate_space * (1.0 - kessler_block)
        M_space_total = 0.0
        M_unconv_total = 0.0
        mine_e_tot = 0.0
        rec_e_tot = 0.0
        unconv_e_tot = 0.0
        surplus_e = max(0.0, 0.35 * E_net_total_EJ)

        for mi in range(N_MIN):
            dem = tot_min_dem[mi]
            em = eta_m[mi]
            rec_mt = em * dem
            if rec_mt > 0.0:
                rem0 = 1.0 - eta0_m[mi]
                if rem0 < 0.02:
                    rem0 = 0.02
                rem_e = 1.0 - em
                if rem_e < 0.015:
                    rem_e = 0.015
                ratio = rem0 / rem_e
                rec_e_tot += rec_mt * REC_BASE_E_LIST[mi] * (1.0 + 0.45 * m_log(ratio if ratio > 1.0 else 1.0))

            virgin_need = (1.0 - em) * dem
            if virgin_need < 0.0:
                virgin_need = 0.0
            unrec_mt[mi] = virgin_need

            # Space mining inflow (steady-state replacement delivery above 1.15 * R0)
            sp_in = 0.0
            if orb_min_factor > 0.001:
                pot = M_MAX_SPACE_LIST[mi] * orb_min_factor
                if R_m[mi] > 1.15 * R0_m[mi]:
                    pot = pot if pot < virgin_need else virgin_need
                sp_in = pot if pot < U_sp_m[mi] else U_sp_m[mi]
                U_sp_m[mi] -= sp_in
                M_space_total += sp_in

            net_v = virgin_need - sp_in
            sp_excess = 0.0
            if net_v < 0.0:
                sp_excess = -net_v
                net_v = 0.0

            # Conventional mining
            conv_take = net_v if net_v < R_m[mi] else R_m[mi]
            fm = max(1e-6, R_m[mi] / R0_m[mi])
            mult = fm ** (-alpha_m)
            if mult > 12.0:
                mult = 12.0
            R_m[mi] -= conv_take
            rem_need = net_v - conv_take
            mine_e_tot += conv_take * MINE_E0_LIST[mi] * mult

            # Unconventional seawater / deep-crust mining
            if rem_need > 0.0 and gate_unconv > 0.05 and U_un_m[mi] > 0.0 and surplus_e > 0.0:
                ue = UNCONV_E_LIST[mi]
                max_by_e = surplus_e / ue
                unc = min(rem_need, U_un_m[mi], max_by_e) * gate_unconv
                U_un_m[mi] -= unc
                e_used = unc * ue
                surplus_e = max(0.0, surplus_e - e_used)
                unconv_e_tot += e_used
                rem_need -= unc
                M_unconv_total += unc

            if sp_excess > 0.0:
                R_m[mi] += sp_excess

            min_short[mi] = _clamp01(rem_need / dem) if dem > 1e-9 else 0.0

        # Space uranium boost
        if R_u < 0.8 * R0_u and orb_min_factor > 0.01:
            u_sp = min(M_MAX_SPACE_U * orb_min_factor, U_sp_u)
            U_sp_u -= u_sp
            R_u += u_sp
            M_space_total += u_sp

        # Net energy & decoupled heat rejection (exact conservation: Q_waste = Q_bio + Q_space)
        total_mat_oh = mine_e_tot + rec_e_tot + unconv_e_tot
        E_net_usable_EJ = max(0.0, E_net_total_EJ - total_mat_oh)
        E_net_TW = E_net_usable_EJ * inv_ej_tw
        Q_terr_TW = (E_terr_gross_EJ + total_mat_oh) * inv_ej_tw

        phi_space = 0.85 * (K_orb / (K_orb + 0.65 * space_barrier)) * gate_rad * (1.0 - 0.50 * kessler_block)
        if phi_space < 0.0:
            phi_space = 0.0
        elif phi_space > 0.85:
            phi_space = 0.85
        Q_bio_TW = (1.0 - phi_space) * Q_terr_TW
        Q_space_TW = phi_space * Q_terr_TW + (E_orb_in_space_EJ * inv_ej_tw)
        Q_waste_TW = Q_bio_TW + Q_space_TW

        # 7. Scarcity & mineral multiplier
        if is_human:
            min_crit_short = (
                0.45 * min_short[IDX_CU] + 0.20 * min_short[IDX_LI] + 0.10 * min_short[IDX_REE]
                + 0.15 * min_short[IDX_FE] + 0.10 * min_short[IDX_P]
            )
        else:
            min_crit_short = (
                0.40 * min_short[IDX_CU] + 0.25 * min_short[IDX_LI] + 0.20 * min_short[IDX_REE]
                + 0.08 * min_short[IDX_SI] + 0.07 * min_short[IDX_AL]
            )
        for u in range(M):
            scarcity_u[u] = _clamp01(0.55 * e_short_u[u] + 0.45 * min_crit_short)
        mat_mult_glob = max(0.05, 1.0 - 0.85 * min_crit_short)

        # 8. Capital, bounded orbital capital, renewables, fusion, eco capital
        inv_en_tot = 1.0 / (E_net_total_EJ if E_net_total_EJ > 1e-6 else 1e-6)
        fed_orb_boost = 1.0 + 0.35 * fed_share
        orb_cap_glob_scale = 24.0 * (1.0 + 0.35 * log_a) / space_barrier
        k_terr_cap_scale = 2.4 if is_human else 2.8
        ren_build_base = 6.0 + 28.0 * smooth_sig(A_glob - 1.2, 1.5)
        fus_build_base = 40.0 * smooth_sig(A_glob - A_FUS, 2.5) if A_glob > A_FUS - 0.4 else 0.0

        for u in range(M):
            cs = cap_shares[u]
            e_u = E_net_usable_EJ * (E_net_u[u] * inv_en_tot)
            au = A_reg[u] if A_reg[u] > 1.0 else 1.0
            a_prod = 1.0 + 0.25 * m_log(au)

            # Terrestrial capital
            k_cap_u = k_terr_cap_scale * cs * (1.0 + 0.30 * log_a)
            inv_terr = 0.055 * (w_terr[u] / 0.24) * (e_u / 605.0) * a_prod * mat_mult_glob
            if K_terr_reg[u] > k_cap_u:
                r_cap = k_cap_u / max(K_terr_reg[u], 1e-6)
                inv_terr *= max(0.10, r_cap * r_cap)
            K_terr_reg[u] = max(0.0, (1.0 - inv_tau_infra) * K_terr_reg[u] + inv_terr)

            # Orbital capital with realistic solar-system saturation cap
            orb_gate_build = smooth_sig(au - (A_SPACE - 0.8), 2.2)
            k_orb_cap_u = orb_cap_glob_scale * cs
            if orb_gate_build > 0.005 and K_orb_reg[u] < k_orb_cap_u:
                e_orb_seed = min(e_u, 4.0 * cs * 605.0)
                sat = max(0.02, 1.0 - K_orb_reg[u] / max(k_orb_cap_u, 1e-6))
                inv_orb = 0.065 * (w_orb[u] / 0.12) * (e_orb_seed / 605.0) * a_prod * orb_gate_build * fed_orb_boost * sat / space_barrier
                inv_orb *= (1.0 - 0.60 * kessler_block)
            else:
                inv_orb = 0.0
            K_orb_reg[u] = max(0.0, (1.0 - inv_tau_orb) * K_orb_reg[u] + inv_orb)

            # Ecological restoration capital
            inv_eco = 0.035 * (w_eco[u] / 0.12) * (min(e_u, 4.0 * cs * 605.0) / 605.0) * (0.4 + 0.6 * gate_eco)
            K_eco_reg[u] = max(0.0, 0.95 * K_eco_reg[u] + inv_eco)

            # Renewables
            ren_b = ren_build_base * cs * (e_u / 40.0) * mat_mult_glob / (1.0 + 0.02 * E_ren_reg[u])
            if ren_b > 35.0 * cs:
                ren_b = 35.0 * cs
            E_ren_reg[u] = max(0.0, (1.0 - inv_tau_ren) * E_ren_reg[u] + ren_b)

            # Fusion
            if fus_build_base > 0.0:
                f_b = fus_build_base * cs * (e_u / 60.0) * mat_mult_glob
                if f_b > 60.0 * cs:
                    f_b = 60.0 * cs
                E_fus_reg[u] = max(0.0, (1.0 - inv_tau_fus) * E_fus_reg[u] + f_b)

            # Nuclear fission
            nuc_cap_reg[u] = max(0.0, (1.0 - inv_tau_nuc) * nuc_cap_reg[u] + 0.8 * cs * (1.0 - e_short_u[u]))

        # 9. Recycling rates (Second Law ceiling strictly < 1.0)
        rec_inc = 0.0
        for u in range(M):
            rec_inc += w_eco[u] * (K_terr_reg[u] + 0.5 * min(K_orb_reg[u], 4.0 * cap_shares[u]))
        cum_rec_effort += rec_inc * 6.5
        fus_boost = 1.0 + 0.65 * smooth_sig(A_glob - A_FUS, 2.5)
        rec_fac = 1.0 - m_exp(-rec_rate * cum_rec_effort * fus_boost)
        for mi in range(N_MIN):
            val = eta0_m[mi] + (eta_max_m[mi] - eta0_m[mi]) * rec_fac
            cap = eta_max_m[mi] if eta_max_m[mi] < 0.995 else 0.995
            eta_m[mi] = 0.0 if val < 0.0 else (cap if val > cap else val)

        # 10. Population (Human) vs. Embodied Body & Cognitive Mind Reproduction (AI)
        if is_human:
            b_ratio = (B / 0.58) ** 0.70 if B > 0.0 else 0.0
            ag_global = (
                1.20 * P0_global * (0.40 + 0.60 * b_ratio)
                * max(0.35, 1.0 - 0.065 * max(0.0, dT - 1.5))
                * max(0.25, 1.0 - 0.16 * F_soot)
                * (1.0 - 0.40 * min_short[IDX_P])
            )
            for u in range(M):
                pu = P_human_reg[u]
                if pu <= 0.0:
                    continue
                au = A_reg[u] if A_reg[u] > 1.0 else 1.0
                farm_loc = 0.40 * ag_global * arable_share[u]
                farm_tr = 0.60 * ag_global * pop_shares[u] * (0.55 + 0.45 * trade_access[u])
                syn_cap = 1.35 * P0_global * pop_shares[u] * gate_sub * (1.0 - e_short_u[u])
                food_ratio = (farm_loc + farm_tr + syn_cap) / max(pu, 1.0)
                f_u = _clamp01((1.0 if food_ratio > 1.0 else food_ratio) * (1.0 - 0.55 * e_short_u[u]))

                bm = 1.0 + (birth_mult_0[u] - 1.0) * m_exp(-0.55 * (au - 1.0))
                b_u = b_min + (b_0 * bm - b_min) * m_exp(-lambda_b * (au - 1.0)) * (f_u / (f_u + F_half))

                d_min_u = 0.0048 + 0.0030 / (1.0 + 0.45 * (au - 1.0))
                d_famine = 0.065 * ((1.0 - f_u) ** 1.6)
                d_heat = 0.0012 * (max(0.0, dT - 2.0) ** 2) / (1.0 + 0.15 * (au - 1.0))
                d_bio = 0.011 * (max(0.0, 0.30 - B) / 0.30) * (1.0 - 0.65 * gate_sub)
                d_u = d_min_u + d_famine + d_heat + d_bio
                P_human_reg[u] = max(0.0, pu * (1.0 + b_u - d_u))
        else:
            relief = _clamp01(0.45 * gate_sub + 0.55 * (1.0 if K_orb > 0.35 else orb_min_factor))
            target_ratio = 0.25 + 0.55 * relief
            pb_cap_glob = 14.0e9 + 20.0e9 * min(1.0, K_orb / 10.0)
            for u in range(M):
                nm = N_mind_reg[u]
                pb = P_body_reg[u]
                ku_tot = K_terr_reg[u] + min(K_orb_reg[u], 12.0 * cap_shares[u])
                e_mind_avail = max(0.0, E_net_usable_EJ * (E_net_u[u] * inv_en_tot) * 0.65)
                mind_cap_e = (e_mind_avail / max(e_mind_per_B, 1e-4)) * 1e9
                mind_cap_hw = (ku_tot / K0_global) * (32.0e9 + 140.0e9 * max(0.0, A_glob - 1.0) / 10.0)
                mind_cap_max = 180.0e9 * (0.5 * cap_shares[u] + 0.5 * pop_shares[u])
                mind_cap = min(mind_cap_max, max(0.0, min(mind_cap_e, mind_cap_hw)))
                if mind_cap > nm:
                    N_mind_reg[u] = nm + 0.045 * (mind_cap - nm) * (0.4 + 0.6 * (1.0 - min_crit_short))
                else:
                    N_mind_reg[u] = max(0.0, nm - 0.10 * (nm - mind_cap))

                pb_cap_u = pb_cap_glob * pop_shares[u]
                pb_target = min(pb_cap_u, target_ratio * N_mind_reg[u])
                build_cap = P0_global * pop_shares[u] * 0.18 * (1.0 + 0.8 * min(K_orb, 10.0)) * mat_mult_glob
                build = min(max(0.0, pb_target - (1.0 - delta_body_ai) * pb), build_cap)
                P_body_reg[u] = max(0.0, (1.0 - delta_body_ai) * pb + build)

        # 11. Shared Tech Tree / AI Self-Training (normalized to Year-0 global R&D = 1.0)
        k_eff_glob = 0.0
        for u in range(M):
            ke = K_terr_reg[u] + 0.35 * min(K_orb_reg[u], 8.0 * cap_shares[u])
            k_eff_u[u] = ke
            k_eff_glob += ke

        if is_human:
            rd_glob = sum(w_rd[u] * k_eff_u[u] * (1.0 - 0.65 * e_short_u[u]) for u in range(M)) / 0.14
            for u in range(M):
                cs = cap_shares[u] if cap_shares[u] > 0.01 else 0.01
                rd_loc = (w_rd[u] / 0.14) * (k_eff_u[u] / cs) * (1.0 - 0.65 * e_short_u[u])
                I_rd = (0.45 * rd_loc + 0.55 * rd_glob) * (0.80 + 0.35 * fed_share)
                p_fac = (max(P_human_reg[u], 0.0) / max(P0_global * pop_shares[u], 1.0)) ** 0.30
                if p_fac > 1.5:
                    p_fac = 1.5
                dA = kappa * m_log1p(max(0.0, I_rd)) * p_fac * (1.0 - A_reg[u] / A_MAX)
                A_reg[u] = min(A_MAX, A_reg[u] + max(0.0, dA))
        else:
            c_glob = sum(w_rd[u] * k_eff_u[u] * (1.0 - 0.65 * e_short_u[u]) for u in range(M)) / 0.22
            for u in range(M):
                cs = cap_shares[u] if cap_shares[u] > 0.01 else 0.01
                c_loc = (w_rd[u] / 0.22) * (k_eff_u[u] / cs) * (1.0 - 0.65 * e_short_u[u])
                n_ratio = max(0.0, N_mind_reg[u] / max(P0_global * pop_shares[u], 1.0) - 1.0)
                C_train = (0.40 * c_loc + 0.60 * c_glob) * (1.0 + 0.15 * m_log1p(n_ratio))
                phi_phys = k_eff_glob / (k_eff_glob + 0.50 + 0.18 * max(0.0, A_reg[u] - 1.0))
                phi_fb = (0.50 + 0.50 * fed_share) * phi_phys
                dA = kappa * m_log1p(max(0.0, C_train)) * phi_fb * (1.0 - A_reg[u] / A_MAX)
                if dA > 0.30:
                    dA = 0.30
                elif dA < 0.0:
                    dA = 0.0
                A_reg[u] = min(A_MAX, A_reg[u] + dA)

        mean_A_new = sum(A_reg) / M
        diff_rate = (0.025 + 0.08 * fed_share) if is_human else (0.04 + 0.12 * fed_share)
        for u in range(M):
            A_reg[u] += diff_rate * (mean_A_new - A_reg[u])

        # 12. Geopolitical/Alignment Drift, Conflict & Kessler Syndrome
        orb_riv_factor = 0.16 * (K_orb / (K_orb + 3.0)) if K_orb > 0.15 else 0.0
        dt_pos = dT if dT > 0.0 else 0.0
        dt_drift = 0.04 * (dT - 1.5) if dT > 1.5 else 0.0
        for pidx in range(66):
            u, v, pair_w = PAIR_LIST[pidx]
            wr = war_rem[pidx]
            if wr > 0:
                war_rem[pidx] = wr - 1
                dmg = 0.008 * pair_w
                K_terr_reg[u] *= (1.0 - dmg)
                K_terr_reg[v] *= (1.0 - dmg)
                if is_human:
                    dp = 1.0 - 0.004 * pair_w
                    P_human_reg[u] *= dp
                    P_human_reg[v] *= dp
                else:
                    db = 1.0 - 0.006 * pair_w
                    dm = 1.0 - 0.003 * pair_w
                    P_body_reg[u] *= db
                    P_body_reg[v] *= db
                    N_mind_reg[u] *= dm
                    N_mind_reg[v] *= dm
                continue

            su = sigma[u][v]
            sc_uv = 0.5 * (scarcity_u[u] + scarcity_u[v])
            orb_riv = orb_riv_factor * (su - 0.45) if su > 0.45 else 0.0
            d_sig = drift_rate * (0.35 + 1.15 * sc_uv + orb_riv + dt_drift) - 0.022 * (1.0 - sc_uv)
            if su < 0.38:
                d_sig -= 0.006
            # Irwin-Hall approximate Gaussian (mean 0, std 0.015)
            ns = su + d_sig + (rand() + rand() + rand() - 1.5) * 0.030
            if ns < 0.0:
                ns = 0.0
            elif ns > 1.0:
                ns = 1.0
            sigma[u][v] = ns
            sigma[v][u] = ns

            if K_terr_reg[u] + K_orb_reg[u] < 0.005 or K_terr_reg[v] + K_orb_reg[v] < 0.005:
                continue
            arg = beta1 * (sc_uv + orb_riv) + beta2 * ns + beta3 * dt_pos
            if arg > 12.0:
                arg = 12.0
            lam = lambda_0 * pair_w * m_exp(arg)
            if lam > 2.0:
                lam = 2.0
            if rand() < (1.0 - m_exp(-lam)):
                cumulative_wars += 1
                if yr_first_war is None:
                    yr_first_war = t + 1
                war_rem[pidx] = randint(2, 5)
                shock = uniform(0.03, 0.09)
                K_terr_reg[u] *= (1.0 - shock)
                K_terr_reg[v] *= (1.0 - shock)
                if is_human:
                    dp = 1.0 - 0.5 * shock
                    P_human_reg[u] *= dp
                    P_human_reg[v] *= dp
                else:
                    db = 1.0 - 0.8 * shock
                    dm = 1.0 - 0.35 * shock
                    P_body_reg[u] *= db
                    P_body_reg[v] *= db
                    N_mind_reg[u] *= dm
                    N_mind_reg[v] *= dm

                if nuclear_armed[u] or nuclear_armed[v] or (K_orb > 0.05):
                    p_esc = 0.025 + 0.075 * ns + 0.050 * sc_uv
                    if rand() < p_esc:
                        cumulative_escalations += 1
                        if yr_first_esc is None:
                            yr_first_esc = t + 1
                        esc_dmg = uniform(0.18, 0.38)
                        K_terr_reg[u] *= (1.0 - esc_dmg)
                        K_terr_reg[v] *= (1.0 - esc_dmg)
                        sys_hit = 1.0 - uniform(0.06, 0.14)
                        for uu in range(M):
                            K_terr_reg[uu] *= sys_hit
                        if is_human:
                            dp = 1.0 - 0.75 * esc_dmg
                            P_human_reg[u] *= dp
                            P_human_reg[v] *= dp
                        else:
                            db = 1.0 - 0.90 * esc_dmg
                            dm = 1.0 - 0.55 * esc_dmg
                            P_body_reg[u] *= db
                            P_body_reg[v] *= db
                            N_mind_reg[u] *= dm
                            N_mind_reg[v] *= dm
                            mind_sys = 1.0 - uniform(0.05, 0.12)
                            for uu in range(M):
                                N_mind_reg[uu] *= mind_sys
                        F_soot += uniform(1.2, 3.0)
                        B = max(0.0, B - uniform(0.015, 0.045))
                        if K_orb > 0.02:
                            cumulative_kessler += 1
                            if yr_first_kessler is None:
                                yr_first_kessler = t + 1
                            kessler = min(1.0, kessler + uniform(0.55, 0.85))
                            orb_dmg = 1.0 - uniform(0.35, 0.60)
                            for uu in range(M):
                                K_orb_reg[uu] *= orb_dmg

        if kessler > 0.0:
            kessler = max(0.0, kessler - (0.040 + 0.015 * log_a))

        # 13. Aggregates & land use
        K_terr = sum(K_terr_reg)
        K_orb = sum(K_orb_reg)
        K_eco = sum(K_eco_reg)
        A_glob = sum(A_reg) / M
        if is_human:
            P_human = sum(P_human_reg)
        else:
            P_body = sum(P_body_reg)
            N_mind = sum(N_mind_reg)
            if P_body < 0.80 * P0_global and N_mind >= 0.80 * P0_global and collapse_year is None:
                ever_consolidated = True

        offshore_relief = max(0.50, 1.0 - 0.35 * min(1.0, K_orb / 1.5))
        if is_human:
            p_rel = P_human / P0_global
            target_L = 0.369 * (0.85 * p_rel + 0.15 * K_terr) * (1.0 - 0.55 * gate_sub) * offshore_relief
        else:
            pb_terr_rel = (P_body / P0_global) / (1.0 + 0.25 * K_orb)
            target_L = 0.105 * (0.45 * pb_terr_rel + 0.55 * K_terr) * offshore_relief
        L_use = max(0.02, min(0.75, L_use + 0.08 * (target_L - L_use)))

        # 14. Open-system entropy (strictly non-decreasing), climate (Q_bio only), biosphere
        T_surf_K = max(250.0, T_preind_K + dT)
        dS_disp = 0.0
        for mi in range(N_MIN):
            dS_disp += disp_list[mi] * unrec_mt[mi]
        S_total += (max(0.0, Q_bio_TW) * EJ_PER_TW_YR) / T_surf_K + (max(0.0, Q_space_TW) * EJ_PER_TW_YR) / 380.0 + dS_disp

        t_next = t + 1
        dac_GtCO2 = 22.0 * gate_eco * (K_eco / (K_eco + 0.35))
        dC_emit = emissions_GtCO2 * inv_gtco2
        dC_dac = min(max(0.0, C_atm - 280.0), dac_GtCO2 * inv_gtco2)
        excess_atm = max(0.0, C_atm - 280.0)
        tau_fast = 34.0 * (1.0 + 0.0022 * excess_atm)
        ex_fast = (C_atm - C_slow) / tau_fast
        ex_slow = (C_slow - (280.0 + 0.22 * excess_atm)) / 260.0
        C_atm = max(275.0, C_atm + dC_emit - dC_dac - ex_fast)
        C_slow = max(275.0, C_slow + 0.65 * ex_fast - ex_slow)

        if is_human:
            xi_nonco2 = 1.15 - 0.10 * gate_sub
        else:
            xi_nonco2 = 1.15 - 0.12 * (1.0 if t_next >= 25 else t_next / 25.0)
        F_total = 5.35 * m_log(max(C_atm, 100.0) / 280.0) * xi_nonco2 + Q_bio_TW / 510.0 - 0.45 * m_exp(-t_next / 85.0) - F_soot
        F_soot *= inv_soot_tau
        if F_soot < 1e-6:
            F_soot = 0.0
        T_eq = ecs_factor * F_total
        dT = max(-4.0, dT + (T_eq - dT) / 30.0)

        # Biosphere + hysteresis + active restoration
        if B < ext_thresh:
            hyst_locked = True
            if B_max > hyst_cap:
                B_max = hyst_cap
        R_eco = 0.0
        if gate_eco > 0.01 and K_eco > 0.0:
            headroom = max(0.0, 1.0 - B / max(B_max, 1e-6))
            R_eco = 0.045 * gate_eco * (K_eco / (K_eco + 0.35)) * headroom
            if hyst_locked and K_eco > 0.05 and gate_eco > 0.25:
                B_max = min(0.45, B_max + 0.004 * gate_eco * min(1.0, K_eco / 0.25))
        growth = 0.026 * B * (1.0 - B / max(B_max, 1e-6))
        dmg = 0.00042 * dT * dT + 0.000085 * Q_bio_TW + 0.011 * L_use
        b_scale = min(1.0, B / 0.15) if B < 0.15 else 1.0
        next_B = B + growth + R_eco - dmg * b_scale
        if next_B < 0.0:
            next_B = 0.0
        elif next_B > 1.0:
            next_B = 1.0
        if next_B < ext_thresh:
            hyst_locked = True
            if B_max > hyst_cap:
                B_max = hyst_cap
        if hyst_locked and next_B > B_max:
            next_B = B_max
        B = next_B

        # Development index D(t)
        D_index = compute_open_D(K_terr, K_orb, K0_global, A_glob, A0_global, E_net_TW, Q_bio_TW, B)

        # Inline audit checks
        if S_total + 1e-9 < prev_S:
            audit_ok = False
            audit_msg = f"Entropy decreased at t={t_next}: {prev_S} -> {S_total}"
        if not (m_isfinite(D_index) and m_isfinite(B) and m_isfinite(S_total)):
            audit_ok = False
            audit_msg = f"Non-finite value at t={t_next}"
        if phi_space < -1e-9 or phi_space > 0.8501:
            audit_ok = False
            audit_msg = f"phi_space out of bounds at t={t_next}: {phi_space}"

        # Milestones & tipping points
        for i_ms in range(6):
            if ms_years[i_ms] is None and A_glob >= ms_thrs[i_ms]:
                ms_years[i_ms] = t_next
        if yr_temp_2C is None and dT >= 2.0:
            yr_temp_2C = t_next
        if yr_temp_3C is None and dT >= 3.0:
            yr_temp_3C = t_next
        if B < ext_thresh:
            ever_extinct = True
            if yr_bio_extinct is None:
                yr_bio_extinct = t_next
        if yr_fossil_20 is None and (R_f[0] + R_f[1] + R_f[2]) / R0_fossil_total < 0.20:
            yr_fossil_20 = t_next
        if yr_mineral_20 is None and (
            R_m[IDX_CU] / R0_m[IDX_CU] < 0.20
            or R_m[IDX_LI] / R0_m[IDX_LI] < 0.20
            or R_m[IDX_REE] / R0_m[IDX_REE] < 0.20
        ):
            yr_mineral_20 = t_next

        # Fair collapse rule
        if collapse_year is None:
            K_tot_now = K_terr + K_orb
            if is_human:
                if K_tot_now < 0.15 * K0_global or P_human < 0.10 * P0_global:
                    collapse_year = t_next
            else:
                if K_tot_now < 0.15 * K0_global or N_mind < 0.10 * P0_global:
                    collapse_year = t_next

        if record_series and t_next == next_rec_yr:
            _rec(ts_idx)
            ts_idx += 1
            next_rec_yr = sample_years[ts_idx] if ts_idx < len(sample_years) else n_years + 1

    collapsed = collapse_year is not None
    surv_horizon = (collapse_year if collapsed else n_years) / float(n_years)
    sustainable_1000 = (not collapsed) and (B >= 0.25)

    outcomes = {
        "multiple_wars": cumulative_wars >= 2,
        "wars_count": cumulative_wars,
        "escalation": cumulative_escalations > 0,
        "escalations_count": cumulative_escalations,
        "kessler_count": cumulative_kessler,
        "kessler_hit": cumulative_kessler > 0,
        "collapsed": collapsed,
        "collapse_year": collapse_year,
        "survival_horizon": surv_horizon,
        "biosphere_extinct": ever_extinct,
        "sustainable_survival_1000yr": sustainable_1000,
        "ever_consolidated": ever_consolidated,
        "final_P_pop_B": (P_human if is_human else P_body) * 1e-9,
        "final_N_mind_B": (P_human if is_human else N_mind) * 1e-9,
        "final_K_terr": K_terr,
        "final_K_orb": K_orb,
        "final_A": A_glob,
        "final_B": B,
        "final_D": D_index,
        "final_dT": dT,
        "final_S": S_total,
        "final_Q_bio_TW": Q_bio_TW,
        "final_Q_space_TW": Q_space_TW,
        "final_M_space_Mt": M_space_total,
        "milestone_years": {ms_names[i]: ms_years[i] for i in range(6)},
        "tipping_years": {
            "temp_2C": yr_temp_2C,
            "temp_3C": yr_temp_3C,
            "first_major_war": yr_first_war,
            "first_escalation": yr_first_esc,
            "first_kessler": yr_first_kessler,
            "biosphere_extinction": yr_bio_extinct,
            "cu_li_ree_below_20pct": yr_mineral_20,
            "fossil_below_20pct": yr_fossil_20,
            "collapse": collapse_year,
        },
        "audit_ok": audit_ok,
        "audit_msg": audit_msg,
    }

    return {
        "planet_type": planet_type,
        "seed": seed,
        "init_snapshot": init_snapshot,
        "outcomes": outcomes,
        "series": ts,
    }
