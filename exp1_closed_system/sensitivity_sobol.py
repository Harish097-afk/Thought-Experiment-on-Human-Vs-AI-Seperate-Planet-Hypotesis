"""Step 6: Sobol Global Sensitivity Analysis (Pure Python 3.12).

Implements a Joe & Kuo primitive-polynomial Sobol quasi-random sequence generator
for 2k = 20 dimensions, Saltelli sampling (A, B, and A_B^(i) hybrid matrices),
Saltelli (2010) first-order S_i and Jansen (1999) total-order S_Ti estimators,
with 500-resample bootstrap 95% confidence intervals and Common Random Numbers (CRN).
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
from physics_sd import PARAM_NAMES, load_baseline, unit_to_params

# Joe & Kuo (2008) direction numbers for dimensions 1..20 (dim 1 is van der Corput base 2)
# Format: (s, a, [m_1, ..., m_s]) for dimensions 2..20
JOE_KUO_20: List[Tuple[int, int, List[int]]] = [
    (1, 0, [1]),                        # dim 2
    (2, 1, [1, 3]),                     # dim 3
    (3, 1, [1, 3, 1]),                  # dim 4
    (3, 2, [1, 1, 1]),                  # dim 5
    (4, 1, [1, 1, 3, 3]),               # dim 6
    (4, 4, [1, 3, 5, 13]),              # dim 7
    (5, 2, [1, 1, 5, 5, 17]),           # dim 8
    (5, 4, [1, 1, 5, 5, 5]),            # dim 9
    (5, 7, [1, 1, 7, 11, 19]),          # dim 10
    (5, 11, [1, 1, 5, 1, 1]),           # dim 11
    (5, 13, [1, 1, 1, 3, 11]),          # dim 12
    (5, 14, [1, 3, 5, 5, 31]),          # dim 13
    (6, 1, [1, 3, 3, 9, 7, 49]),        # dim 14
    (6, 13, [1, 1, 1, 15, 21, 21]),     # dim 15
    (6, 16, [1, 3, 1, 13, 27, 49]),     # dim 16
    (6, 19, [1, 1, 1, 15, 7, 5]),       # dim 17
    (6, 22, [1, 3, 1, 15, 13, 25]),     # dim 18
    (6, 25, [1, 1, 5, 5, 19, 61]),      # dim 19
    (7, 1, [1, 3, 7, 11, 23, 15, 103]), # dim 20
]

N_BASE = 128  # N_s = 128 (power of 2 for QMC balance) -> 128 * (10 + 2) = 1,536 runs per planet (3,072 total)
N_YEARS = 1000
N_BOOT = 500
CRN_BASE_SEED = 700000

_G_BASELINE = None


def _init_worker(baseline: Dict) -> None:
    global _G_BASELINE
    _G_BASELINE = baseline


def generate_sobol(n: int, dim: int, bits: int = 30) -> List[List[float]]:
    """Generate n Sobol quasi-random points in [0, 1)^dim (skipping index 0)."""
    assert dim <= 20, "JOE_KUO_20 supports up to 20 dimensions"
    scale = float(1 << bits)
    V: List[List[int]] = []

    # Dim 1
    V.append([1 << (bits - 1 - i) for i in range(bits)])

    # Dims 2..dim
    for d in range(1, dim):
        s, a, m_init = JOE_KUO_20[d - 1]
        v = [0] * bits
        for i in range(s):
            v[i] = m_init[i] << (bits - 1 - i)
        for i in range(s, bits):
            val = v[i - s] ^ (v[i - s] >> s)
            for k in range(1, s):
                if (a >> (s - 1 - k)) & 1:
                    val ^= v[i - k]
            v[i] = val
        V.append(v)

    pts: List[List[float]] = []
    X = [0] * dim
    # Skip origin (index 0) using Gray-code progression starting at index 1
    for i in range(1, n + 1):
        # Find rightmost zero bit of (i - 1)
        c = 0
        val = i - 1
        while val & 1:
            val >>= 1
            c += 1
        row = [0.0] * dim
        for d in range(dim):
            X[d] ^= V[d][c]
            row[d] = X[d] / scale
        pts.append(row)
    return pts


def _run_sobol_chunk(args: Tuple[str, List[Tuple[int, List[float], int]]]) -> List[Tuple[int, float, float, float]]:
    planet_type, jobs = args
    bl = _G_BASELINE
    out = []
    for idx, u, seed in jobs:
        res = simulate_planet(planet_type, unit_to_params(u), bl, seed=seed, n_years=N_YEARS, record_series=False)
        o = res["outcomes"]
        out.append((idx, float(o["survival_horizon"]), float(o["final_D"]), float(o["final_B"])))
    return out


def compute_sobol_indices(
    yA: List[float],
    yB: List[float],
    yAB: List[List[float]],
    n_boot: int = N_BOOT,
    seed: int = 12345,
) -> Dict:
    """Compute Saltelli (2010) S_i and Jansen (1999) S_Ti with bootstrap 95% CIs."""
    n = len(yA)
    k = len(yAB)

    def _est(idxs: List[int]) -> Tuple[List[float], List[float], float]:
        nn = len(idxs)
        s_a = sum(yA[m] for m in idxs)
        s_b = sum(yB[m] for m in idxs)
        mean_all = (s_a + s_b) / (2.0 * nn)
        var_all = sum((yA[m] - mean_all) ** 2 + (yB[m] - mean_all) ** 2 for m in idxs) / (2.0 * nn - 1.0)
        if var_all <= 1e-18:
            return [0.0] * k, [0.0] * k, 0.0
        Si = []
        STi = []
        for i in range(k):
            yi = yAB[i]
            # Saltelli 2010 first-order estimator
            num_s = sum(yB[m] * (yi[m] - yA[m]) for m in idxs) / nn
            # Jansen 1999 total-order estimator
            num_t = sum((yA[m] - yi[m]) ** 2 for m in idxs) / (2.0 * nn)
            Si.append(num_s / var_all)
            STi.append(num_t / var_all)
        return Si, STi, var_all

    base_idx = list(range(n))
    Si_hat, STi_hat, var_y = _est(base_idx)

    # Bootstrap 95% CIs
    rng = random.Random(seed)
    boot_S = [[] for _ in range(k)]
    boot_ST = [[] for _ in range(k)]
    for _ in range(n_boot):
        b_idx = [rng.randrange(n) for _ in range(n)]
        bs, bst, _ = _est(b_idx)
        for i in range(k):
            boot_S[i].append(bs[i])
            boot_ST[i].append(bst[i])

    lo_i = int(0.025 * n_boot)
    hi_i = min(n_boot - 1, int(0.975 * n_boot))
    items = []
    for i, pname in enumerate(PARAM_NAMES):
        bs_s = sorted(boot_S[i])
        bs_t = sorted(boot_ST[i])
        items.append({
            "param": pname,
            "S1": round(max(0.0, min(1.2, Si_hat[i])), 4),
            "S1_raw": round(Si_hat[i], 4),
            "S1_ci_low": round(max(0.0, bs_s[lo_i]), 4),
            "S1_ci_high": round(min(1.2, bs_s[hi_i]), 4),
            "ST": round(max(0.0, min(1.2, STi_hat[i])), 4),
            "ST_ci_low": round(max(0.0, bs_t[lo_i]), 4),
            "ST_ci_high": round(min(1.2, bs_t[hi_i]), 4),
        })

    items.sort(key=lambda x: x["ST"], reverse=True)
    return {
        "variance_Y": round(var_y, 6),
        "mean_Y": round((sum(yA) + sum(yB)) / (2.0 * n), 5),
        "sum_S1": round(sum(x["S1_raw"] for x in items), 4),
        "sum_ST": round(sum(x["ST"] for x in items), 4),
        "rankings": items,
    }


def main() -> None:
    t0 = time.perf_counter()
    base_dir = Path(__file__).parent
    res_dir = base_dir / "results"
    res_dir.mkdir(parents=True, exist_ok=True)

    baseline = load_baseline(base_dir / "baseline_data.json")
    k = len(PARAM_NAMES)
    sobol_pts = generate_sobol(N_BASE, 2 * k)
    mat_A = [row[:k] for row in sobol_pts]
    mat_B = [row[k:] for row in sobol_pts]

    # Build Saltelli design: [A (0..N-1), B (N..2N-1), AB_0 (2N..3N-1), ..., AB_{k-1}]
    # Use Common Random Numbers (CRN): row m across A, B, AB_i shares seed CRN_BASE_SEED + m
    all_jobs: List[Tuple[int, List[float], int]] = []
    idx = 0
    for m in range(N_BASE):
        all_jobs.append((idx, mat_A[m], CRN_BASE_SEED + m)); idx += 1
    for m in range(N_BASE):
        all_jobs.append((idx, mat_B[m], CRN_BASE_SEED + m)); idx += 1
    for i in range(k):
        for m in range(N_BASE):
            u = list(mat_A[m])
            u[i] = mat_B[m][i]
            all_jobs.append((idx, u, CRN_BASE_SEED + m)); idx += 1

    n_total = len(all_jobs)
    workers = min(4, os.cpu_count() or 2)
    chunk_size = 64
    chunks_base = [all_jobs[c : c + chunk_size] for c in range(0, n_total, chunk_size)]

    sobol_out: Dict[str, Dict] = {
        "metadata": {
            "method": "Saltelli (2010) S1 + Jansen (1999) ST with Joe-Kuo Sobol QMC and CRN",
            "n_base_samples": N_BASE,
            "n_params": k,
            "runs_per_planet": n_total,
            "n_bootstrap": N_BOOT,
            "crn_base_seed": CRN_BASE_SEED,
        }
    }

    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(baseline,)) as pool:
        for ptype in ("human", "ai"):
            tp0 = time.perf_counter()
            chunks = [(ptype, ch) for ch in chunks_base]
            flat: List[Tuple[int, float, float, float]] = [None] * n_total  # type: ignore
            for ch_res in pool.map(_run_sobol_chunk, chunks):
                for item in ch_res:
                    flat[item[0]] = item

            hor = [x[1] for x in flat]
            d1000 = [x[2] for x in flat]
            b1000 = [x[3] for x in flat]

            def _split(vec: List[float]) -> Tuple[List[float], List[float], List[List[float]]]:
                yA = vec[0:N_BASE]
                yB = vec[N_BASE : 2 * N_BASE]
                yAB = [vec[(2 + i) * N_BASE : (3 + i) * N_BASE] for i in range(k)]
                return yA, yB, yAB

            sobol_out[ptype] = {
                "survival_horizon": compute_sobol_indices(*_split(hor), seed=111 if ptype == "human" else 222),
                "D_1000": compute_sobol_indices(*_split(d1000), seed=333 if ptype == "human" else 444),
                "B_1000": compute_sobol_indices(*_split(b1000), seed=555 if ptype == "human" else 666),
            }
            dt_p = time.perf_counter() - tp0
            top3 = sobol_out[ptype]["survival_horizon"]["rankings"][:3]
            top_str = ", ".join(f"{x['param']}={x['ST']:.3f}" for x in top3)
            print(
                f"[DONE] Sobol Planet({ptype.upper()}) {n_total} runs in {dt_p:.1f}s | "
                f"Var(Hor)={sobol_out[ptype]['survival_horizon']['variance_Y']:.4f} | Top3 ST: {top_str}"
            )

    sobol_out["metadata"]["runtime_seconds"] = round(time.perf_counter() - t0, 2)
    with open(res_dir / "sobol_results.json", "w", encoding="utf-8") as f:
        json.dump(sobol_out, f, indent=2)

    # Merge Sobol results into compact dashboard_data.json
    dash_path = res_dir / "dashboard_data.json"
    if dash_path.exists():
        with open(dash_path, "r", encoding="utf-8") as f:
            dash = json.load(f)
        dash["sobol"] = sobol_out
        with open(dash_path, "w", encoding="utf-8") as f:
            json.dump(dash, f, separators=(",", ":"))

    print(f"[SAVED] sobol_results.json & updated dashboard_data.json in {time.perf_counter() - t0:.1f}s total")


if __name__ == "__main__":
    main()
