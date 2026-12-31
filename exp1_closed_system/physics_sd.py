"""Layer 1 System Dynamics: Global physics, thermodynamics, climate, resources, and biosphere.

Pure Python 3.12 standard library implementation.
Both Planet(Human) and Planet(AI) share identical initial conditions loaded from baseline_data.json.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple

EJ_PER_TW_YR = 31.5576  # 1 TW * 365.25 days * 86400 s = 31.5576 EJ

FOSSIL_KEYS = ("oil", "natural_gas", "coal")
ENERGY_STOCK_KEYS = ("oil", "natural_gas", "coal", "uranium")
MINERAL_KEYS = ("copper", "lithium", "ree", "silicon", "iron", "phosphorus")
ALL_STOCK_KEYS = ENERGY_STOCK_KEYS + MINERAL_KEYS

PARAM_NAMES: Tuple[str, ...] = (
    "eroi_alpha_fossil",
    "eroi_alpha_mineral",
    "climate_sensitivity_ecs",
    "recycle_tech_rate",
    "lifespan_scale",
    "conflict_scarcity_beta1",
    "conflict_drift_beta2",
    "conflict_climate_beta3",
    "tech_gain_kappa",
    "drift_rate",
)

# Unit hypercube [0, 1]^10 bounds (tech_gain_kappa and drift_rate map differently per planet type
# while staying in standardized [0, 1] space for identical LHS / Sobol designs).
PARAM_BOUNDS: Dict[str, Tuple[float, float]] = {
    "eroi_alpha_fossil": (0.55, 1.35),
    "eroi_alpha_mineral": (0.35, 1.05),
    "climate_sensitivity_ecs": (2.20, 4.50),
    "recycle_tech_rate": (0.015, 0.055),
    "lifespan_scale": (0.75, 1.25),
    "conflict_scarcity_beta1": (1.00, 2.80),
    "conflict_drift_beta2": (1.00, 2.60),
    "conflict_climate_beta3": (0.20, 0.65),
    "tech_gain_kappa": (0.0, 1.0),
    "drift_rate": (0.0, 1.0),
}


@dataclass(slots=True)
class SimParams:
    eroi_alpha_fossil: float
    eroi_alpha_mineral: float
    climate_sensitivity_ecs: float
    recycle_tech_rate: float
    lifespan_scale: float
    conflict_scarcity_beta1: float
    conflict_drift_beta2: float
    conflict_climate_beta3: float
    tech_gain_kappa: float  # normalized [0, 1]
    drift_rate: float       # normalized [0, 1]

    def effective_kappa(self, planet_type: str) -> float:
        if planet_type == "human":
            return 0.012 + self.tech_gain_kappa * (0.036 - 0.012)
        return 0.05 + self.tech_gain_kappa * (0.22 - 0.05)

    def effective_drift_rate(self, planet_type: str) -> float:
        if planet_type == "human":
            return 0.012 + self.drift_rate * (0.045 - 0.012)
        return 0.010 + self.drift_rate * (0.065 - 0.010)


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


def compute_initial_stocks(baseline: Dict) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float]]:
    """Return (R0, eta0, eta_max) identical for both Planet(Human) and Planet(AI).

    Extractable stock = proved_reserves + conv_frac * (total_resources - proved_reserves)
    with conv_frac = 0.25 for energy fuels and 0.35 for minerals.
    """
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

    return R0, eta0, eta_max


@dataclass
class PlanetState:
    planet_type: str
    year: int
    R: Dict[str, float]
    R0: Dict[str, float]
    eta: Dict[str, float]
    eta0: Dict[str, float]
    eta_max: Dict[str, float]
    cum_rec_effort: float
    E_ren_EJ: float
    Q_waste_TW: float
    E_net_TW: float
    S_EJ_per_K: float
    C_atm_ppm: float
    C_slow_ppm: float
    delta_T_C: float
    F_soot_W_m2: float
    B: float
    B_max: float
    hysteresis_locked: bool
    L_use: float
    P: float
    K: float
    A: float
    D_index: float
    eroi: Dict[str, float] = field(default_factory=dict)


def init_planet_state(planet_type: str, baseline: Dict) -> PlanetState:
    R0, eta0, eta_max = compute_initial_stocks(baseline)
    e = baseline["energy"]
    cbg = baseline["climate_biosphere_geopolitics"]

    E_gross_0 = float(e["primary_energy_consumption_EJ_yr"])
    Q0 = E_gross_0 / EJ_PER_TW_YR
    # Initial net energy calculated from baseline EROI values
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
    L0 = float(cbg["agricultural_land_m2"]) / float(cbg["total_land_m2"])  # ~0.3692

    eroi0 = {
        "oil": float(e["oil"]["eroi_0"]),
        "natural_gas": float(e["natural_gas"]["eroi_0"]),
        "coal": float(e["coal"]["eroi_0"]),
        "uranium": float(e["uranium"]["eroi_0"]),
        "renewables": float(e["renewables"]["eroi_0"]),
    }

    eff_ratio0 = max(0.0, min(1.0, E_net_TW_0 / max(Q0, 1e-9)))
    D0 = (K0 ** 0.40) * (eff_ratio0 ** 0.30) * (B0 ** 0.30)

    return PlanetState(
        planet_type=planet_type,
        year=0,
        R=dict(R0),
        R0=dict(R0),
        eta=dict(eta0),
        eta0=dict(eta0),
        eta_max=dict(eta_max),
        cum_rec_effort=0.0,
        E_ren_EJ=float(e["renewables"]["annual_primary_supply_EJ_yr"]),
        Q_waste_TW=Q0,
        E_net_TW=E_net_TW_0,
        S_EJ_per_K=float(baseline["metadata"]["entropy_initial_EJ_per_K"]),
        C_atm_ppm=C0,
        C_slow_ppm=280.0 + 0.55 * (C0 - 280.0),
        delta_T_C=T0,
        F_soot_W_m2=0.0,
        B=B0,
        B_max=0.92,
        hysteresis_locked=False,
        L_use=L0,
        P=P0,
        K=K0,
        A=A0,
        D_index=D0,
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
) -> None:
    """Update mineral recycling rates with strict asymptotic ceiling eta_max < 1.0."""
    factor = 1.0 - math.exp(-recycle_tech_rate * cum_rec_effort)
    for m in MINERAL_KEYS:
        val = eta0[m] + (eta_max[m] - eta0[m]) * factor
        cap = min(eta_max[m], 0.999)
        if val > cap:
            val = cap
        elif val < 0.0:
            val = 0.0
        eta[m] = val


def update_entropy(
    state: PlanetState,
    E_gross_total_EJ: float,
    virgin_mineral_extraction_Mt: Dict[str, float],
    dispersion_coeffs: Dict[str, float],
    T_preind_K: float,
) -> float:
    """Strictly non-decreasing Second Law entropy production."""
    T_surf_K = max(250.0, T_preind_K + state.delta_T_C)
    dS_heat = max(0.0, E_gross_total_EJ) / T_surf_K
    dS_disp = 0.0
    for m in MINERAL_KEYS:
        d = virgin_mineral_extraction_Mt[m]
        if d > 0.0:
            dS_disp += dispersion_coeffs[m] * d
    dS_total = dS_heat + dS_disp
    state.S_EJ_per_K += dS_total
    return dS_total


def update_climate(
    state: PlanetState,
    emissions_GtCO2: float,
    dac_GtCO2: float,
    ecs: float,
    t_next: int,
    gtco2_per_ppm: float,
) -> None:
    """Two-box carbon cycle + radiative forcing + energy-balance temperature response."""
    dC_emit = emissions_GtCO2 / gtco2_per_ppm
    # DAC and natural rewilding cannot push atmospheric CO2 below pre-industrial equilibrium (280 ppm)
    dC_dac = min(max(0.0, state.C_atm_ppm - 280.0), max(0.0, dac_GtCO2) / gtco2_per_ppm)

    # Revelle buffer slows ocean uptake as atmospheric carbon rises above pre-industrial
    excess_atm = max(0.0, state.C_atm_ppm - 280.0)
    revelle = 1.0 + 0.0022 * excess_atm
    tau_fast = 34.0 * revelle
    tau_slow = 260.0

    # Equilibrium split: ~22% long-tail airborne fraction + slow deep-ocean equilibration
    exchange_fast = (state.C_atm_ppm - state.C_slow_ppm) / tau_fast
    exchange_slow = (state.C_slow_ppm - (280.0 + 0.22 * (state.C_atm_ppm - 280.0))) / tau_slow

    next_c = state.C_atm_ppm + dC_emit - dC_dac - exchange_fast
    state.C_atm_ppm = max(275.0, next_c)
    state.C_slow_ppm = max(275.0, state.C_slow_ppm + 0.65 * exchange_fast - exchange_slow)

    # Non-CO2 GHG multiplier (CH4/N2O): Human stays at 1.15; AI transitions to 1.03 over 25 years
    if state.planet_type == "human":
        xi_nonco2 = 1.15
    else:
        frac_t = min(1.0, t_next / 25.0)
        xi_nonco2 = 1.15 - 0.12 * frac_t

    F_co2 = 5.35 * math.log(max(state.C_atm_ppm, 100.0) / 280.0) * xi_nonco2
    # Present-day aerosol cooling (~0.45 W/m2) masks part of committed CO2 forcing, decaying as fossil use declines
    F_aerosol = 0.45 * math.exp(-t_next / 85.0)
    F_waste = state.Q_waste_TW / 510.0  # Direct waste-heat forcing (W/m2)
    F_total = F_co2 + F_waste - F_aerosol - state.F_soot_W_m2

    # Nuclear winter / stratospheric soot decays with ~6-year e-folding time
    state.F_soot_W_m2 *= math.exp(-1.0 / 6.0)
    if state.F_soot_W_m2 < 1e-6:
        state.F_soot_W_m2 = 0.0

    T_eq = (ecs / 3.7) * F_total
    state.delta_T_C = max(-4.0, state.delta_T_C + (T_eq - state.delta_T_C) / 30.0)


def update_biosphere(
    state: PlanetState,
    W_bio: float,
    r: float = 0.026,
    gamma_T: float = 0.00042,
    gamma_Q: float = 0.000085,
    gamma_L: float = 0.011,
    extinction_thresh: float = 0.15,
    hysteresis_cap: float = 0.18,
) -> None:
    """Biosphere logistic growth with warming, waste heat, land-use, war loss, and hysteresis."""
    if state.B < extinction_thresh:
        state.hysteresis_locked = True
        if state.B_max > hysteresis_cap:
            state.B_max = hysteresis_cap

    growth = r * state.B * (1.0 - state.B / max(state.B_max, 1e-6))
    dmg_T = gamma_T * (state.delta_T_C ** 2)
    dmg_Q = gamma_Q * state.Q_waste_TW
    dmg_L = gamma_L * state.L_use
    # Scale external damage smoothly when B is already low so B stays continuous near 0
    b_scale = min(1.0, state.B / 0.15) if state.B < 0.15 else 1.0
    next_B = state.B + growth - (dmg_T + dmg_Q + dmg_L) * b_scale - W_bio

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


def compute_development_index(K: float, K0: float, E_net_TW: float, Q_waste_TW: float, B: float) -> float:
    k_term = max(0.0, K / max(K0, 1e-9))
    e_term = max(0.0, min(1.0, E_net_TW / max(Q_waste_TW, 1e-9)))
    b_term = max(0.0, B)
    return (k_term ** 0.40) * (e_term ** 0.30) * (b_term ** 0.30)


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
