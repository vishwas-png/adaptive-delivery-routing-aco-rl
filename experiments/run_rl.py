"""
Experiment 2 - Q-learning (tabular RL), PRELIMINARY.
  (a) Training curve on one 8-stop city.
  (b) How many training episodes are needed as the problem grows (6, 8, 10 stops, 5 seeds).
  (c) State-space size, to show why a Q-table cannot scale (the reason DQN is future work).

Run:  python -m experiments.run_rl
Output: results/rl_training_seed0.csv, results/rl_episode_sweep.csv, figures in results/figures/
"""

from pathlib import Path

import pandas as pd

from baseline.exact import held_karp
from environment.city import City
from rl.q_learning import QLearningRouter, state_space_size
from utils.metrics import route_cost
from visualization import plots

RESULTS = Path(__file__).resolve().parent.parent / "results"


def main():
    RESULTS.mkdir(exist_ok=True)

    # (a) Training curve
    matrix = City(n_stops=8, seed=0).cost_matrix
    optimum = route_cost(held_karp(matrix), matrix)
    router = QLearningRouter(n_episodes=20000, seed=0)
    route = router.train(matrix, eval_every=100)
    pd.DataFrame({"episode": range(len(router.episode_costs)), "episode_cost_min": router.episode_costs}) \
        .to_csv(RESULTS / "rl_training_seed0.csv", index=False)
    print(f"(a) 8 stops, seed 0: learned {route_cost(route, matrix):.2f} min, optimum {optimum:.2f} min, "
          f"Q-table entries {router.q_table.size:,}")
    plots.plot_rl_training(router, optimum, name="07_rl_training_curve_seed0.png")

    # (b) Episode sweep
    rows = []
    for n_stops in (6, 8, 10):
        for episodes in (2000, 5000, 10000, 20000, 40000, 60000):
            for seed in range(5):
                m = City(n_stops=n_stops, seed=seed).cost_matrix
                opt = route_cost(held_karp(m), m)
                learned = route_cost(QLearningRouter(n_episodes=episodes, seed=seed).train(m, eval_every=10**9), m)
                rows.append({"n_stops": n_stops, "episodes": episodes, "seed": seed,
                             "gap_to_optimum_pct": 100 * (learned / opt - 1), "found_optimum": learned <= opt + 1e-6})
            print(f"(b) {n_stops} stops, {episodes} episodes done")
    sweep = pd.DataFrame(rows)
    sweep.to_csv(RESULTS / "rl_episode_sweep.csv", index=False)
    table = sweep.groupby(["n_stops", "episodes"]).agg(
        mean_gap_pct=("gap_to_optimum_pct", "mean"), seeds_optimal=("found_optimum", "sum")).round(2)
    table.to_csv(RESULTS / "rl_episode_sweep_summary.csv")
    print(table.to_string())

    # (c) State explosion
    sizes = list(range(4, 21))
    pd.DataFrame({"n_stops": sizes, "states": [state_space_size(n) for n in sizes]}) \
        .to_csv(RESULTS / "rl_state_space.csv", index=False)
    plots.plot_state_explosion(sizes, name="08_rl_state_explosion.png")


if __name__ == "__main__":
    main()
