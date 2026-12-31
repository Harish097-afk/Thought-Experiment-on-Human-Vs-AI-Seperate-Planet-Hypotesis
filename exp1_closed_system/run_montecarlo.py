"""Step 5: 1,000-Run Monte Carlo Ensemble with Latin Hypercube Sampling (LHS).

Runs N = 1,000 independent simulations per planet (Planet(Human) and Planet(AI))
with deterministic logged seeds and computes Kaplan-Meier survivorship curves,
time-series quantiles (P10/P25/P50/P75/P90), Wilson 95% CIs, and tipping-point statistics.
"""

from __future__ import annotations

import json
import math
import os
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).parent))

from agents_abm import simulate_planet
from physics_sd import PARAM_NAMES, load_baseline, unit_to_params, wilson_ci

N_RUNS = 1000
N_YEARS = 1000
LHS_SEED = 20260401
HUMAN_SEED_BASE = 100000
AI_SEED_BASE = 200000
SAMPLE_STEP = 5  # 201 points (0, 5, ..., 1000) for compact plots; survivorship uses all 1001 ticks

TRACKED_SERIES = (
    "K",
    "P",
    "A",
    "B",
    "D",
    "delta_T",
    "CO2",
    "Q_waste_TW",
    "E_net_TW",
    "E_ren_EJ",
    "S_EJ_per_K",
    "L_use",
    "cum_wars",
    "fossil_frac",
    "copper_frac",
    "lithium_frac",
    "ree_frac",
    "uranium_frac",
    "phosphorus_frac",
    "silicon_frac",
    "iron_frac",
    "eta_copper",
    "eta_lithium",
    "eta_ree",
    "mean_sigma",
)

TIPPING_KEYS = (
    "fossil_below_20pct",
    "cu_li_ree_below_20pct",
    "temp_2C",
    "temp_3C",
    "biosphere_extinction",
    "first_major_war",
    "first_escalation",
    "collapse",
)

_G_BASELINE = None


def _init_worker(baseline: Dict) -> None:
    global _G_BASELINE
    _G_BASELINE = baseline


def _run_chunk(args: Tuple[str, List[Tuple[int, List[float], int]]]) -> List[Dict]:
    planet_type, jobs = args
    bl = _G_BASELINE
    out = []
    idx_list = list(range(0, N_YEARS + 1, SAMPLE_STEP))
    for j, u, seed in jobs:
        params = unit_to_params(u)
        res = simulate_planet(planet_type, params, bl, seed=seed, n_years=N_YEARS, record_series=True)
        ts_full = res["series"]
        ts_sub = {k: [ts_full[k][t] for t in idx_list] for k in TRACKED_SERIES}
        out.append({
            "j": j,
            "seed": seed,
            "outcomes": res["outcomes"],
            "tipping_points": res["tipping_points"],
            "ts_sub": ts_sub,
        })
    return out


def generate_lhs(n_samples: int, dim: int, seed: int) -> List[List[float]]:
    rng = random.Random(seed)
    cols = []
    for _ in range(dim):
        perm = list(range(n_samples))
        rng.shuffle(perm)
        cols.append([(perm[i] + rng.random()) / n_samples for i in range(n_samples)])
    return [[cols[d][i] for d in range(dim)] for i in range(n_samples)]


def _quantile_sorted(vals: List[float], q: float) -> float:
    n = len(vals)
    if n == 0:
        return 0.0
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def _round_sig(x: float, sig: int = 4) -> float:
    if not math.isfinite(x):
        return 0.0
    if x == 0.0:
        return 0.0
    return round(x, max(0, sig - 1 - int(math.floor(math.log10(abs(x))))))


