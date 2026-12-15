"""ST1 · So độ rộng khoảng tin cậy 95 %: Wilson, bootstrap theo lượt và bootstrap theo cụm cảnh.

    python stretch/cluster_bootstrap.py      # ghi stretch/st1_cluster_bootstrap.json

Phần A dùng 60 kịch bản thật của lab với hai cách gom 15 cụm x 4 lượt. Phần B mô phỏng dữ liệu có mức
tương quan trong cảnh biết trước để đo độ phủ thật của từng loại khoảng tin cậy.
"""
from __future__ import annotations

import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

import numpy as np  # noqa: E402

from lib import sim  # noqa: E402
from lib.io import load_pack, write_json  # noqa: E402
from starter.diagnosis import scene_cluster_bootstrap_ci, wilson_interval  # noqa: E402

N_BOOT = 2000
CONFIGS = {
    "v1": ("SafeRule", "v1"),
    "v2_monolith": ("PercMLP", "v2"),
    "v2_dagger_only": ("PercMLP_plus", "v2"),
    "v2_staged_patch": ("PercMLP_plus", "v2_patched"),
}


def episode_bootstrap_ci(success: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    """Mỗi lượt là một cụm riêng, nên đây đúng là bootstrap theo lượt độc lập."""
    return scene_cluster_bootstrap_ci(success, np.arange(len(success)), n_boot=n_boot, seed=seed)


def intraclass_correlation(success: np.ndarray, clusters: np.ndarray) -> float:
    """ICC(1) từ ANOVA một nhân tố, các cụm cùng kích thước m."""
    groups = np.array([success[clusters == c] for c in np.unique(clusters)], dtype=float)
    k, m = groups.shape
    ms_between = m * np.sum((groups.mean(axis=1) - groups.mean()) ** 2) / (k - 1)
    ms_within = np.sum((groups - groups.mean(axis=1, keepdims=True)) ** 2) / (k * (m - 1))
    denom = ms_between + (m - 1) * ms_within
    return float((ms_between - ms_within) / denom) if denom > 0 else 0.0


def rollout_success(S: dict, planner: str, det: str) -> np.ndarray:
    keys = ("v_init", "t_cut", "gap_cut", "v_lead", "gap_rear")
    return np.array([
        sim.run_episode(
            planner, {k: float(S[k][i]) for k in keys},
            det_detect_delay_s=float(S[f"{det}_delay"][i]), det_missed=bool(S[f"{det}_missed"][i]),
        )["success"]
        for i in range(len(S["v_init"]))
    ], dtype=float)


def compare(success: np.ndarray, clusters: np.ndarray) -> dict:
    ep = episode_bootstrap_ci(success, N_BOOT, seed=13)
    cl = scene_cluster_bootstrap_ci(success, clusters, n_boot=N_BOOT, seed=13)
    return {
        "episode_bootstrap_95": list(ep),
        "cluster_bootstrap_95": list(cl),
        "icc": intraclass_correlation(success, clusters),
        "width_ratio_cluster_over_episode": (cl[1] - cl[0]) / (ep[1] - ep[0]),
    }


def coverage_study(icc: float, p: float = 0.85, n_trials: int = 400) -> dict:
    """Tỷ lệ lần khoảng 95 % chứa đúng p, khi xác suất đạt của mỗi cảnh ~ Beta có ICC cho trước."""
    rng = np.random.default_rng(2028)
    clusters = np.repeat(np.arange(15), 4)
    hits = {"wilson": 0, "episode_bootstrap": 0, "cluster_bootstrap": 0}
    for t in range(n_trials):
        if icc > 0:
            conc = 1.0 / icc - 1.0
            scene_p = rng.beta(p * conc, (1.0 - p) * conc, size=15)
        else:
            scene_p = np.full(15, p)
        success = (rng.random(60) < np.repeat(scene_p, 4)).astype(float)
        intervals = {
            "wilson": wilson_interval(int(success.sum()), 60),
            "episode_bootstrap": episode_bootstrap_ci(success, 300, seed=t),
            "cluster_bootstrap": scene_cluster_bootstrap_ci(success, clusters, n_boot=300, seed=t),
        }
        for name, (lo, hi) in intervals.items():
            hits[name] += int(lo <= p <= hi)
    return {"icc": icc, "true_rate": p, "n_trials": n_trials, **{k: v / n_trials for k, v in hits.items()}}


def main() -> None:
    S = load_pack(LAB / "data" / "my_data").scenarios
    # Gom theo cảnh tương đồng: cùng lát cắt, rồi khoảng hở gần nhau. Cụm gốc trong dữ liệu được gán ngẫu nhiên.
    similar = np.empty(60, dtype=int)
    similar[np.lexsort((S["gap_cut"], S["slice_id"]))] = np.repeat(np.arange(15), 4)

    real = {}
    for name, (planner, det) in CONFIGS.items():
        success = rollout_success(S, planner, det)
        real[name] = {
            "success_rate": float(success.mean()),
            "wilson_95": list(wilson_interval(int(success.sum()), len(success))),
            "given_cluster_id": compare(success, S["cluster_id"]),
            "similar_scene_clusters": compare(success, similar),
        }
        for grouping in ("given_cluster_id", "similar_scene_clusters"):
            r = real[name][grouping]
            print(f"{name:16s} {grouping:23s} ICC={r['icc']:+.2f} rộng x{r['width_ratio_cluster_over_episode']:.2f} "
                  f"lượt={np.round(r['episode_bootstrap_95'], 3)} cụm={np.round(r['cluster_bootstrap_95'], 3)}")

    coverage = [coverage_study(icc) for icc in (0.0, 0.3, 0.7)]
    for row in coverage:
        print(row)
    write_json(LAB / "stretch" / "st1_cluster_bootstrap.json", {
        "mshv": (LAB / "MSHV.txt").read_text(encoding="utf-8").strip(),
        "n_boot": N_BOOT,
        "lab_scenarios": real,
        "coverage_of_nominal_95": coverage,
    })


if __name__ == "__main__":
    main()
