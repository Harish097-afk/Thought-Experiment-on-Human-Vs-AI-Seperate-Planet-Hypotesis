"""Step 5: Open-System Dual-Earth 1,000-run LHS Monte Carlo Ensemble Runner (Pure Python 3.12).

Uses deterministic 10D Latin Hypercube Sampling (LHS_SEED = 20260402) identical across both planets,
logged seeds, ProcessPoolExecutor(max_workers=4), Wilson 95% CIs, Kaplan-Meier survivorship,
tech-unlock chronology, tipping points, and P10/P50/P90 quantile trajectories.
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
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent))

from agents_abm import SERIES_STRIDE, simulate_planet
from physics_open_sd import (
    MILESTONE_THRESHOLDS,
    PARAM_BOUNDS,
    PARAM_NAMES,
    load_baseline,
    unit_to_params,
    wilson_ci,
)

N_RUNS = 1000
N_YEARS = 1000
LHS_SEED = 20260402
HUMAN_SEED_BASE = 300000
AI_SEED_BASE = 400000

SERIES_KEYS: Tuple[str, ...] = (
    "P_pop_B", "N_mind_B", "copper_frac", "lithium_frac", "ree_frac",
    "aluminum_frac", "fossil_frac", "M_space_Mt", "M_unconv_Mt",
    "A", "K_terr", "K_orb", "Q_bio_TW", "Q_space_TW", "S_total_EJ_per_K",
    "delta_T", "CO2", "B", "D", "cum_wars", "kessler_level",
)

TIPPING_KEYS: Tuple[str, ...] = (
    "temp_2C", "temp_3C", "first_major_war", "first_escalation",
    "first_kessler", "biosphere_extinction", "cu_li_ree_below_20pct",
    "fossil_below_20pct", "collapse",
)

_G_BASELINE = None


def _init_worker(baseline: Dict) -> None:
    global _G_BASELINE
    _G_BASELINE = baseline


def generate_lhs(n: int, dim: int, seed: int) -> List[List[float]]:
    rng = random.Random(seed)
    cols: List[List[float]] = []
    for _ in range(dim):
        perm = list(range(n))
        rng.shuffle(perm)
        cols.append([(perm[i] + rng.random()) / float(n) for i in range(n)])
    return [[cols[d][i] for d in range(dim)] for i in range(n)]


def quantile(vals: List[float], q: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(len(s) - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def _run_chunk(args: Tuple[str, List[Tuple[int, List[float], int]]]) -> List[Tuple[int, Dict, Dict]]:
    planet_type, jobs = args
    bl = _G_BASELINE
    out = []
    for idx, u, seed in jobs:
        res = simulate_planet(planet_type, unit_to_params(u), bl, seed=seed, n_years=N_YEARS, record_series=True)
        out.append((idx, res["outcomes"], res["series"]))
    return out


def _ci_block(count: int, n: int) -> Dict:
    p, lo, hi = wilson_ci(count, n)
    return {"count": count, "n": n, "p_hat": round(p, 5), "ci_low": round(lo, 5), "ci_high": round(hi, 5)}


def _timing_block(hits: List[int], n: int) -> Dict:
    p, lo, hi = wilson_ci(len(hits), n)
    if not hits:
        return {
            "hit_count": 0,
            "hit_pct": 0.0,
            "ci_low_pct": 0.0,
            "ci_high_pct": round(hi * 100.0, 2),
            "median_yr": None,
            "q25_yr": None,
            "q75_yr": None,
            "min_yr": None,
            "max_yr": None,
        }
    return {
        "hit_count": len(hits),
        "hit_pct": round(p * 100.0, 2),
        "ci_low_pct": round(lo * 100.0, 2),
        "ci_high_pct": round(hi * 100.0, 2),
        "median_yr": round(quantile([float(x) for x in hits], 0.50), 1),
        "q25_yr": round(quantile([float(x) for x in hits], 0.25), 1),
        "q75_yr": round(quantile([float(x) for x in hits], 0.75), 1),
        "min_yr": min(hits),
        "max_yr": max(hits),
    }


def summarize_planet(planet_type: str, results: List[Tuple[int, Dict, Dict]]) -> Dict:
    results.sort(key=lambda x: x[0])
    n = len(results)
    outs = [r[1] for r in results]
    series_list = [r[2] for r in results]
    sample_years = series_list[0]["year"]
    n_pts = len(sample_years)

    # Audit verification
    bad = [o["audit_msg"] for o in outs if not o["audit_ok"]]
    if bad:
        raise RuntimeError(f"{planet_type} had {len(bad)} audit failures; first: {bad[0]}")

    # Kaplan-Meier civilizational survivorship curve S_civ(t) on sample_years
    collapse_yrs = [o["collapse_year"] for o in outs]
    surv_curve = []
    for yr in sample_years:
        alive = sum(1 for cy in collapse_yrs if cy is None or cy > yr)
        surv_curve.append(round(alive / float(n), 5))
    milestone_yrs = [0, 50, 100, 150, 200, 250, 300, 400, 500, 600, 750, 1000]
    surv_milestones = {
        str(yr): round(sum(1 for cy in collapse_yrs if cy is None or cy > yr) / float(n), 5)
        for yr in milestone_yrs
    }

    # Required Wilson 95% outcome probabilities
    probs = {
        "multiple_major_wars": _ci_block(sum(1 for o in outs if o["multiple_wars"]), n),
        "escalation": _ci_block(sum(1 for o in outs if o["escalation"]), n),
        "kessler_event": _ci_block(sum(1 for o in outs if o["kessler_hit"]), n),
        "civilizational_collapse": _ci_block(sum(1 for o in outs if o["collapsed"]), n),
        "biosphere_destruction": _ci_block(sum(1 for o in outs if o["biosphere_extinct"]), n),
        "sustainable_survival_1000yr": _ci_block(sum(1 for o in outs if o["sustainable_survival_1000yr"]), n),
        "voluntary_consolidation": _ci_block(sum(1 for o in outs if o["ever_consolidated"]), n),
    }

    # Tech milestone unlock chronology with 95% Wilson CIs & median/IQR
    milestones = {}
    for m_name, thr in MILESTONE_THRESHOLDS:
        hits = [int(o["milestone_years"][m_name]) for o in outs if o["milestone_years"][m_name] is not None]
        block = _timing_block(hits, n)
        block["threshold_A"] = thr
        milestones[m_name] = block

    # Tipping points
    tipping_points = {}
    for tk in TIPPING_KEYS:
        hits = [int(o["tipping_years"][tk]) for o in outs if o["tipping_years"][tk] is not None]
        tipping_points[tk] = _timing_block(hits, n)

    # Summary statistics
    wars = [float(o["wars_count"]) for o in outs]
    escs = [float(o["escalations_count"]) for o in outs]
    kess = [float(o["kessler_count"]) for o in outs]
    horizons = [float(o["survival_horizon"]) * N_YEARS for o in outs]

    # Peak population (or bodies) across the 1,000 years
    peak_pop_B = [max(s["P_pop_B"]) for s in series_list]
    peak_mind_B = [max(s["N_mind_B"]) for s in series_list]
    peak_dT = [max(s["delta_T"]) for s in series_list]

    summary_stats = {
        "wars_mean": round(statistics.fmean(wars), 3),
        "wars_median": round(quantile(wars, 0.50), 2),
        "wars_q25": round(quantile(wars, 0.25), 2),
        "wars_q75": round(quantile(wars, 0.75), 2),
        "escalations_mean": round(statistics.fmean(escs), 3),
        "escalations_median": round(quantile(escs, 0.50), 2),
        "kessler_mean": round(statistics.fmean(kess), 3),
        "survival_horizon_median_yr": round(quantile(horizons, 0.50), 1),
        "survival_horizon_q25_yr": round(quantile(horizons, 0.25), 1),
        "survival_horizon_q75_yr": round(quantile(horizons, 0.75), 1),
        "peak_P_pop_B_median": round(quantile(peak_pop_B, 0.50), 3),
        "peak_N_mind_B_median": round(quantile(peak_mind_B, 0.50), 3),
        "peak_dT_median": round(quantile(peak_dT, 0.50), 3),
        "final_P_pop_B_median": round(quantile([float(o["final_P_pop_B"]) for o in outs], 0.50), 3),
        "final_N_mind_B_median": round(quantile([float(o["final_N_mind_B"]) for o in outs], 0.50), 3),
        "final_K_terr_median": round(quantile([float(o["final_K_terr"]) for o in outs], 0.50), 3),
        "final_K_orb_median": round(quantile([float(o["final_K_orb"]) for o in outs], 0.50), 3),
        "final_A_median": round(quantile([float(o["final_A"]) for o in outs], 0.50), 3),
        "final_B_median": round(quantile([float(o["final_B"]) for o in outs], 0.50), 4),
        "final_D_median": round(quantile([float(o["final_D"]) for o in outs], 0.50), 4),
        "final_D_p90": round(quantile([float(o["final_D"]) for o in outs], 0.90), 4),
        "final_dT_median": round(quantile([float(o["final_dT"]) for o in outs], 0.50), 3),
        "final_S_median": round(quantile([float(o["final_S"]) for o in outs], 0.50), 1),
        "final_Q_bio_TW_median": round(quantile([float(o["final_Q_bio_TW"]) for o in outs], 0.50), 3),
        "final_Q_space_TW_median": round(quantile([float(o["final_Q_space_TW"]) for o in outs], 0.50), 3),
        "final_M_space_Mt_median": round(quantile([float(o["final_M_space_Mt"]) for o in outs], 0.50), 2),
        "survivorship_yr_100": surv_milestones["100"],
        "survivorship_yr_250": surv_milestones["250"],
        "survivorship_yr_500": surv_milestones["500"],
        "survivorship_yr_1000": surv_milestones["1000"],
    }

    # Quantile series (P10, P50, P90)
    series_quantiles: Dict[str, Dict[str, List[float]]] = {}
    for sk in SERIES_KEYS:
        p10, p50, p90 = [], [], []
        for i in range(n_pts):
            col = [float(s[sk][i]) for s in series_list]
            p10.append(round(quantile(col, 0.10), 5))
            p50.append(round(quantile(col, 0.50), 5))
            p90.append(round(quantile(col, 0.90), 5))
        series_quantiles[sk] = {"p10": p10, "p50": p50, "p90": p90}

    return {
        "planet_type": planet_type,
        "n_runs": n,
        "sample_years": sample_years,
        "survivorship_curve": surv_curve,
        "survivorship_full_milestones": surv_milestones,
        "probabilities_wilson95": probs,
        "tech_milestones": milestones,
        "tipping_points": tipping_points,
        "summary_stats": summary_stats,
        "series_quantiles": series_quantiles,
    }


def main() -> None:
    base_dir = Path(__file__).parent
    res_dir = base_dir / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    bl = load_baseline(base_dir / "baseline_data.json")

    n_workers = min(4, os.cpu_count() or 1)
    dim = len(PARAM_NAMES)
    lhs_u = generate_lhs(N_RUNS, dim, LHS_SEED)

    seed_manifest = {
        "lhs_seed": LHS_SEED,
        "n_runs_per_planet": N_RUNS,
        "n_years": N_YEARS,
        "series_stride": SERIES_STRIDE,
        "human_seed_base": HUMAN_SEED_BASE,
        "ai_seed_base": AI_SEED_BASE,
        "param_names": list(PARAM_NAMES),
        "param_bounds": {k: list(v) for k, v in PARAM_BOUNDS.items()},
        "n_workers": n_workers,
        "milestone_thresholds": {k: v for k, v in MILESTONE_THRESHOLDS},
        "sample_lhs_first_3": [[round(x, 6) for x in lhs_u[i]] for i in range(3)],
    }
    (res_dir / "seed_manifest.json").write_text(json.dumps(seed_manifest, indent=2) + "\n", encoding="utf-8")

    t0 = time.perf_counter()
    print(f"[START] Open-System Dual-Earth LHS Monte Carlo: N={N_RUNS}/planet, {N_YEARS} yr, {n_workers} workers")

    def run_planet_ensemble(planet_type: str, seed_base: int) -> Dict:
        tp0 = time.perf_counter()
        chunk_size = 25
        chunks = []
        for start in range(0, N_RUNS, chunk_size):
            end = min(N_RUNS, start + chunk_size)
            jobs = [(i, lhs_u[i], seed_base + i) for i in range(start, end)]
            chunks.append((planet_type, jobs))
        collected: List[Tuple[int, Dict, Dict]] = []
        with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker, initargs=(bl,)) as ex:
            for chunk_out in ex.map(_run_chunk, chunks):
                collected.extend(chunk_out)
        dt_p = time.perf_counter() - tp0
        print(f"  [DONE] Planet({planet_type.upper()}): {N_RUNS} runs in {dt_p:.1f}s")
        return summarize_planet(planet_type, collected)

    human_sum = run_planet_ensemble("human", HUMAN_SEED_BASE)
    ai_sum = run_planet_ensemble("ai", AI_SEED_BASE)
    total_s = time.perf_counter() - t0

    meta = {
        "title": "1,000-Year Open-System Dual-Earth Simulation: Planet(Human) vs. Planet(AI)",
        "n_runs_per_planet": N_RUNS,
        "n_years": N_YEARS,
        "lhs_seed": LHS_SEED,
        "baseline_year": 2026,
        "series_stride": SERIES_STRIDE,
        "runtime_seconds": round(total_s, 2),
        "milestone_thresholds": {k: v for k, v in MILESTONE_THRESHOLDS},
    }

    mc_summary = {"metadata": meta, "human": human_sum, "ai": ai_sum}
    (res_dir / "mc_summary.json").write_text(json.dumps(mc_summary, indent=2) + "\n", encoding="utf-8")
    (res_dir / "dashboard_data.json").write_text(json.dumps(mc_summary) + "\n", encoding="utf-8")

    print(f"[SAVED] mc_summary.json & dashboard_data.json | Total runtime: {total_s:.1f}s")
    for label, s in (("HUMAN", human_sum), ("AI", ai_sum)):
        p = s["probabilities_wilson95"]
        st = s["summary_stats"]
        print(
            f"  {label}: SustSurv={p['sustainable_survival_1000yr']['p_hat']*100:.1f}% "
            f"| Collapse={p['civilizational_collapse']['p_hat']*100:.1f}% "
            f"| BioExt={p['biosphere_destruction']['p_hat']*100:.1f}% "
            f"| Esc={p['escalation']['p_hat']*100:.1f}% "
            f"| Kessler={p['kessler_event']['p_hat']*100:.1f}% "
            f"| MedA={st['final_A_median']:.2f} | MedB={st['final_B_median']:.3f} | MedD={st['final_D_median']:.3f}"
        )


if __name__ == "__main__":
    main()
