"""Step 4: Physics & Numerical Audit Tests + 50-Run Calibration Sanity Check.

Run this BEFORE the full 1,000-run Monte Carlo batch.
"""

from __future__ import annotations

import math
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from agents_abm import simulate_planet
from physics_sd import (
    MINERAL_KEYS,
    PARAM_NAMES,
    load_baseline,
    unit_to_params,
    wilson_ci,
)


def check_finite(val, label: str) -> None:
    if not isinstance(val, (int, float)) or not math.isfinite(val):
        raise AssertionError(f"Non-finite value detected at {label}: {val}")


def generate_lhs(n_samples: int, dim: int, seed: int) -> list[list[float]]:
    rng = random.Random(seed)
    cols = []
    for _ in range(dim):
        perm = list(range(n_samples))
        rng.shuffle(perm)
        cols.append([(perm[i] + rng.random()) / n_samples for i in range(n_samples)])
    return [[cols[d][i] for d in range(dim)] for i in range(n_samples)]


def audit_baseline_shares(baseline: dict) -> None:
    rb = baseline["regional_blocs"]
    M = rb["count"]
    assert M == 12, f"Expected 12 blocs, got {M}"
    for key, val in rb.items():
        if key.endswith("_share"):
            s = sum(val)
            assert abs(s - 1.0) < 1e-9, f"Share vector {key} sums to {s}, expected 1.0"
            assert len(val) == M, f"Share vector {key} length {len(val)} != {M}"
    print("[PASS] Baseline 12-bloc share vectors all sum to 1.000000000")


def audit_wilson_ci() -> None:
    p0, lo0, hi0 = wilson_ci(0, 1000)
    assert p0 == 0.0 and lo0 == 0.0 and 0.003 < hi0 < 0.005, (p0, lo0, hi0)
    p5, lo5, hi5 = wilson_ci(500, 1000)
    assert abs(p5 - 0.5) < 1e-12 and 0.468 < lo5 < 0.471 and 0.529 < hi5 < 0.532, (p5, lo5, hi5)
    p1, lo1, hi1 = wilson_ci(1000, 1000)
    assert p1 == 1.0 and 0.995 < lo1 < 0.997 and hi1 == 1.0, (p1, lo1, hi1)
    print("[PASS] Wilson Score 95% CI analytical benchmarks verified")


def run_smoke_audit(baseline: dict) -> None:
    lhs = generate_lhs(10, len(PARAM_NAMES), seed=4242)
    t0 = time.perf_counter()
    for i, u in enumerate(lhs):
        params = unit_to_params(u)
        res_h = simulate_planet("human", params, baseline, seed=1000 + i, record_series=True)
        res_a = simulate_planet("ai", params, baseline, seed=2000 + i, record_series=True)

        # 1. Identical Year-0 initialization
        snap_h = res_h["init_snapshot"]
        snap_a = res_a["init_snapshot"]
        for k in ("R0", "E_ren_EJ", "C_atm_ppm", "delta_T_C", "B", "P", "K", "A", "S_EJ_per_K", "Q_waste_TW", "L_use", "bloc_K", "bloc_P"):
            assert snap_h[k] == snap_a[k], f"Year-0 mismatch on {k}: {snap_h[k]} vs {snap_a[k]}"

        # 2. Check all physics & numerical invariants every single tick
        for res in (res_h, res_a):
            ptype = res["planet_type"]
            ts = res["series"]
            n_pts = len(ts["year"])
            assert n_pts == 1001, f"Expected 1001 ticks, got {n_pts}"

            min_b_seen = ts["B"][0]
            for t in range(n_pts):
                for sname, arr in ts.items():
                    check_finite(arr[t], f"{ptype} run {i} t={t} {sname}")

                # Non-negative stocks
                for sk in ("fossil_frac", "copper_frac", "lithium_frac", "ree_frac", "uranium_frac", "phosphorus_frac", "silicon_frac", "iron_frac"):
                    assert ts[sk][t] >= -1e-12, f"{ptype} {sk} negative at t={t}: {ts[sk][t]}"

                # Recycling strictly < 1
                for m in ("copper", "lithium", "ree"):
                    ek = f"eta_{m}"
                    assert 0.0 <= ts[ek][t] < 1.0, f"{ptype} {ek} out of [0,1) at t={t}: {ts[ek][t]}"

                # Strictly non-decreasing entropy
                if t > 0:
                    assert ts["S_EJ_per_K"][t] >= ts["S_EJ_per_K"][t - 1] - 1e-12, (
                        f"{ptype} entropy decreased at t={t}: {ts['S_EJ_per_K'][t]} < {ts['S_EJ_per_K'][t-1]}"
                    )

                # Biosphere bounds & mass-extinction hysteresis lock
                bt = ts["B"][t]
                bmax = ts["B_max"][t]
                assert 0.0 <= bt <= 1.0, f"{ptype} B out of [0,1]: {bt}"
                if min_b_seen < 0.15:
                    assert bmax <= 0.18 + 1e-9, f"{ptype} hysteresis failed at t={t}: B_max={bmax}"
                    assert bt <= 0.18 + 1e-9, f"{ptype} B exceeded hysteresis ceiling at t={t}: B={bt}"
                if bt < min_b_seen:
                    min_b_seen = bt

            # Outcome finiteness
            for ok, ov in res["outcomes"].items():
                if isinstance(ov, (int, float)):
                    check_finite(ov, f"{ptype} run {i} outcome {ok}")

    dt = time.perf_counter() - t0
    print(f"[PASS] 10-iteration dual-planet smoke test (20 runs x 1,000 ticks) passed in {dt:.2f}s")
    print(f"       Estimated 2,000-run MC runtime (4 cores): ~{(dt * 100 / 4):.1f}s")


