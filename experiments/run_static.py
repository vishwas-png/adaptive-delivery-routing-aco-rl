"""
Experiment 1 - STATIC routing (nothing changes during the day).
Compares: Nearest-Neighbour, NN + 2-opt, ACO, ACO + 2-opt, Q-learning (small setting only),
against the true optimum (Held-Karp) where it is computable.

Run:  python -m experiments.run_static
Output: results/static_raw.csv, results/static_summary.csv, several figures in results/figures/
All numbers are from SIMULATED synthetic cities, 10 random seeds each.
"""

import sys
import time
from pathlib import Path

import pandas as pd

from aco.ant_colony import AntColony
from baseline.exact import held_karp
from baseline.nearest_neighbor import nearest_neighbor
from baseline.two_opt import two_opt
from environment.city import City
from rl.q_learning import QLearningRouter
from utils.metrics import route_cost
from visualization import plots

RESULTS = Path(__file__).resolve().parent.parent / "results"
SEEDS = range(10)
SETTINGS = [
    # name, number of stops, include Q-learning?, compute optimum?
    ("small_8_stops", 8, True, True),
    ("medium_20_stops", 20, False, False),
]


def solve_all(matrix, seed, with_rl):
    """Returns {method: (route, seconds)}."""
    out = {}
    t = time.perf_counter(); r = nearest_neighbor(matrix); out["NN"] = (r, time.perf_counter() - t)
    t = time.perf_counter(); r = two_opt(nearest_neighbor(matrix), matrix); out["NN + 2-opt"] = (r, time.perf_counter() - t)
    t = time.perf_counter(); colony = AntColony(seed=seed); r = colony.solve(matrix)
    out["ACO"] = (r, time.perf_counter() - t)
    t0 = time.perf_counter(); r = two_opt(r, matrix); out["ACO + 2-opt"] = (r, out["ACO"][1] + time.perf_counter() - t0)
    if with_rl:
        t = time.perf_counter(); r = QLearningRouter(n_episodes=20000, seed=seed).train(matrix)
        out["Q-learning"] = (r, time.perf_counter() - t)
    return out


def main(n_seeds=10):
    """n_seeds=10 reproduces the mid-sem files. Any other number writes *_<n>.csv and no figures
    (Stage 7b: more cities for the statistical tests, without overwriting the mid-sem results)."""
    tag = "" if n_seeds == 10 else f"_{n_seeds}"
    rows = []
    for setting, n_stops, with_rl, with_opt in SETTINGS:
        for seed in range(n_seeds):
            matrix = City(n_stops=n_stops, seed=seed).cost_matrix
            optimum = route_cost(held_karp(matrix), matrix) if with_opt else None
            for method, (route, seconds) in solve_all(matrix, seed, with_rl).items():
                cost = route_cost(route, matrix)
                rows.append({"setting": setting, "seed": seed, "method": method, "cost_min": cost,
                             "optimum_min": optimum,
                             "gap_to_optimum_pct": None if optimum is None else 100 * (cost / optimum - 1),
                             "runtime_s": seconds})
            print(f"{setting} seed {seed} done")

    raw = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    raw.to_csv(RESULTS / f"static_raw{tag}.csv", index=False)
    summary = (raw.groupby(["setting", "method"], sort=False)
                  .agg(cost_mean=("cost_min", "mean"), cost_std=("cost_min", "std"),
                       gap_mean_pct=("gap_to_optimum_pct", "mean"), gap_max_pct=("gap_to_optimum_pct", "max"),
                       runtime_mean_s=("runtime_s", "mean"))
                  .round(3).reset_index())
    summary.to_csv(RESULTS / f"static_summary{tag}.csv", index=False)
    print(summary.to_string(index=False))
    if not tag:                     # figures only for the mid-sem run
        make_figures(summary)


def make_figures(summary):
    # City + routes for one example (seed 0, 20 stops).
    city = City(n_stops=20, seed=0)
    m = city.cost_matrix
    plots.plot_city(city)
    nn = nearest_neighbor(m)
    nn2 = two_opt(nn, m)
    colony = AntColony(seed=0)
    aco = colony.solve(m, snapshot_iterations=(0, 9, 49, 99))
    plots.plot_routes_side_by_side(city, [("Nearest-Neighbour", nn, route_cost(nn, m)),
                                          ("NN + 2-opt", nn2, route_cost(nn2, m)),
                                          ("ACO", aco, route_cost(aco, m))],
                                   "02_static_routes_seed0.png", "Same city (seed 0, 20 stops), three planners")
    plots.plot_aco_convergence(colony, {"NN": route_cost(nn, m), "NN + 2-opt": route_cost(nn2, m)},
                               name="03_aco_convergence_seed0.png")
    plots.plot_pheromone_evolution(colony, name="04_aco_pheromone_evolution_seed0.png")

    for setting, fname in (("small_8_stops", "05_static_gap_small.png"),):
        part = summary[summary.setting == setting]
        plots.plot_bar_comparison(list(part.method), list(part.gap_mean_pct), [0] * len(part),
                                  "Average % above optimum (lower is better)",
                                  "Static routing, 8 stops, 10 seeds: distance from the true optimum", fname)
    part = summary[summary.setting == "medium_20_stops"]
    plots.plot_bar_comparison(list(part.method), list(part.cost_mean), list(part.cost_std),
                              "Route travel time (min), mean ± std",
                              "Static routing, 20 stops, 10 seeds", "06_static_cost_medium.png")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
