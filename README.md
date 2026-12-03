# Adaptive Route Planning for Dynamic Delivery Systems using ACO and RL

B.Tech Project. Stages 1–5 were presented at mid-sem; Stages 6 and 7b are done since (see below); Stage 8 (final report) is in progress. **All data is simulated.**

A delivery van must visit many stops and return to the depot. During the day the world changes: a traffic jam appears, or a new order comes in. This project builds the following and measures the results over 10 random cities per setting:
- a simulated city
- classical baselines
- Ant Colony Optimization (ACO)
- a tabular Q-learning (RL) prototype
- a dynamic re-planning loop

## Quick start (macOS / Linux)
```bash
uv venv --python 3.12 .venv && source .venv/bin/activate   # or: python3.12 -m venv .venv
uv pip install -r requirements.txt                          # or: pip install -r requirements.txt
python -m pytest -q        # 12 tests, ~30 s
python demo.py             # live demo, ~2 s, figures -> results/figures/demo_*.png
python main.py             # all experiments + figures, ~5 min
```
Windows: `python -m venv .venv-win`, then `.venv-win\Scripts\activate`, then `pip install -r requirements.txt` (see also `docs/MACOS_SETUP.md`).

## Project map
| Folder | What is inside | Owner |
|---|---|---|
| `environment/city.py` | road network, depot, stops, traffic, Dijkstra travel-time matrix | Member A |
| `baseline/` | Nearest-Neighbour, 2-opt, exact Held-Karp (reference only) | Member A |
| `utils/metrics.py` | route cost, route validity | Member A |
| `aco/ant_colony.py` | Ant Colony Optimization with warm-start support | Member B |
| `rl/q_learning.py` | tabular Q-learning router (preliminary) | Member C |
| `simulation/` | dynamic events (traffic spike, new order) + re-planning runner | Member D |
| `experiments/` | the 3 experiments that produce every number we report | Member D |
| `visualization/plots.py` | all figures | Member D |
| `demo.py`, `main.py` | live demo; run everything | Member D |
| `tests/` | sanity tests | all |
| `docs/` | build log, errors, decisions, results, demo script, **learning files** | all |

## Headline results (simulated, 10 seeds, preliminary)
- **Static, 8 stops:** Nearest-Neighbour is on average 9.4% above the true optimum and NN + 2-opt is 1.6% above. ACO is 0.07% above; ACO + 2-opt and Q-learning reach the optimum (0.0%).
- **Static, 20 stops:** average route time is 109.7 min for NN, 98.2 min for NN + 2-opt, 95.9 min for ACO and 95.1 min for ACO + 2-opt.
- **Dynamic (traffic jam + new order mid-route):** every adaptive strategy saves time on average compared with not re-planning (about 2–6 min). Warm-started ACO had the best average in both settings (5.6 and 4.7 min saved). The seed-to-seed spread is large, so this is preliminary.

Full tables: `docs/RESULTS.md`.

## After mid-sem (Stages 6 and 7b)
- **Full uncertain day** (`simulation/day.py`): several traffic jams that clear after an unknown time, and new orders arriving during the day.
- **RL that decides *when* to re-plan** (`rl/replan_agent.py`). The first attempt (Q-learning on whole days) failed because of noise. The second (replay practice: `experiments/run_replan_rollout.py`) matches the best simple strategy with about 40% fewer re-plans. In 91% of decisions, re-planning made no difference.
- **Statistical tests** (`utils/stats.py`, `experiments/run_stats.py`): paired Wilcoxon signed-rank test with Holm correction and 95% confidence intervals, on 50 cities per setting (`results/*_50.csv`). Proven: ACO beats the simple heuristics at 20 stops, and re-planning after events saves 2.5–4.4 min. Not proven: warm-started ACO vs cold ACO. Tables: `docs/STATS.md`.
- Full story, including what failed: `docs/BUILD_LOG.md`. Learning material for each team member: `docs/learning/`.
