"""
Experiment 3 - DYNAMIC routing: the van is on the road when a traffic spike and a new order hit.
Compares the re-planning strategies in simulation/runner.py.

Run:  python -m experiments.run_dynamic
Output: results/dynamic_raw.csv, results/dynamic_summary.csv, figures in results/figures/
SIMULATED data, 10 seeds per setting. Differences of a few tenths of a minute are within noise.
"""

import sys
from pathlib import Path

import pandas as pd

from simulation.runner import STRATEGIES, run_scenario
from visualization import plots

RESULTS = Path(__file__).resolve().parent.parent / "results"
SEEDS = range(10)
SETTINGS = [
    # name, stops, grid, stops driven before the events
    ("15_stops", 15, 8, 5),
    ("25_stops", 25, 10, 8),
]


def main(n_seeds=10):
    """n_seeds=10 reproduces the mid-sem files. Any other number writes *_<n>.csv and no figures
    (Stage 7b: more cities for the statistical tests, without overwriting the mid-sem results)."""
    tag = "" if n_seeds == 10 else f"_{n_seeds}"
    rows = []
    for setting, n_stops, grid, event_after in SETTINGS:
        for seed in range(n_seeds):
            s = run_scenario(seed, n_stops=n_stops, grid_size=grid, event_after=event_after)
            for strategy, r in s["results"].items():
                rows.append({"setting": setting, "seed": seed, "strategy": strategy,
                             "total_min": r["total_cost"], "optimal_total_min": s["optimal_total"],
                             "saved_vs_no_replan_min": s["results"]["no_replan"]["total_cost"] - r["total_cost"],
                             "replan_s": r["replan_seconds"]})
            print(f"{setting} seed {seed} done")

    raw = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    raw.to_csv(RESULTS / f"dynamic_raw{tag}.csv", index=False)
    summary = (raw.groupby(["setting", "strategy"], sort=False)
                  .agg(total_mean=("total_min", "mean"), total_std=("total_min", "std"),
                       saved_mean=("saved_vs_no_replan_min", "mean"), saved_std=("saved_vs_no_replan_min", "std"),
                       optimal_mean=("optimal_total_min", "mean"), replan_mean_s=("replan_s", "mean"))
                  .round(3).reset_index())
    # How often each strategy was the best (ties count for everyone who tied).
    best = raw.groupby(["setting", "seed"]).total_min.transform("min")
    raw["is_best"] = raw.total_min <= best + 1e-6
    summary = summary.merge(raw.groupby(["setting", "strategy"]).is_best.sum().rename("times_best").reset_index())
    summary.to_csv(RESULTS / f"dynamic_summary{tag}.csv", index=False)
    print(summary.to_string(index=False))
    if tag:                         # figures only for the mid-sem run
        return

    for setting, fname in (("15_stops", "09_dynamic_saved_15.png"), ("25_stops", "10_dynamic_saved_25.png")):
        part = summary[summary.setting == setting]
        plots.plot_bar_comparison(list(part.strategy), list(part.saved_mean), list(part.saved_std),
                                  "Minutes saved vs no re-plan (mean ± std)",
                                  f"Dynamic scenario, {setting.replace('_', ' ')}, 10 seeds: time saved by adapting",
                                  fname)

    scenario = run_scenario(0)
    plots.plot_dynamic_before_after(scenario, "aco_warm_30", name="11_dynamic_before_after_seed0.png")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
