"""Step 6: Open-System Sobol Global Sensitivity Analysis (Pure Python 3.12).

Joe & Kuo (2008) 20D Sobol quasi-random sequence, Saltelli (2010) S_1 and Jansen (1999) S_T
with 500-resample bootstrap 95% CIs and Common Random Numbers (CRN).
Evaluates 4 outputs per planet: survival_horizon, D_1000, B_1000, and A_1000.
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
from physics_open_sd import PARAM_NAMES, load_baseline, unit_to_params

# Joe & Kuo (2008) direction numbers for dimensions 2..20
JOE_KUO_20: List[Tuple[int, int, List[int]]] = [
    (1, 0, [1]),
    (2, 1, [1, 3]),
    (3, 1, [1, 3, 1]),
    (3, 2, [1, 1, 1]),
    (4, 1, [1, 1, 3, 3]),
    (4, 4, [1, 3, 5, 13]),
    (5, 2, [1, 1, 5, 5, 17]),
    (5, 4, [1, 1, 5, 5, 5]),
    (5, 7, [1, 1, 7, 11, 19]),
    (5, 11, [1, 1, 5, 1, 1]),
    (5, 13, [1, 1, 1, 3, 11]),
    (5, 14, [1, 3, 5, 5, 31]),
    (6, 1, [1, 3, 3, 9, 7, 49]),
    (6, 13, [1, 1, 1, 15, 21, 21]),
    (6, 16, [1, 3, 1, 13, 27, 49]),
    (6, 19, [1, 1, 1, 15, 7, 5]),
    (6, 22, [1, 3, 1, 15, 13, 25]),
    (6, 25, [1, 1, 5, 5, 19, 61]),
    (7, 1, [1, 3, 7, 11, 23, 15, 103]),
]

N_BASE = 128   # 128 * (10 + 2) = 1,536 runs/planet = 3,072 total
N_YEARS = 1000
N_BOOT = 500
CRN_BASE_SEED = 800000

_G_BASELINE = None


def _init_worker(baseline: Dict) -> None:
    global _G_BASELINE
    _G_BASELINE = baseline


def generate_sobol(n: int, dim: int, bits: int = 30) -> List[List[float]]:
    assert dim <= 20
    scale = float(1 << bits)
    V: List[List[int]] = [[1 << (bits - 1 - i) for i in range(bits)]]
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
    for i in range(1, n + 1):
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


def _run_chunk(args: Tuple[str, List[Tuple[int, List[float], int]]]) -> List[Tuple[int, float, float, float, float]]:
    planet_type, jobs = args
    bl = _G_BASELINE
    out = []
    for idx, u, seed in jobs:
        res = simulate_planet(planet_type, unit_to_params(u), bl, seed=seed, n_years=N_YEARS, record_series=False)
        o = res["outcomes"]
        out.append((idx, float(o["survival_horizon"]), float(o["final_D"]), float(o["final_B"]), float(o["final_A"])))
    return out


def _saltelli_jansen(yA: List[float], yB: List[float], yAB_i: List[float], idxs: List[int]) -> Tuple[float, float]:
    n = len(idxs)
    pooled = [yA[j] for j in idxs] + [yB[j] for j in idxs]
    mean_y = sum(pooled) / (2.0 * n)
    var_y = sum((v - mean_y) ** 2 for v in pooled) / (2.0 * n - 1.0)
    if var_y <= 1e-14:
        return (0.0, 0.0)
    s1 = sum(yB[j] * (yAB_i[j] - yA[j]) for j in idxs) / (n * var_y)
    st = sum((yA[j] - yAB_i[j]) ** 2 for j in idxs) / (2.0 * n * var_y)
    return (s1, st)


def compute_sobol_block(
    yA: List[float],
    yB: List[float],
    yAB: List[List[float]],
    boot_seed: int,
) -> Dict:
    n = len(yA)
    k = len(PARAM_NAMES)
    full_idx = list(range(n))
    pooled = yA + yB
    mean_y = statistics.fmean(pooled)
    var_y = statistics.variance(pooled) if len(pooled) > 1 else 0.0

    rng = random.Random(boot_seed)
    boot_idxs = [[rng.randrange(n) for _ in range(n)] for _ in range(N_BOOT)]

    def pct(arr: List[float], p: float) -> float:
        s = sorted(arr)
        pos = p * (len(s) - 1)
        lo = int(math.floor(pos))
        hi = min(len(s) - 1, lo + 1)
        return s[lo] * (1.0 - (pos - lo)) + s[hi] * (pos - lo)

    rankings = []
    for i, name in enumerate(PARAM_NAMES):
        s1_raw, st_raw = _saltelli_jansen(yA, yB, yAB[i], full_idx)
        b_s1, b_st = [], []
        for idxs in boot_idxs:
            rs1, rst = _saltelli_jansen(yA, yB, yAB[i], idxs)
            b_s1.append(max(0.0, min(1.2, rs1)))
            b_st.append(max(0.0, min(1.2, rst)))
        rankings.append({
            "param": name,
            "S1": round(max(0.0, min(1.2, s1_raw)), 4),
            "S1_raw": round(s1_raw, 4),
            "S1_ci_low": round(pct(b_s1, 0.025), 4),
            "S1_ci_high": round(pct(b_s1, 0.975), 4),
            "ST": round(max(0.0, min(1.2, st_raw)), 4),
            "ST_ci_low": round(pct(b_st, 0.025), 4),
            "ST_ci_high": round(pct(b_st, 0.975), 4),
        })
    rankings.sort(key=lambda r: r["ST"], reverse=True)
    return {
        "variance_Y": round(var_y, 6),
        "mean_Y": round(mean_y, 5),
        "sum_S1": round(sum(r["S1"] for r in rankings), 4),
        "sum_ST": round(sum(r["ST"] for r in rankings), 4),
        "rankings": rankings,
    }


def main() -> None:
    base_dir = Path(__file__).parent
    res_dir = base_dir / "results"
    bl = load_baseline(base_dir / "baseline_data.json")
    n_workers = min(4, os.cpu_count() or 1)
    k = len(PARAM_NAMES)

    pts = generate_sobol(N_BASE, 2 * k)
    A = [row[:k] for row in pts]
    B = [row[k:] for row in pts]

    # Build jobs: [0..N-1]=A, [N..2N-1]=B, [(2+i)*N..(3+i)*N-1]=AB^(i)
    design_u: List[Tuple[int, List[float], int]] = []
    for j in range(N_BASE):
        design_u.append((j, A[j], CRN_BASE_SEED + j))
    for j in range(N_BASE):
        design_u.append((N_BASE + j, B[j], CRN_BASE_SEED + j))
    for i in range(k):
        base_idx = (2 + i) * N_BASE
        for j in range(N_BASE):
            hybrid = list(A[j])
            hybrid[i] = B[j][i]
            design_u.append((base_idx + j, hybrid, CRN_BASE_SEED + j))

    total_runs = len(design_u)
    t0 = time.perf_counter()
    print(f"[START] Open-System Sobol GSA: N_s={N_BASE}, k={k}, {total_runs} runs/planet ({2*total_runs} total), {n_workers} workers")

    sobol_out = {}
    targets = ("survival_horizon", "D_1000", "B_1000", "A_1000")

    for p_idx, pt in enumerate(("human", "ai")):
        tp0 = time.perf_counter()
        chunk_size = 32
        chunks = [(pt, design_u[s:s + chunk_size]) for s in range(0, total_runs, chunk_size)]
        vals = [None] * total_runs
        with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker, initargs=(bl,)) as ex:
            for ch in ex.map(_run_chunk, chunks):
                for idx, h, d, b, a in ch:
                    vals[idx] = (h, d, b, a)
        dt_p = time.perf_counter() - tp0
        print(f"  [DONE] Sobol Planet({pt.upper()}): {total_runs} runs in {dt_p:.1f}s")

        pt_res = {}
        for t_i, t_name in enumerate(targets):
            yA = [vals[j][t_i] for j in range(N_BASE)]
            yB = [vals[N_BASE + j][t_i] for j in range(N_BASE)]
            yAB = [[vals[(2 + i) * N_BASE + j][t_i] for j in range(N_BASE)] for i in range(k)]
            pt_res[t_name] = compute_sobol_block(yA, yB, yAB, boot_seed=91000 + p_idx * 100 + t_i)
        sobol_out[pt] = pt_res

    total_s = time.perf_counter() - t0
    payload = {
        "metadata": {
            "method": "Saltelli (2010) S1 + Jansen (1999) ST with Joe-Kuo Sobol QMC and CRN",
            "n_base_samples": N_BASE,
            "n_params": k,
            "runs_per_planet": total_runs,
            "n_bootstrap": N_BOOT,
            "crn_base_seed": CRN_BASE_SEED,
            "runtime_seconds": round(total_s, 2),
        },
        "human": sobol_out["human"],
        "ai": sobol_out["ai"],
    }
    (res_dir / "sobol_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Merge into dashboard_data.json if present
    dash_path = res_dir / "dashboard_data.json"
    if dash_path.exists():
        dash = json.loads(dash_path.read_text(encoding="utf-8"))
        dash["sobol"] = payload
        dash_path.write_text(json.dumps(dash) + "\n", encoding="utf-8")

    print(f"[SAVED] sobol_results.json (merged into dashboard_data.json) | Total runtime: {total_s:.1f}s")
    for pt in ("human", "ai"):
        for tn in targets:
            top3 = ", ".join(f"{r['param']}={r['ST']:.3f}" for r in sobol_out[pt][tn]["rankings"][:3])
            print(f"  {pt.upper()} {tn} (Var={sobol_out[pt][tn]['variance_Y']:.4f}): {top3}")


if __name__ == "__main__":
    main()