def run_calibration_check(baseline: dict, n: int = 50) -> None:
    lhs = generate_lhs(n, len(PARAM_NAMES), seed=9999)
    t0 = time.perf_counter()
    for ptype in ("human", "ai"):
        runs = [
            simulate_planet(ptype, unit_to_params(u), baseline, seed=(30000 if ptype == "human" else 40000) + i, record_series=False)
            for i, u in enumerate(lhs)
        ]
        outs = [r["outcomes"] for r in runs]
        surv = sum(1 for o in outs if not o["collapsed"]) / n
        sust = sum(1 for o in outs if o["sustainable_survival"]) / n
        mw = sum(1 for o in outs if o["multiple_wars"]) / n
        esc = sum(1 for o in outs if o["escalated"]) / n
        bio_ext = sum(1 for o in outs if o["biosphere_destroyed"]) / n
        med_wars = statistics.median(o["total_wars"] for o in outs)
        med_d = statistics.median(o["final_D"] for o in outs)
        med_b = statistics.median(o["final_B"] for o in outs)
        med_t = statistics.median(o["final_delta_T"] for o in outs)
        med_a = statistics.median(o["final_A"] for o in outs)
        med_k = statistics.median(o["final_K"] for o in outs)
        med_p = statistics.median(o["final_P"] for o in outs) / 1e9
        med_q = statistics.median(o["final_Q_TW"] for o in outs)
        med_s = statistics.median(o["final_S"] for o in outs)
        med_hor = statistics.median(o["survival_horizon"] for o in outs)
        print(f"\n--- Calibration Check ({n} runs): Planet({ptype.upper()}) ---")
        print(f"  Survival (Tc>1000): {surv*100:5.1f}% | Sustainable Survival: {sust*100:5.1f}% | Collapse: {(1-surv)*100:5.1f}%")
        print(f"  Bio Destroyed (<0.15): {bio_ext*100:5.1f}% | Mult Wars (>=2): {mw*100:5.1f}% (med={med_wars:.1f}) | Escalation: {esc*100:5.1f}%")
        print(f"  Med horizon: {med_hor*1000:6.1f} yr | Final D: {med_d:.3f} | B: {med_b:.3f} | dT: {med_t:.2f} C")
        print(f"  Final K: {med_k:.3f} | P: {med_p:.2f}B | A: {med_a:.2f} | Q_waste: {med_q:.1f} TW | S: {med_s:.1f} EJ/K")
        # Tipping points summary
        for tp in ("fossil_below_20pct", "cu_li_ree_below_20pct", "temp_2C", "temp_3C", "biosphere_extinction", "collapse"):
            vals = [r["tipping_points"][tp] for r in runs if r["tipping_points"][tp] is not None]
            if vals:
                print(f"  Tipping {tp:22s}: hit {len(vals):2d}/{n} ({len(vals)/n*100:5.1f}%), median yr {statistics.median(vals):.0f}")
            else:
                print(f"  Tipping {tp:22s}: hit  0/{n} (  0.0%)")
    print(f"\n[DONE] Calibration check finished in {time.perf_counter() - t0:.2f}s")


if __name__ == "__main__":
    bl = load_baseline()
    audit_baseline_shares(bl)
    audit_wilson_ci()
    run_smoke_audit(bl)
    run_calibration_check(bl, n=50)
    print("\nALL AUDIT CHECKS PASSED")
