"""ST2 · Săn kịch bản làm PercMLP_plus thất bại bằng Cross-Entropy Method (CEM), ngân sách 120 lượt mô phỏng.

    python stretch/cem_hunter.py             # ghi stretch/st2_cem_hunter.json

Thất bại = va chạm hoặc min_ttc < 0,4 s. So với Monte Carlo đều và lưới đều 4 x 6 x 5 cùng 120 lượt.
"""
from __future__ import annotations

import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

import numpy as np  # noqa: E402

from lib import sim  # noqa: E402
from lib.io import write_json  # noqa: E402
from starter.scenarios import min_ttc  # noqa: E402

BUDGET, N_ITERS, TTC_FAIL = 120, 6, 0.4
N_SEEDS = 50
PARAMS = ("v_init", "gap_cut", "extra_delay_s")


def severity(x: np.ndarray) -> float:
    """min_ttc của một lượt chạy (0.0 nếu va chạm); càng nhỏ càng nguy hiểm."""
    scenario = {"v_init": float(x[0]), "t_cut": 2.0, "gap_cut": float(x[1]), "v_lead": 0.05}
    ep = sim.run_episode("PercMLP_plus", scenario, extra_delay_s=float(x[2]))
    return 0.0 if ep["collided"] else min_ttc(ep["gaps_m"], ep["ego_speeds"], ep["lead_speeds"])


def run_cem(lo: np.ndarray, hi: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    n_per_iter = BUDGET // N_ITERS
    mean, std = (lo + hi) / 2.0, (hi - lo) / 2.0
    xs, ys = [], []
    for it in range(N_ITERS):
        if it == 0:
            X = rng.uniform(lo, hi, size=(n_per_iter, 3))
        else:
            X = np.clip(rng.normal(mean, std, size=(n_per_iter, 3)), lo, hi)
        y = np.array([severity(x) for x in X])
        xs.append(X)
        ys.append(y)
        # Ngưỡng ưu tú không hạ dưới mức thất bại, để CEM phủ vùng lỗi thay vì co về đúng một góc.
        level = max(float(np.quantile(y, 0.25)), TTC_FAIL)
        elite = X[y <= level]
        mean = 0.2 * mean + 0.8 * elite.mean(axis=0)
        std = np.maximum(0.2 * std + 0.8 * elite.std(axis=0), 0.05 * (hi - lo))
    return np.vstack(xs), np.concatenate(ys)


def run_uniform(lo: np.ndarray, hi: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray]:
    X = np.random.default_rng(seed).uniform(lo, hi, size=(BUDGET, 3))
    return X, np.array([severity(x) for x in X])


def summarize(runs: list[tuple[np.ndarray, np.ndarray]]) -> dict:
    fails = np.array([np.sum(y < TTC_FAIL) for _, y in runs], dtype=float)
    crashes = np.array([np.sum(y <= 0.0) for _, y in runs], dtype=float)

    def calls_to(k: int) -> float:
        # Lượt chạy không đủ k lỗi được tính bằng hết ngân sách (nên đây là cận dưới của chi phí).
        return float(np.mean([
            np.flatnonzero(y < TTC_FAIL)[k - 1] + 1 if np.sum(y < TTC_FAIL) >= k else BUDGET for _, y in runs
        ]))

    return {
        "mean_failures_per_120": float(fails.mean()),
        "mean_collisions_per_120": float(crashes.mean()),
        "share_of_runs_with_a_collision": float(np.mean(crashes > 0)),
        "mean_calls_to_1st_failure": calls_to(1),
        "mean_calls_to_10th_failure": calls_to(10),
    }


def main() -> None:
    out = {"budget": BUDGET, "n_seeds": N_SEEDS, "failure": f"collided or min_ttc < {TTC_FAIL} s", "ranges": {}}
    for max_delay in (0.2, 0.8):
        lo, hi = np.array([1.4, 1.0, 0.0]), np.array([2.0, 3.4, max_delay])
        cem = [run_cem(lo, hi, s) for s in range(N_SEEDS)]
        uni = [run_uniform(lo, hi, s) for s in range(N_SEEDS)]
        axes = [np.linspace(a, b, n) for a, b, n in zip(lo, hi, (4, 6, 5))]
        grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
        y_grid = np.array([severity(x) for x in grid])

        # Vùng lỗi mà CEM tìm thấy (gộp mọi seed): khoảng hở lớn nhất còn thất bại theo từng dải trễ.
        X, y = np.vstack([r[0] for r in cem]), np.concatenate([r[1] for r in cem])
        boundary = []
        for a, b in zip(np.linspace(0, max_delay, 5)[:-1], np.linspace(0, max_delay, 5)[1:]):
            sel = (X[:, 2] >= a) & (X[:, 2] <= b)
            bad, hit = sel & (y < TTC_FAIL), sel & (y <= 0.0)
            boundary.append({
                "extra_delay_s": [float(a), float(b)],
                "max_gap_failure_m": float(X[bad, 1].max()) if bad.any() else None,
                "max_gap_collision_m": float(X[hit, 1].max()) if hit.any() else None,
            })
        c, u = summarize(cem), summarize(uni)
        worst = X[y <= 0.0]
        out["ranges"][f"extra_delay_0_to_{max_delay}s"] = {
            "bounds": {p: [float(a), float(b)] for p, a, b in zip(PARAMS, lo, hi)},
            "cem": c,
            "uniform_monte_carlo": u,
            "uniform_grid_4x6x5": {"failures": int(np.sum(y_grid < TTC_FAIL)), "collisions": int(np.sum(y_grid <= 0.0))},
            "failure_yield_cem_over_uniform": c["mean_failures_per_120"] / max(u["mean_failures_per_120"], 1e-9),
            "collision_yield_cem_over_uniform": c["mean_collisions_per_120"] / max(u["mean_collisions_per_120"], 1e-9),
            "median_collision_scenario": dict(zip(PARAMS, np.median(worst, axis=0).tolist())) if len(worst) else None,
            "boundary_found_by_cem": boundary,
        }
        print(max_delay, out["ranges"][f"extra_delay_0_to_{max_delay}s"])
    write_json(LAB / "stretch" / "st2_cem_hunter.json", out)


if __name__ == "__main__":
    main()
