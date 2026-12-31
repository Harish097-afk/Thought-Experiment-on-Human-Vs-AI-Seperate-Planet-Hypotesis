"""Layer 1 Open-System System Dynamics: Thermodynamics, resources, substitution, space mining, climate, and biosphere.

Pure Python 3.12 standard library implementation.
Both Planet(Human) and Planet(AI) share identical initial conditions loaded from baseline_data.json
and identical laws of physics and scientific tech-tree thresholds.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple

EJ_PER_TW_YR = 31.5576  # 1 TW * 365.25 days * 86400 s = 31.5576 EJ

FOSSIL_KEYS: Tuple[str, ...] = ("oil", "natural_gas", "coal")
ENERGY_STOCK_KEYS: Tuple[str, ...] = ("oil", "natural_gas", "coal", "uranium")
MINERAL_KEYS: Tuple[str, ...] = ("copper", "lithium", "ree", "silicon", "iron", "aluminum", "phosphorus")
SCARCE_MINERALS: Tuple[str, ...] = ("copper", "lithium", "ree")
ABUNDANT_MINERALS: Tuple[str, ...] = ("silicon", "iron", "aluminum")
ALL_STOCK_KEYS: Tuple[str, ...] = ENERGY_STOCK_KEYS + MINERAL_KEYS

# Shared open-ended scientific tech-tree thresholds (identical for both planets)
A_MAX = 20.0
A_SUB = 1.75      # Abundant-material substitution (C/Si/Fe/Al) + synthetic food option
A_UNCONV = 2.40   # Deep-crustal and seawater mineral/uranium extraction
A_FUS = 3.20      # Commercial nuclear fusion & high-efficiency separation/recycling
A_SPACE = 4.20    # Lunar/NEA space mining, orbital solar, and K_orb manufacturing
A_RAD = 5.50      # Off-planet compute/industry & space-based waste-heat rejection
A_ECO = 6.50      # Active ecological restoration & gigatonne carbon drawdown

MILESTONE_THRESHOLDS: Tuple[Tuple[str, float], ...] = (
    ("A_sub", A_SUB),
    ("A_unconv", A_UNCONV),
    ("A_fus", A_FUS),
    ("A_space", A_SPACE),
    ("A_rad", A_RAD),
    ("A_eco", A_ECO),
)

# Minimum scarce-mineral intensity fractions after full material substitution
PSI_MIN: Dict[str, float] = {
    "copper": 0.12,
    "lithium": 0.08,
    "ree": 0.10,
}

# Baseline separation/recycling energy cost per Mt recycled (EJ/Mt) before logarithmic entropy penalty
RECYCLE_BASE_ENERGY_EJ_PER_MT: Dict[str, float] = {
    "copper": 0.025,
    "lithium": 0.045,
    "ree": 0.070,
    "silicon": 0.030,
    "iron": 0.008,
    "aluminum": 0.015,
    "phosphorus": 0.012,
}

PARAM_NAMES: Tuple[str, ...] = (
    "eroi_alpha_fossil",
    "eroi_alpha_mineral",
    "climate_sensitivity_ecs",
    "recycle_tech_rate",
    "lifespan_scale",
    "tech_gain_kappa",
    "drift_rate",
    "space_cost_barrier",
    "conflict_scarcity_beta1",
    "conflict_drift_beta2",
)

PARAM_BOUNDS: Dict[str, Tuple[float, float]] = {
    "eroi_alpha_fossil": (0.55, 1.35),
    "eroi_alpha_mineral": (0.35, 1.05),
    "climate_sensitivity_ecs": (2.20, 4.50),
    "recycle_tech_rate": (0.015, 0.055),
    "lifespan_scale": (0.75, 1.25),
    "tech_gain_kappa": (0.0, 1.0),
    "drift_rate": (0.0, 1.0),
    "space_cost_barrier": (0.60, 1.60),
    "conflict_scarcity_beta1": (0.90, 2.60),
    "conflict_drift_beta2": (0.90, 2.50),
}

CONFLICT_CLIMATE_BETA3 = 0.38
T_RAD_SPACE_K = 380.0  # Effective radiator rejection temperature (K) for space waste heat


@dataclass(slots=True)
class SimParams:
    eroi_alpha_fossil: float
    eroi_alpha_mineral: float
    climate_sensitivity_ecs: float
    recycle_tech_rate: float
    lifespan_scale: float
    tech_gain_kappa: float   # normalized [0, 1]
    drift_rate: float        # normalized [0, 1]
    space_cost_barrier: float
    conflict_scarcity_beta1: float
    conflict_drift_beta2: float

    def effective_kappa(self, planet_type: str) -> float:
        if planet_type == "human":
            return 0.005 + self.tech_gain_kappa * (0.017 - 0.005)
        return 0.022 + self.tech_gain_kappa * (0.075 - 0.022)

    def effective_drift_rate(self, planet_type: str) -> float:
        if planet_type == "human":
            return 0.012 + self.drift_rate * (0.048 - 0.012)
        return 0.010 + self.drift_rate * (0.072 - 0.010)


def unit_to_params(u: List[float] | Tuple[float, ...]) -> SimParams:
    vals = []
    for i, name in enumerate(PARAM_NAMES):
        lo, hi = PARAM_BOUNDS[name]
        x = max(0.0, min(1.0, float(u[i])))
        vals.append(lo + x * (hi - lo))
    return SimParams(*vals)


def load_baseline(path: str | Path | None = None) -> Dict:
    if path is None:
        path = Path(__file__).with_name("baseline_data.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def smooth_sig(x: float, k: float = 3.0) -> float:
    z = k * x
    if z > 40.0:
        return 1.0
    if z < -40.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def material_substitution(mineral: str, A: float) -> float:
    """Return demand intensity multiplier psi_i(A).

    Scarce minerals (Cu, Li, REE) decline smoothly toward psi_min once A >= A_sub.
    Abundant substitutes (Si, Fe, Al) absorb part of the displaced demand.
    Phosphorus returns 1.0 here (synthetic food reduces Human agricultural P separately).
    """
    if mineral in PSI_MIN:
        p_min = PSI_MIN[mineral]
        return p_min + (1.0 - p_min) * (1.0 - smooth_sig(A - A_SUB, k=3.0))
    if mineral in ABUNDANT_MINERALS:
        # Mean substitution progress across scarce minerals
        sig_sub = smooth_sig(A - A_SUB, k=3.0)
        mean_drop = (
            (1.0 - PSI_MIN["copper"]) + (1.0 - PSI_MIN["lithium"]) + (1.0 - PSI_MIN["ree"])
        ) / 3.0 * sig_sub
        return 1.0 + 0.45 * mean_drop
    return 1.0


def compute_initial_stocks(
    baseline: Dict,
) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float], Dict[str, float], Dict[str, float]]:
    """Return (R0, U_unconv0, U_space0, eta0, eta_max) identical for both planets."""
    R0: Dict[str, float] = {}
    eta0: Dict[str, float] = {}
    eta_max: Dict[str, float] = {}

    e_data = baseline["energy"]
    conv_fossil = 0.25
    for k in FOSSIL_KEYS:
        res = float(e_data[k]["proved_reserves_EJ"])
        tot = float(e_data[k]["total_resources_EJ"])
        R0[k] = res + conv_fossil * max(0.0, tot - res)
        eta0[k] = 0.0
        eta_max[k] = 0.0

    u_data = e_data["uranium"]
    u_res = float(u_data["reserves_Mt_U"])
    u_tot = float(u_data["total_resources_Mt_U"])
    R0["uranium"] = u_res + conv_fossil * max(0.0, u_tot - u_res)
    eta0["uranium"] = 0.0
    eta_max["uranium"] = 0.0

    m_data = baseline["minerals"]
    conv_min = 0.35
    for m in MINERAL_KEYS:
        res = float(m_data[m]["reserves_Mt"])
        tot = float(m_data[m]["total_resources_Mt"])
        R0[m] = res + conv_min * max(0.0, tot - res)
        eta0[m] = float(m_data[m]["recycling_rate_0"])
        eta_max[m] = float(m_data[m]["recycling_max"])

    off = baseline["offworld_and_unconventional"]
    U_unconv0 = {k: float(v) for k, v in off["unconventional_reserves_Mt"].items()}
    U_space0 = {k: float(v) for k, v in off["offworld_reserves_Mt"].items()}

    return R0, U_unconv0, U_space0, eta0, eta_max


@dataclass
class OpenPlanetState:
    planet_type: str
    year: int
    R: Dict[str, float]
    R0: Dict[str, float]
    U_unconv: Dict[str, float]
    U_space: Dict[str, float]
    eta: Dict[str, float]
    eta0: Dict[str, float]
    eta_max: Dict[str, float]
    cum_rec_effort: float
    E_ren_EJ: float
    E_fus_EJ: float
    E_orb_EJ: float
    Q_waste_TW: float
    Q_bio_TW: float
    Q_space_TW: float
    phi_space: float
    E_net_TW: float
    S_total_EJ_per_K: float
    C_atm_ppm: float
    C_slow_ppm: float
    delta_T_C: float
    F_soot_W_m2: float
    B: float
    B_max: float
    hysteresis_locked: bool
    L_use: float
    P_human: float
    P_body: float
    N_mind: float
    K_terr: float
    K_orb: float
    K_eco: float
    A: float
    D_index: float
    M_space_total_Mt: float
    M_unconv_total_Mt: float
    kessler_level: float
    eroi: Dict[str, float] = field(default_factory=dict)


def compute_open_D(
    K_terr: float,
    K_orb: float,
    K0: float,
    A: float,
    A0: float,
    E_net_TW: float,
    Q_bio_TW: float,
    B: float,
) -> float:
    k_term = max(0.0, (K_terr + K_orb) / max(K0, 1e-9))
    a_term = max(0.0, A / max(A0, 1e-9))
    e_term = max(0.0, min(1.0, E_net_TW / max(1e-9, E_net_TW + max(0.0, Q_bio_TW))))
    b_term = max(0.0, B)
    return (k_term ** 0.30) * (a_term ** 0.25) * (e_term ** 0.20) * (b_term ** 0.25)


def init_open_planet_state(planet_type: str, baseline: Dict) -> OpenPlanetState:
    R0, U_unconv0, U_space0, eta0, eta_max = compute_initial_stocks(baseline)
    e = baseline["energy"]
    cbg = baseline["climate_biosphere_geopolitics"]

    E_gross_0 = float(e["primary_energy_consumption_EJ_yr"])
    Q0 = E_gross_0 / EJ_PER_TW_YR
    e_net_ej = (
        float(e["oil"]["annual_consumption_EJ_yr"]) * (1.0 - 1.0 / float(e["oil"]["eroi_0"]))
        + float(e["natural_gas"]["annual_consumption_EJ_yr"]) * (1.0 - 1.0 / float(e["natural_gas"]["eroi_0"]))
        + float(e["coal"]["annual_consumption_EJ_yr"]) * (1.0 - 1.0 / float(e["coal"]["eroi_0"]))
        + float(e["uranium"]["annual_primary_supply_EJ_yr"]) * (1.0 - 1.0 / float(e["uranium"]["eroi_0"]))
        + float(e["renewables"]["annual_primary_supply_EJ_yr"]) * (1.0 - 1.0 / float(e["renewables"]["eroi_0"]))
    )
    E_net_TW_0 = e_net_ej / EJ_PER_TW_YR
    B0 = float(cbg["biosphere_health_B0"])
    P0 = float(baseline["metadata"]["population_initial"])
    K0 = float(baseline["metadata"]["capital_index_K0"])
    A0 = float(baseline["metadata"]["tech_index_A0"])
    C0 = float(cbg["co2_ppm_0"])
    T0 = float(cbg["temp_anomaly_C_0"])
    L0 = float(cbg["agricultural_land_m2"]) / float(cbg["total_land_m2"])

    eroi0 = {
        "oil": float(e["oil"]["eroi_0"]),
        "natural_gas": float(e["natural_gas"]["eroi_0"]),
        "coal": float(e["coal"]["eroi_0"]),
        "uranium": float(e["uranium"]["eroi_0"]),
        "renewables": float(e["renewables"]["eroi_0"]),
    }

    D0 = compute_open_D(K0, 0.0, K0, A0, A0, E_net_TW_0, Q0, B0)

    return OpenPlanetState(
        planet_type=planet_type,
        year=0,
        R=dict(R0),
        R0=dict(R0),
        U_unconv=dict(U_unconv0),
        U_space=dict(U_space0),
        eta=dict(eta0),
        eta0=dict(eta0),
        eta_max=dict(eta_max),
        cum_rec_effort=0.0,
        E_ren_EJ=float(e["renewables"]["annual_primary_supply_EJ_yr"]),
        E_fus_EJ=0.0,
        E_orb_EJ=0.0,
        Q_waste_TW=Q0,
        Q_bio_TW=Q0,
        Q_space_TW=0.0,
        phi_space=0.0,
        E_net_TW=E_net_TW_0,
        S_total_EJ_per_K=float(baseline["metadata"]["entropy_initial_EJ_per_K"]),
        C_atm_ppm=C0,
        C_slow_ppm=280.0 + 0.55 * (C0 - 280.0),
        delta_T_C=T0,
        F_soot_W_m2=0.0,
        B=B0,
        B_max=0.92,
        hysteresis_locked=False,
        L_use=L0,
        P_human=P0 if planet_type == "human" else 0.0,
        P_body=0.0 if planet_type == "human" else P0,
        N_mind=0.0 if planet_type == "human" else P0,
        K_terr=K0,
        K_orb=0.0,
        K_eco=0.0,
        A=A0,
        D_index=D0,
        M_space_total_Mt=0.0,
        M_unconv_total_Mt=0.0,
        kessler_level=0.0,
        eroi=eroi0,
    )


def compute_eroi_value(eroi_0: float, frac: float, alpha: float) -> float:
    f = max(0.0, min(1.0, frac))
    if f <= 0.0:
        return 1.05
    val = eroi_0 * (f ** alpha)
    return 1.05 if val < 1.05 else val


def update_recycling_rates(
    eta: Dict[str, float],
    eta0: Dict[str, float],
    eta_max: Dict[str, float],
    recycle_tech_rate: float,
    cum_rec_effort: float,
    A: float,
) -> None:
    """Update mineral recycling rates strictly below eta_max < 1.0 (Second Law ceiling)."""
    fus_boost = 1.0 + 0.65 * smooth_sig(A - A_FUS, k=2.5)
    factor = 1.0 - math.exp(-recycle_tech_rate * cum_rec_effort * fus_boost)
    for m in MINERAL_KEYS:
        val = eta0[m] + (eta_max[m] - eta0[m]) * factor
        cap = min(eta_max[m], 0.995)
        if val > cap:
            val = cap
        elif val < 0.0:
            val = 0.0
        eta[m] = val


def recycling_energy_EJ(mineral: str, recycled_Mt: float, eta_i: float, eta0_i: float) -> float:
    """Rising logarithmic separation energy cost as recycling rate approaches 100%."""
    if recycled_Mt <= 0.0:
        return 0.0
    e_base = RECYCLE_BASE_ENERGY_EJ_PER_MT[mineral]
    rem0 = max(0.02, 1.0 - eta0_i)
    rem = max(0.015, 1.0 - eta_i)
    ratio = max(1.0, rem0 / rem)
    return recycled_Mt * e_base * (1.0 + 0.45 * math.log(ratio))


def update_open_entropy(
    state: OpenPlanetState,
    Q_bio_TW: float,
    Q_space_TW: float,
    unrecycled_Mt: Dict[str, float],
    dispersion_coeffs: Dict[str, float],
    T_preind_K: float,
) -> float:
    """Universal Second Law for open Earth+space system: S_total(t+1) >= S_total(t)."""
    T_surf_K = max(250.0, T_preind_K + state.delta_T_C)
    dS_bio = (max(0.0, Q_bio_TW) * EJ_PER_TW_YR) / T_surf_K
    dS_space = (max(0.0, Q_space_TW) * EJ_PER_TW_YR) / T_RAD_SPACE_K
    dS_disp = 0.0
    for m in MINERAL_KEYS:
        val = unrecycled_Mt.get(m, 0.0)
        if val > 0.0:
            dS_disp += dispersion_coeffs[m] * val
    dS_total = dS_bio + dS_space + dS_disp
    state.S_total_EJ_per_K += dS_total
    return dS_total


def update_climate(
    state: OpenPlanetState,
    emissions_GtCO2: float,
    dac_GtCO2: float,
    ecs: float,
    t_next: int,
    gtco2_per_ppm: float,
) -> None:
    """Two-box carbon cycle + radiative forcing using biosphere waste heat Q_bio only."""
    dC_emit = emissions_GtCO2 / gtco2_per_ppm
    dC_dac = min(max(0.0, state.C_atm_ppm - 280.0), max(0.0, dac_GtCO2) / gtco2_per_ppm)

    excess_atm = max(0.0, state.C_atm_ppm - 280.0)
    revelle = 1.0 + 0.0022 * excess_atm
    tau_fast = 34.0 * revelle
    tau_slow = 260.0

    exchange_fast = (state.C_atm_ppm - state.C_slow_ppm) / tau_fast
    exchange_slow = (state.C_slow_ppm - (280.0 + 0.22 * (state.C_atm_ppm - 280.0))) / tau_slow

    next_c = state.C_atm_ppm + dC_emit - dC_dac - exchange_fast
    state.C_atm_ppm = max(275.0, next_c)
    state.C_slow_ppm = max(275.0, state.C_slow_ppm + 0.65 * exchange_fast - exchange_slow)

    if state.planet_type == "human":
        # Synthetic food at A >= A_sub lowers agricultural CH4/N2O multiplier smoothly
        sub_p = smooth_sig(state.A - A_SUB, k=2.5)
        xi_nonco2 = 1.15 - 0.10 * sub_p
    else:
        frac_t = min(1.0, t_next / 25.0)
        xi_nonco2 = 1.15 - 0.12 * frac_t

    F_co2 = 5.35 * math.log(max(state.C_atm_ppm, 100.0) / 280.0) * xi_nonco2
    F_aerosol = 0.45 * math.exp(-t_next / 85.0)
    F_waste = state.Q_bio_TW / 510.0  # Only waste heat rejected INSIDE Earth's biosphere forces dT
    F_total = F_co2 + F_waste - F_aerosol - state.F_soot_W_m2

    state.F_soot_W_m2 *= math.exp(-1.0 / 6.0)
    if state.F_soot_W_m2 < 1e-6:
        state.F_soot_W_m2 = 0.0

    T_eq = (ecs / 3.7) * F_total
    state.delta_T_C = max(-4.0, state.delta_T_C + (T_eq - state.delta_T_C) / 30.0)


def update_biosphere(
    state: OpenPlanetState,
    W_bio: float,
    r: float = 0.026,
    gamma_T: float = 0.00042,
    gamma_Q: float = 0.000085,
    gamma_L: float = 0.011,
    extinction_thresh: float = 0.15,
    hysteresis_cap: float = 0.18,
) -> None:
    """Biosphere dynamics with mass-extinction hysteresis partially relaxable via sustained A >= A_eco."""
    if state.B < extinction_thresh:
        state.hysteresis_locked = True
        if state.B_max > hysteresis_cap:
            state.B_max = hysteresis_cap

    # Active ecological restoration once A >= A_ECO and K_eco > 0
    eco_gate = smooth_sig(state.A - A_ECO, k=2.5)
    R_eco = 0.0
    if eco_gate > 0.01 and state.K_eco > 0.0:
        headroom = max(0.0, 1.0 - state.B / max(state.B_max, 1e-6))
        R_eco = 0.045 * eco_gate * (state.K_eco / (state.K_eco + 0.35)) * headroom
        if state.hysteresis_locked and state.K_eco > 0.05 and eco_gate > 0.25:
            # Partial hysteresis relaxation capped strictly at 0.45 (irreversible biodiversity loss remains)
            state.B_max = min(0.45, state.B_max + 0.004 * eco_gate * min(1.0, state.K_eco / 0.25))

    growth = r * state.B * (1.0 - state.B / max(state.B_max, 1e-6))
    dmg_T = gamma_T * (state.delta_T_C ** 2)
    dmg_Q = gamma_Q * state.Q_bio_TW
    dmg_L = gamma_L * state.L_use
    b_scale = min(1.0, state.B / 0.15) if state.B < 0.15 else 1.0
    next_B = state.B + growth + R_eco - (dmg_T + dmg_Q + dmg_L) * b_scale - W_bio

    if next_B < 0.0:
        next_B = 0.0
    elif next_B > 1.0:
        next_B = 1.0

    if next_B < extinction_thresh:
        state.hysteresis_locked = True
        if state.B_max > hysteresis_cap:
            state.B_max = hysteresis_cap
    if state.hysteresis_locked and next_B > state.B_max:
        next_B = state.B_max

    state.B = next_B


def wilson_ci(successes: int, n: int, z: float = 1.96) -> Tuple[float, float, float]:
    """Return (p_hat, ci_low, ci_high) using 95% Wilson Score confidence interval."""
    if n <= 0:
        return (0.0, 0.0, 0.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p)) / n + z2 / (4.0 * n * n))) / denom
    return (p, max(0.0, center - margin), min(1.0, center + margin))
