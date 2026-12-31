"""Step 4: Physics, open-system invariant audit suite, and 50-run calibration check."""

from __future__ import annotations

import math
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from agents_abm import simulate_planet
from physics_open_sd import (
    ALL_STOCK_KEYS,
    MILESTONE_THRESHOLDS,
    MINERAL_KEYS,
    PARAM_NAMES,
    load_baseline,
    unit_to_params,
    wilson_ci,
)


def check_baseline(bl: dict) -> None:
    rb = bl["regional_blocs"]
    assert rb["count"] == 12
    assert len(rb["names"]) == 12
    assert len(rb["nuclear_armed"]) == 12
    for k, v in rb.items():
        if k.endswith("_share"):
            assert len(v) == 12, f"{k} length {len(v)} != 12"
            s = sum(v)
            assert abs(s - 1.0) <= 1e-6, f"{k} sums to {s}"
            assert all(x >= 0.0 for x in v), f"{k} has negative entry"
    assert "aluminum" in bl["minerals"]
    assert "aluminum_share" in rb
    assert "demographics" in bl
    assert "offworld_and_unconventional" in bl
    print("[PASS] Baseline 12-bloc shares (incl. aluminum_share), demographics, and off-world sections verified.")


def check_wilson() -> None:
    p, lo, hi = wilson_ci(0, 1000)
    assert p == 0.0 and lo == 0.0 and 0.003 < hi < 0.0045, (p, lo, hi)
    p, lo, hi = wilson_ci(1000, 1000)
    assert p == 1.0 and 0.995 < lo < 0.997 and hi == 1.0, (p, lo, hi)
    p, lo, hi = wilson_ci(500, 1000)
    assert abs(p - 0.5) < 1e-9 and 0.468 < lo < 0.470 and 0.530 < hi < 0.532, (p, lo, hi)
    print("[PASS] Wilson Score 95% CI analytical benchmarks verified.")


def check_smoke_10(bl: dict) -> None:
    t0 = time.perf_counter()
    rng = random.Random(20261231)
    any_consolidated = False

    for i in range(10):
        u = [rng.random() for _ in PARAM_NAMES]
        params = unit_to_params(u)
        rh = simulate_planet("human", params, bl, seed=9000 + i, n_years=1000, record_series=True)
        ra = simulate_planet("ai", params, bl, seed=9500 + i, n_years=1000, record_series=True)

        # Identical Year-0 initialization check
        ih, ia = rh["init_snapshot"], ra["init_snapshot"]
        for key in ("R0", "U_unconv", "U_space"):
            for k in ih[key]:
                assert abs(ih[key][k] - ia[key][k]) < 1e-9, f"Year-0 mismatch {key}.{k}"
        for key in ("E_ren_EJ", "C_atm_ppm", "delta_T_C", "B", "P_total", "K_terr", "K_orb", "A", "S_total_EJ_per_K", "Q_waste_TW", "L_use", "D_index"):
            assert abs(ih[key] - ia[key]) < 1e-9, f"Year-0 mismatch {key}: {ih[key]} vs {ia[key]}"

        for res in (rh, ra):
            o = res["outcomes"]
            assert o["audit_ok"], f"{res['planet_type']} run {i} audit failed: {o['audit_msg']}"
            s = res["series"]
            # Check entropy strictly non-decreasing & finite
            S_arr = s["S_total_EJ_per_K"]
            for idx in range(1, len(S_arr)):
                assert S_arr[idx] + 1e-9 >= S_arr[idx - 1], f"Entropy decreased: {S_arr[idx-1]} -> {S_arr[idx]}"
            for k, arr in s.items():
                if k == "year":
                    continue
                for v in arr:
                    assert math.isfinite(v), f"Non-finite in {k}: {v}"
            # Check bounds
            for v in s["B"]:
                assert 0.0 <= v <= 1.0 + 1e-9, f"B out of bounds: {v}"
            for v in s["M_space_Mt"]:
                assert v >= 0.0, f"Negative M_space: {v}"
            for v in s["P_pop_B"]:
                assert v >= 0.0, f"Negative P_pop_B: {v}"
            for v in s["N_mind_B"]:
                assert v >= 0.0, f"Negative N_mind_B: {v}"
            # Check resource non-negativity
            for mk in ("copper_frac", "lithium_frac", "ree_frac", "aluminum_frac", "fossil_frac"):
                assert all(v >= -1e-9 for v in s[mk]), f"Negative stock fraction in {mk}"

        if ra["outcomes"]["ever_consolidated"]:
            any_consolidated = True

    dt = time.perf_counter() - t0
    print(
        f"[PASS] 10-iteration dual-planet smoke test (20 runs x 1,000 ticks) passed in {dt:.2f}s "
        f"({dt / 20.0:.3f}s/run). AI voluntary consolidation observed: {any_consolidated}."
    )