def summarize_planet(planet_type: str, results: List[Dict]) -> Dict:
    n = len(results)
    outs = [r["outcomes"] for r in results]
    sample_years = list(range(0, N_YEARS + 1, SAMPLE_STEP))

    # 1. Kaplan-Meier Survivorship S_civ(t) = (1/N) * sum I(T_c,j > t)
    collapse_years = [
        o["collapse_year"] if o["collapse_year"] is not None else (N_YEARS + 1)
        for o in outs
    ]
    surv_full = [0.0] * (N_YEARS + 1)
    for t in range(N_YEARS + 1):
        surv_full[t] = sum(1 for tc in collapse_years if tc > t) / float(n)
    surv_sub = [_round_sig(surv_full[t], 4) for t in sample_years]

    # 2. Time-series quantiles (P10, P25, P50, P75, P90)
    ts_quantiles: Dict[str, Dict[str, List[float]]] = {}
    n_pts = len(sample_years)
    for key in TRACKED_SERIES:
        p10, p25, p50, p75, p90 = [], [], [], [], []
        for idx in range(n_pts):
            col = sorted(float(r["ts_sub"][key][idx]) for r in results)
            # Zero NaN/Inf check
            if not math.isfinite(col[0]) or not math.isfinite(col[-1]):
                raise RuntimeError(f"Non-finite value in {planet_type} {key} at idx={idx}")
            scale = 1e-9 if key == "P" else 1.0  # store population in billions for readable plots
            p10.append(_round_sig(_quantile_sorted(col, 0.10) * scale, 4))
            p25.append(_round_sig(_quantile_sorted(col, 0.25) * scale, 4))
            p50.append(_round_sig(_quantile_sorted(col, 0.50) * scale, 4))
            p75.append(_round_sig(_quantile_sorted(col, 0.75) * scale, 4))
            p90.append(_round_sig(_quantile_sorted(col, 0.90) * scale, 4))
        ts_quantiles[key] = {"p10": p10, "p25": p25, "p50": p50, "p75": p75, "p90": p90}

    # 3. Required outcome probabilities + 95% Wilson Score CIs
    def _prob_block(count: int) -> Dict:
        p, lo, hi = wilson_ci(count, n, z=1.96)
        return {
            "count": count,
            "n": n,
            "p_hat": round(p, 5),
            "ci_low": round(lo, 5),
            "ci_high": round(hi, 5),
        }

    wars_list = sorted(float(o["total_wars"]) for o in outs)
    esc_list = sorted(float(o["total_escalations"]) for o in outs)
    hor_list = sorted(float(o["survival_horizon"]) * N_YEARS for o in outs)
    d_final = sorted(float(o["final_D"]) for o in outs)
    b_final = sorted(float(o["final_B"]) for o in outs)
    t_final = sorted(float(o["final_delta_T"]) for o in outs)
    a_final = sorted(float(o["final_A"]) for o in outs)
    s_final = sorted(float(o["final_S"]) for o in outs)
    q_final = sorted(float(o["final_Q_TW"]) for o in outs)

    probs = {
        "multiple_major_wars": _prob_block(sum(1 for o in outs if o["multiple_wars"])),
        "escalation": _prob_block(sum(1 for o in outs if o["escalated"])),
        "civilizational_collapse": _prob_block(sum(1 for o in outs if o["collapsed"])),
        "biosphere_destruction": _prob_block(sum(1 for o in outs if o["biosphere_destroyed"])),
        "sustainable_survival_1000yr": _prob_block(sum(1 for o in outs if o["sustainable_survival"])),
    }

    summary_stats = {
        "wars_mean": round(statistics.mean(wars_list), 3),
        "wars_median": round(_quantile_sorted(wars_list, 0.50), 2),
        "wars_q25": round(_quantile_sorted(wars_list, 0.25), 2),
        "wars_q75": round(_quantile_sorted(wars_list, 0.75), 2),
        "escalations_mean": round(statistics.mean(esc_list), 3),
        "escalations_median": round(_quantile_sorted(esc_list, 0.50), 2),
        "survival_horizon_median_yr": round(_quantile_sorted(hor_list, 0.50), 1),
        "survival_horizon_q25_yr": round(_quantile_sorted(hor_list, 0.25), 1),
        "survival_horizon_q75_yr": round(_quantile_sorted(hor_list, 0.75), 1),
        "final_D_median": _round_sig(_quantile_sorted(d_final, 0.50), 4),
        "final_D_p90": _round_sig(_quantile_sorted(d_final, 0.90), 4),
        "final_B_median": _round_sig(_quantile_sorted(b_final, 0.50), 4),
        "final_dT_median": _round_sig(_quantile_sorted(t_final, 0.50), 4),
        "final_A_median": _round_sig(_quantile_sorted(a_final, 0.50), 4),
        "final_S_median": _round_sig(_quantile_sorted(s_final, 0.50), 4),
        "final_Q_TW_median": _round_sig(_quantile_sorted(q_final, 0.50), 4),
        "survivorship_yr_100": round(surv_full[100], 4),
        "survivorship_yr_250": round(surv_full[250], 4),
        "survivorship_yr_500": round(surv_full[500], 4),
        "survivorship_yr_1000": round(surv_full[1000], 4),
    }

    # 4. Tipping-point year distributions (among runs that hit the tipping point)
    tipping: Dict[str, Dict] = {}
    for tk in TIPPING_KEYS:
        vals = sorted(float(r["tipping_points"][tk]) for r in results if r["tipping_points"][tk] is not None)
        cnt = len(vals)
        p_hit, lo_hit, hi_hit = wilson_ci(cnt, n)
        if cnt > 0:
            tipping[tk] = {
                "hit_count": cnt,
                "hit_pct": round(p_hit * 100.0, 2),
                "ci_low_pct": round(lo_hit * 100.0, 2),
                "ci_high_pct": round(hi_hit * 100.0, 2),
                "median_yr": round(_quantile_sorted(vals, 0.50), 1),
                "q25_yr": round(_quantile_sorted(vals, 0.25), 1),
                "q75_yr": round(_quantile_sorted(vals, 0.75), 1),
                "min_yr": int(vals[0]),
                "max_yr": int(vals[-1]),
            }
        else:
            tipping[tk] = {
                "hit_count": 0,
                "hit_pct": 0.0,
                "ci_low_pct": 0.0,
                "ci_high_pct": round(hi_hit * 100.0, 2),
                "median_yr": None,
                "q25_yr": None,
                "q75_yr": None,
                "min_yr": None,
                "max_yr": None,
            }

    return {
        "planet_type": planet_type,
        "n_runs": n,
        "sample_years": sample_years,
        "survivorship_curve": surv_sub,
        "survivorship_full_milestones": {
            str(t): round(surv_full[t], 4)
            for t in (0, 50, 100, 150, 200, 250, 300, 400, 500, 600, 750, 1000)
        },
        "probabilities_wilson95": probs,
        "summary_stats": summary_stats,
        "tipping_points": tipping,
        "series_quantiles": ts_quantiles,
    }


