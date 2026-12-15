"""Kiểm tra `safe_policy_action` trên bộ stress TỰ DỰNG (không phải gói Release Pack E1–E5 của giảng viên).

    python stretch/policy_stress.py          # ghi stretch/policy_stress.json

Các nhóm tình huống bám theo mô tả trong docstring: đường ướt, trễ và nhiễu, rớt khung, dừng đột ngột, hành lang
dài và tổ hợp. Seed ở đây khác seed dùng khi chọn tham số. Cách tính điểm giống `eval_open_challenge` của evaluate.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

import numpy as np  # noqa: E402

from lib import sim  # noqa: E402
from lib.io import write_json  # noqa: E402
from starter.release_gate import safe_policy_action  # noqa: E402

SUITES = ("base", "wet", "delay_noise", "frame_drop", "sudden_stop", "long", "combined", "extreme")
SEEDS = (101, 102, 103, 104)
N_PER_SUITE = 80


def make_suite(name: str, seed: int) -> list[dict]:
    rng = np.random.default_rng([seed, SUITES.index(name)])
    combined = name in ("combined", "extreme")
    out = []
    for _ in range(N_PER_SUITE):
        sc = {
            "v_init": rng.uniform(1.5, 1.95), "t_cut": rng.uniform(1.5, 3.6), "gap_cut": rng.uniform(1.5, 3.3),
            "v_lead": rng.uniform(0.0, 0.5), "gap_rear": rng.uniform(1.85, 2.6), "seed": int(rng.integers(1_000_000)),
        }
        if name == "wet" or combined:
            sc.update(road_wet=True, brake_eff=rng.uniform(0.6, 0.85), gap_cut=max(sc["gap_cut"], 1.8))
        if name == "delay_noise" or combined:
            sc.update(base_delay_s=rng.uniform(0.15, 0.30), sensor_noise_std=rng.uniform(0.03, 0.15),
                      gap_cut=max(sc["gap_cut"], 1.8))
        if name == "frame_drop" or combined:
            sc.update(frame_drop_p=rng.uniform(0.15, 0.5))
        if name == "sudden_stop" or combined:
            sc.update(v_lead=rng.uniform(0.4, 1.1), sudden_stop_t=sc["t_cut"] + rng.uniform(0.3, 1.5))
        if name in ("long", "extreme"):
            sc.update(x_goal=rng.uniform(14.0, 16.5), v_cruise=rng.uniform(1.65, 1.9))
        if name == "extreme":
            sc.update(brake_eff=rng.uniform(0.5, 0.65), cross_duration=rng.uniform(2.4, 3.5))
        out.append(sc)
    return out


def baseline(planner: str):
    return lambda o: sim.planner_command(planner, o["v_ego"], o["v_ego"], o["obs_gap"], o["obs_v_lead"], o["v_cruise"])


def evaluate(policy, scenarios: list[dict]) -> dict:
    eps = [sim.run_custom_policy_episode(policy, sc) for sc in scenarios]
    scores = [0.0 if e["collided"] else e["progress"] * 0.8 ** e["near_misses"] * 0.9 ** e["hard_brakes"] for e in eps]
    crash = float(np.mean([e["collided"] for e in eps]))
    return {
        "mean_score": float(np.mean(scores)),
        "crash_rate": crash,
        "mean_progress": float(np.mean([e["progress"] for e in eps])),
        "graded_fraction": float(np.clip((np.mean(scores) - 0.45) / 0.53 - 0.5 * crash, 0.0, 1.0)),
    }


def main() -> None:
    policies = {"safe_policy_action": safe_policy_action, "SafeRule": baseline("SafeRule"),
                "PercMLP_plus": baseline("PercMLP_plus")}
    result = {}
    for pname, policy in policies.items():
        result[pname] = {s: evaluate(policy, [sc for seed in SEEDS for sc in make_suite(s, seed)]) for s in SUITES}
        fr = [r["graded_fraction"] for r in result[pname].values()]
        result[pname]["mean_graded_fraction"] = float(np.mean(fr))
        print(pname, {s: round(result[pname][s]["graded_fraction"], 3) for s in SUITES}, "mean", round(np.mean(fr), 3),
              "crash", {s: round(result[pname][s]["crash_rate"], 3) for s in SUITES})
    write_json(LAB / "stretch" / "policy_stress.json",
               {"note": "bộ stress tự dựng, không phải Release Pack E1–E5", "seeds": list(SEEDS),
                "episodes_per_suite": N_PER_SUITE * len(SEEDS), "policies": result})


if __name__ == "__main__":
    main()