def calibration_50(bl: dict) -> None:
    t0 = time.perf_counter()
    rng = random.Random(424242)
    n = 50
    for pt in ("human", "ai"):
        runs = []
        for i in range(n):
            u = [rng.random() for _ in PARAM_NAMES]
            params = unit_to_params(u)
            runs.append(simulate_planet(pt, params, bl, seed=10000 + (0 if pt == "human" else 5000) + i, n_years=1000, record_series=True))

        surv = sum(1 for r in runs if not r["outcomes"]["collapsed"]) / n * 100
        sust = sum(1 for r in runs if r["outcomes"]["sustainable_survival_1000yr"]) / n * 100
        ext = sum(1 for r in runs if r["outcomes"]["biosphere_extinct"]) / n * 100
        esc = sum(1 for r in runs if r["outcomes"]["escalation"]) / n * 100
        kes = sum(1 for r in runs if r["outcomes"]["kessler_hit"]) / n * 100
        wars = statistics.median(r["outcomes"]["wars_count"] for r in runs)
        med_P100 = statistics.median(r["series"]["P_pop_B"][20] for r in runs)   # idx 20 = yr 100
        med_P500 = statistics.median(r["series"]["P_pop_B"][100] for r in runs)  # idx 100 = yr 500
        med_P1000 = statistics.median(r["outcomes"]["final_P_pop_B"] for r in runs)
        med_N1000 = statistics.median(r["outcomes"]["final_N_mind_B"] for r in runs)
        med_A1000 = statistics.median(r["outcomes"]["final_A"] for r in runs)
        med_B1000 = statistics.median(r["outcomes"]["final_B"] for r in runs)
        med_D1000 = statistics.median(r["outcomes"]["final_D"] for r in runs)
        med_dT1000 = statistics.median(r["outcomes"]["final_dT"] for r in runs)
        med_Ms = statistics.median(r["outcomes"]["final_M_space_Mt"] for r in runs)
        med_Korb = statistics.median(r["outcomes"]["final_K_orb"] for r in runs)
        cons = sum(1 for r in runs if r["outcomes"]["ever_consolidated"]) / n * 100
        print(f"\n--- 50-run Calibration: Planet({pt.upper()}) ---")
        print(f"  Surv(1000): {surv:.1f}% | SustSurv: {sust:.1f}% | BioExt: {ext:.1f}% | Esc: {esc:.1f}% | Kessler: {kes:.1f}% | MedWars: {wars:.0f}")
        print(f"  Med P/Body(100/500/1000): {med_P100:.2f} / {med_P500:.2f} / {med_P1000:.2f} B | Med N_mind(1000): {med_N1000:.2f} B | Consol%: {cons:.1f}%")
        print(f"  Med A(1000): {med_A1000:.2f} | B(1000): {med_B1000:.3f} | D(1000): {med_D1000:.3f} | dT(1000): {med_dT1000:.2f} C | K_orb: {med_Korb:.2f} | M_space: {med_Ms:.1f} Mt/yr")
        m_line = []
        for m_name, _thr in MILESTONE_THRESHOLDS:
            hits = [r["outcomes"]["milestone_years"][m_name] for r in runs if r["outcomes"]["milestone_years"][m_name] is not None]
            pct = len(hits) / n * 100
            med = f"Yr {statistics.median(hits):.0f}" if hits else "—"
            m_line.append(f"{m_name}: {pct:.0f}% ({med})")
        print("  Milestones: " + " | ".join(m_line))

    dt = time.perf_counter() - t0
    print(f"\n[DONE] 50-run dual calibration completed in {dt:.2f}s ({dt / 100.0:.3f}s/run).")


def main() -> None:
    bl = load_baseline()
    check_baseline(bl)
    check_wilson()
    check_smoke_10(bl)
    calibration_50(bl)
    print("\nALL AUDIT CHECKS PASSED")


if __name__ == "__main__":
    main()