def main() -> None:
    t0 = time.perf_counter()
    base_dir = Path(__file__).parent
    res_dir = base_dir / "results"
    res_dir.mkdir(parents=True, exist_ok=True)

    baseline = load_baseline(base_dir / "baseline_data.json")
    lhs_u = generate_lhs(N_RUNS, len(PARAM_NAMES), seed=LHS_SEED)

    # Save deterministic seed manifest
    manifest = {
        "lhs_seed": LHS_SEED,
        "n_runs_per_planet": N_RUNS,
        "n_years": N_YEARS,
        "param_names": list(PARAM_NAMES),
        "human_seed_base": HUMAN_SEED_BASE,
        "ai_seed_base": AI_SEED_BASE,
        "sample_params_first5": [
            {PARAM_NAMES[d]: round(lhs_u[i][d], 6) for d in range(len(PARAM_NAMES))}
            for i in range(5)
        ],
    }
    with open(res_dir / "seed_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    workers = min(4, os.cpu_count() or 2)
    chunk_size = 50
    all_summaries: Dict[str, Dict] = {}

    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(baseline,)) as pool:
        for ptype, seed_base in (("human", HUMAN_SEED_BASE), ("ai", AI_SEED_BASE)):
            tp0 = time.perf_counter()
            jobs = [(j, lhs_u[j], seed_base + j) for j in range(N_RUNS)]
            chunks = [(ptype, jobs[i : i + chunk_size]) for i in range(0, N_RUNS, chunk_size)]
            results: List[Dict] = []
            for ch_out in pool.map(_run_chunk, chunks):
                results.extend(ch_out)
            results.sort(key=lambda r: r["j"])
            all_summaries[ptype] = summarize_planet(ptype, results)
            dt_p = time.perf_counter() - tp0
            ps = all_summaries[ptype]["probabilities_wilson95"]
            ss = all_summaries[ptype]["summary_stats"]
            print(
                f"[DONE] Planet({ptype.upper()}) N={N_RUNS} in {dt_p:.1f}s | "
                f"Collapse={ps['civilizational_collapse']['p_hat']*100:.1f}% | "
                f"BioDestr={ps['biosphere_destruction']['p_hat']*100:.1f}% | "
                f"MultWars={ps['multiple_major_wars']['p_hat']*100:.1f}% (med {ss['wars_median']}) | "
                f"Esc={ps['escalation']['p_hat']*100:.1f}% | "
                f"MedHorizon={ss['survival_horizon_median_yr']:.1f} yr"
            )

    mc_summary = {
        "metadata": {
            "n_runs_per_planet": N_RUNS,
            "n_years": N_YEARS,
            "lhs_seed": LHS_SEED,
            "baseline_year": baseline["metadata"]["baseline_year"],
            "runtime_seconds": round(time.perf_counter() - t0, 2),
        },
        "human": all_summaries["human"],
        "ai": all_summaries["ai"],
    }

    with open(res_dir / "mc_summary.json", "w", encoding="utf-8") as f:
        json.dump(mc_summary, f, indent=2)

    # Compact dashboard_data.json (Sobol will be merged in Step 6)
    with open(res_dir / "dashboard_data.json", "w", encoding="utf-8") as f:
        json.dump(mc_summary, f, separators=(",", ":"))

    print(f"[SAVED] mc_summary.json & dashboard_data.json in {time.perf_counter() - t0:.1f}s total")


if __name__ == "__main__":
    main()
