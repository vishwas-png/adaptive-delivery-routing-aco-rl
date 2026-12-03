"""
Oracle check (added after mid-sem, Stage 6 planning).

Question: in the ONE-event scenario of runner.py, how much better than "always use warm ACO"
would a perfect strategy-picker be? "Oracle" = for each scenario, the best strategy, picked
after seeing all the results.

Events are varied at random (jam strength, jam size, how far into the round they happen),
unlike the mid-sem experiment where every scenario had the same event.

Finding (Dec 2026, 50 scenarios per size): the oracle is 0.96 min (15 stops) and 1.71 min
(25 stops) better than always-warm-ACO. BUT in this scenario every plan's time is known at
re-plan time, so "run all, keep the best" (best_of_all in runner.py) reaches the oracle
without any learning. That is why simulation/day.py (unknown future) was built.

Run:    python -m experiments.oracle_check [n_seeds]     (50 seeds: about 15 min)
Output: results/oracle_raw.csv
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from simulation.runner import STRATEGIES as ALL_STRATEGIES, run_scenario

STRATEGIES = [s for s in ALL_STRATEGIES if s != "best_of_all"]   # the oracle is computed below
RESULTS = Path(__file__).resolve().parent.parent / "results"
SETTINGS = [("15_stops", 15, 8), ("25_stops", 25, 10)]


def main(n_seeds=50):
    rows = []
    t_start = time.time()
    for setting, n_stops, grid in SETTINGS:
        for seed in range(100, 100 + n_seeds):          # new seeds, not the mid-sem 0-9
            rng = np.random.default_rng(seed + 5000)
            spike_factor = float(rng.choice([1.5, 3.0, 5.0]))
            spike_radius = float(rng.choice([0.5, 1.0, 2.0]))
            event_after = int(rng.integers(2, n_stops - 3))   # early ... late in the round
            s = run_scenario(seed, n_stops=n_stops, grid_size=grid, event_after=event_after,
                             spike_factor=spike_factor, spike_radius=spike_radius,
                             strategies=STRATEGIES)
            for strategy, r in s["results"].items():
                rows.append({"setting": setting, "seed": seed, "spike_factor": spike_factor,
                             "spike_radius": spike_radius, "event_after": event_after,
                             "stops_left": n_stops - event_after, "strategy": strategy,
                             "total_min": r["total_cost"], "replan_s": r["replan_seconds"]})
        print(f"{setting} done, {time.time() - t_start:.0f}s", flush=True)

    raw = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    raw.to_csv(RESULTS / "oracle_raw.csv", index=False)
    summarise(raw)


def summarise(raw):
    wide = raw.pivot_table(index=["setting", "seed", "spike_factor", "spike_radius", "stops_left"],
                           columns="strategy", values="total_min").reset_index()
    wide["oracle"] = wide[STRATEGIES].min(axis=1)
    wide["warm_minus_oracle"] = wide["aco_warm_30"] - wide["oracle"]

    for setting, g in wide.groupby("setting"):
        print(f"\n=== {setting}, {len(g)} varied scenarios ===")
        for k, v in g[STRATEGIES + ["oracle"]].mean().sort_values().items():
            print(f"  {k:20s} {v:8.2f}")
        gap = g["warm_minus_oracle"]
        print(f"Always-warm minus oracle: mean {gap.mean():.2f} min, median {gap.median():.2f}, "
              f"max {gap.max():.2f}; warm already best in {(gap < 1e-6).sum()}/{len(g)}; "
              f"gap > 1 min in {(gap > 1).sum()}/{len(g)}")
        for feat in ["spike_factor", "spike_radius"]:
            print(f"  gap by {feat}:", g.groupby(feat)["warm_minus_oracle"].mean().round(2).to_dict())
        bins = pd.cut(g["stops_left"], 3)
        print("  gap by stops_left:",
              g.groupby(bins, observed=True)["warm_minus_oracle"].mean().round(2).to_dict())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50)
