"""
Experiment 4 (after mid-sem): a full delivery day with an UNKNOWN future.
Several jams (which clear after an unknown time) and several new orders, at random times.
Compares simple re-planning policies. These are the baselines the RL agent (Stage 6) must beat.

Run:    python -m experiments.run_day [n_seeds]       (30 seeds: about 20 min on a laptop)
Output: results/day_raw.csv, results/day_summary.csv
SIMULATED data.
"""
import sys
import time
from pathlib import Path

import pandas as pd

from simulation.day import BASELINE_POLICIES, DeliveryDay

RESULTS = Path(__file__).resolve().parent.parent / "results"
SETTINGS = [("15_stops", 15, 8), ("25_stops", 25, 10)]
SEED_OFFSET = 200          # different seeds from the other experiments


def main(n_seeds=30):
    rows = []
    t_start = time.time()
    for setting, n_stops, grid in SETTINGS:
        for seed in range(SEED_OFFSET, SEED_OFFSET + n_seeds):
            day = DeliveryDay(seed=seed, n_stops=n_stops, grid_size=grid)
            for name, policy in BASELINE_POLICIES.items():
                r = day.run(policy)
                rows.append({"setting": setting, "seed": seed, "policy": name,
                             "drive_min": r["total_drive_min"], "decisions": r["decisions"],
                             "replan_s": r["replan_seconds"], "n_jams": r["n_jams"],
                             "n_orders": r["n_orders"], "morning_min": day.morning_cost})
        print(f"{setting} done, {time.time() - t_start:.0f}s", flush=True)

    raw = pd.DataFrame(rows)
    base = raw[raw.policy == "never_replan"].set_index(["setting", "seed"]).drive_min
    raw["saved_vs_never_min"] = base.loc[list(zip(raw.setting, raw.seed))].values - raw.drive_min
    raw["is_best"] = raw.drive_min <= raw.groupby(["setting", "seed"]).drive_min.transform("min") + 1e-6
    RESULTS.mkdir(exist_ok=True)
    raw.to_csv(RESULTS / "day_raw.csv", index=False)

    summary = (raw.groupby(["setting", "policy"], sort=False)
                  .agg(drive_mean=("drive_min", "mean"), drive_std=("drive_min", "std"),
                       saved_mean=("saved_vs_never_min", "mean"), saved_std=("saved_vs_never_min", "std"),
                       times_best=("is_best", "sum"),
                       worse_than_never=("saved_vs_never_min", lambda s: int((s < -1e-6).sum())),
                       replan_s_mean=("replan_s", "mean"))
                  .round(3).reset_index())
    summary.to_csv(RESULTS / "day_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
