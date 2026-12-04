# Adaptive Route Planning for Dynamic Delivery Systems using ACO and RL

B.Tech Project, **all 8 stages complete** (mid-sem: Stages 1–5; end-sem: Stages 6–8). **All data is simulated.**

**Start here:** `docs/END_SEM_STORY.md` (whole project in simple language) · `docs/RESULTS.md` (all numbers) · `docs/STATS.md` (significance tests) · `docs/report/End_Sem_Report.tex` (final report) · `docs/presentation/End_Sem_Presentation.pptx` (slides).

A delivery van must visit many stops and return to the depot. During the day the world changes: a traffic jam appears, or a new order comes in. This project builds the following and measures the results over 50 random cities per setting (30 full days for the uncertain day):
- a simulated city
- classical baselines
- Ant Colony Optimization (ACO)
- a tabular Q-learning (RL) prototype
- a dynamic re-planning loop
- an uncertain-day simulator, with an RL decision layer that decides *when* ACO re-plans
- statistical tests for every claim

## Quick start (macOS / Linux)
```bash
uv venv --python 3.12 .venv && source .venv/bin/activate   # or: python3.12 -m venv .venv
uv pip install -r requirements.txt                          # or: pip install -r requirements.txt
python -m pytest -q        # 12 tests, ~30 s
python demo.py             # live demo, 30-60 s (python demo.py --no-day: mid-sem part only, ~2 s)
python show_results.py     # all FINAL results on one screen, ~2 s (re-runs nothing)
python visualize_day.py    # animated map: one uncertain day, never / try all / learned rule side by side (~2 min)
python main.py             # mid-sem experiments + figures (10 cities), ~5 min
```
Windows: `python -m venv .venv-win`, then `.venv-win\Scripts\activate`, then `pip install -r requirements.txt` (see also `docs/MACOS_SETUP.md`).

## Project map
| Folder | What is inside | Owner |
|---|---|---|
| `environment/city.py` | road network, depot, stops, traffic, Dijkstra travel-time matrix | Member A |
| `baseline/` | Nearest-Neighbour, 2-opt, exact Held-Karp (reference only) | Member A |
| `utils/metrics.py` | route cost, route validity | Member A |
| `aco/ant_colony.py` | Ant Colony Optimization with warm-start support | Member B |
| `rl/q_learning.py` | tabular Q-learning router | Member C |
| `rl/replan_agent.py` | RL decision layer: keep or re-plan (27 situations) | Member C |
| `simulation/` | dynamic events, one-event re-planning runner, uncertain-day simulator (`day.py`) | Member D |
| `experiments/` | every experiment that produces a reported number (list below) | Member D |
| `utils/stats.py` | Wilcoxon test, Holm correction, bootstrap confidence intervals | Member D |
| `visualization/plots.py` | all figures | Member D |
| `demo.py`, `main.py` | live demo; run everything | Member D |
| `tests/` | sanity tests | all |
| `docs/` | build log, errors, decisions, results, demo script, **learning files** | all |

## Headline results (simulated, final)
- **Static, 20 stops, 50 cities:** 109.07 min for NN, 99.09 for NN + 2-opt, 96.61 for ACO, 95.97 for ACO + 2-opt. ACO beats NN by 12.5 min and NN + 2-opt by 2.5 min (both proven). At 8 stops ACO is 0.26% above the optimum; Q-learning finds it in 50/50 cities but cannot scale to 20 stops.
- **One event (jam + new order), 50 cities:** re-planning saves 2.5–4.4 min (proven). Warm vs cold ACO: not proven (corrects the mid-sem headline).
- **Uncertain day, 30 days:** re-planning with one fixed method is a gamble; "try all, keep the best" saves about 2 min a day (proven).
- **RL deciding when to re-plan:** matches "try all" (100.28 vs 100.29 min) with about 40% fewer re-plans; works at 25 stops after training on 15.

To regenerate the end-sem numbers: `python -m experiments.run_static 50`, `python -m experiments.run_dynamic 50`, `python -m experiments.oracle_check`, `python -m experiments.run_day`, `python -m experiments.run_replan_rl`, `python -m experiments.run_replan_rollout 2`, `python -m experiments.run_stats`, `python -m experiments.make_endsem_figures`.

Full tables: `docs/RESULTS.md`.

## After mid-sem (Stages 6, 7 and 8)
- **Full uncertain day** (`simulation/day.py`): several traffic jams that clear after an unknown time, and new orders arriving during the day.
- **RL that decides *when* to re-plan** (`rl/replan_agent.py`). The first attempt (Q-learning on whole days) failed because of noise. The second (replay practice: `experiments/run_replan_rollout.py`) matches the best simple strategy with about 40% fewer re-plans. In 91% of decisions, re-planning made no difference.
- **Statistical tests** (`utils/stats.py`, `experiments/run_stats.py`): paired Wilcoxon signed-rank test with Holm correction and 95% confidence intervals, on 50 cities per setting (`results/*_50.csv`). Proven: ACO beats the simple heuristics at 20 stops, and re-planning after events saves 2.5–4.4 min. Not proven: warm-started ACO vs cold ACO. Tables: `docs/STATS.md`.
- **Stage 8:** final report (`docs/report/End_Sem_Report.tex`; Overleaf zip `docs/End_Sem_Report_Overleaf.zip`), slides and speaker script (`docs/presentation/`), demo steps 7–8.
- Full story, including what failed: `docs/BUILD_LOG.md`. Learning material for each team member: `docs/learning/`.
