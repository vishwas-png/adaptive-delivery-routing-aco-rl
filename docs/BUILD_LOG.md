# Build log: how the mid-sem prototype was built

Date: 27 Sep 2026. Machine: MacBook with Apple Silicon, macOS 26.6, Python 3.12.13.
Problems met along the way are marked **→ P#** and explained in `ERRORS_AND_PROBLEMS.md`.

## Stage 1: Setup and problem definition
- Created the virtual environment with `uv`, since the system Python is 3.9 and too old. Installed numpy, pandas, matplotlib, networkx and pytest. Ran `git init`.
- **Problem definition:** one van, one depot and N stops. Visit every stop once and return to the depot, minimising total travel time. This is a Travelling Salesman Problem (TSP) on a road network, the simplest form of a Vehicle Routing Problem (VRP).
- **Key decision:** Dijkstra is *not* our baseline. It answers "fastest way from A to B", while our question is "in what order should the stops be visited". Dijkstra is used to build the travel-time matrix that every planner uses (see `DECISIONS.md` D1).

## Stage 2: Simulated city (`environment/city.py`)
- An 8×8 grid of intersections with positions jittered by ±0.25 km. 15% of roads are removed at random, but only if the city stays connected, so it looks like a real, irregular city.
- Each road has a `length` (km) and a `traffic` factor (1.0–1.3 normally). Travel time = length × traffic / 30 km/h × 60 minutes.
- The depot is the intersection closest to the centre; stops are chosen at random. Everything comes from one `seed`, so every city can be recreated exactly.
- `refresh()` runs Dijkstra from every location to build `cost_matrix` (minutes) and `paths` (actual roads). It is re-run whenever traffic or the set of stops changes.
- Check: the matrix is symmetric, and the example city has 64 intersections and 96 roads.

## Stage 3: Baselines (`baseline/`)
- `nearest_neighbor.py`: always go to the closest unvisited stop.
- `two_opt.py`: repeatedly un-cross two legs of the route while the change makes it cheaper. Self-test: a crossed square went from 6.0 to 4.0.
- `exact.py`: the Held-Karp dynamic program gives the *true optimum* for up to about 12 stops. It is used only as a reference to measure "% above optimum". Verified against brute force on 5 cities.
- `utils/metrics.py`: `route_cost` and `is_valid_route`, shared by everyone.
- First numbers (8 stops, seed 0): NN 74.37, NN + 2-opt 65.71, optimum 65.71.

## Stage 4: Ant Colony Optimization (`aco/ant_colony.py`)
- Ant System with evaporation (ρ = 0.3), a deposit of 1/cost per ant, an extra "elitist" deposit for the best route so far, and a minimum pheromone floor. Settings: 20 ants, 100 iterations, α = 1, β = 3.
- Records the best and average cost per iteration and pheromone snapshots, used for figures 03 and 04.
- Supports `initial_pheromone` for warm starts, which Stage 5 needs.
- First check across 9 cities: ACO matched the optimum in 4 of the 6 cities where the optimum is known (8 and 12 stops), and at 20 stops it beat NN + 2-opt on 2 of 3 cities.

## Stage 5a: Q-learning prototype (`rl/q_learning.py`), PRELIMINARY
- State = (current position, bitmask of delivered stops); action = next stop; reward = −(travel time) / average leg time; ε-greedy with exponential decay from 1.0 to 0.01; γ = 1.
- **→ P1**: learning rate 0.1 failed; 0.5 reaches the optimum. **→ P2**: 10 stops needs about 40k episodes. **→ P3**: the training curve jumps suddenly.
- Final check: optimum on 5/5 cities at 8 stops (20k episodes) and 10 stops (60k episodes).

## Stage 5b: Dynamic environment and re-planning (`simulation/`)
- `events.py` has two events: `TrafficSpike` (roads within a radius become 3× slower) and `NewOrder` (a new stop is added). Each one updates the city and re-runs Dijkstra.
- `runner.py` runs one scenario: morning ACO plan, then drive 5 stops, then both events, then re-plan from the van's current stop with 6 strategies, then measure the total time under the new traffic.
- **→ P4**: the jam at a stop had no effect, so it was moved onto the road ahead. **→ P5**: warm start was worse than cold, so a partial pheromone reset was added.
- A Held-Karp "optimal remaining route" is added as a reference when there are 12 or fewer stops left.

## Experiments and figures (`experiments/`, `visualization/plots.py`)
- `run_static.py`: 8 stops (with the optimum and Q-learning) and 20 stops, 10 seeds each.
- `run_rl.py`: training curve, episode sweep (6/8/10 stops × 6 budgets × 5 seeds), state-space table.
- `run_dynamic.py`: 15 stops and 25 stops, 10 seeds each, 6 strategies.
- **→ P8** figure fixes. **→ P9** noisy runtimes.
- 11 figures in `results/figures/`, plus 2 demo figures.

## Demo, tests and docs
- `demo.py` runs a 6-step narrated demo in about 2 seconds. `main.py` re-runs everything (about 5 minutes).
- `tests/test_core.py` has 8 tests, which all pass.
- Documentation and 4 learning files are in `docs/`.

## Honest status at mid-sem
| Stage | Status |
|---|---|
| 1 Setup & formulation | done |
| 2 Simulated city | done |
| 3 Baselines | done |
| 4 ACO | done |
| 5 Dynamic events + re-planning, Q-learning prototype | done (Q-learning is small-scale and preliminary) |
| 6–8 | not started (see "Next steps" in RESULTS.md) |

---

# After mid-sem (end-sem work)

## Dec 2026: Oracle check and the "run all, keep the best" baseline
- `experiments/oracle_check.py`: 50 varied one-event scenarios per size (jam strength, jam size and timing chosen at random). A perfect strategy-picker beats "always warm ACO" by 0.96 min (15 stops) and 1.71 min (25 stops).
- With varied events, warm ACO is no longer the best on average at 25 stops ("reroute roads only" is, by 0.6 min, not tested for significance). The mid-sem result came from one fixed event.
- Problem found: in the one-event scenario the traffic never changes again, so every plan's time is known when re-planning. "Run all, keep the best" (`best_of_all` in `simulation/runner.py`) reaches the perfect picker with no learning, so an RL strategy-picker would have nothing to learn.

## Dec 2026: A full day with an unknown future (`simulation/day.py`)
- Several jams at random times, each clearing after a random time the van does not know; several new orders at random times. Same events for every policy (fair comparison).
- At each stop where something changed, a policy picks: keep, nn_2opt, aco_warm, aco_cold, or best_of_all.
- Sanity checks (15 stops, 8 days each): if jams never clear, re-planning saves about 3 min; with only new orders, about equal; with normal jams that clear, re-planning cost about 3 min on those 8 days.
- **Correction from the 30-day run** (`experiments/run_day.py`, `results/day_summary.csv`): the "re-planning costs time" result did NOT hold on 30 days; it came from those 8 particular days. On 30 days, always re-planning with one method is about equal to never re-planning on average, but is worse than never re-planning on 7-15 of 30 days (a gamble). best_of_all is the best simple policy: saves 2.2 min (15 stops) and 2.0 min (25 stops), worse than never re-planning on only 2 and 1 of 30 days.
- Room left for RL: picking the best simple policy for each day in hindsight would beat best_of_all by 1.1 min (15 stops) and 1.9 min (25 stops). This is the target for Stage 6.
- 2 new tests (10 in total, all pass).

## Dec 2026: Stage 6, learning WHEN to re-plan (two attempts)
- Agent's choice at each change: keep, or re-plan with best_of_all. It sees 3 facts (stops left, how much a quick 2-opt re-plan would save, age of the newest jam) = 27 situations, at any city size.
- **Attempt 1, Q-learning on whole days** (`rl/replan_agent.py`, `experiments/run_replan_rl.py`): 150 practice days x 4. **Failed**: on 30 unseen days it was 0.9 min worse than best_of_all at both sizes. Cause: days differ by 20-30 min because of the city and jams, the choice changes a day by about 1 min, so the agent learned noise.
- **Attempt 2, replay practice / rollout** (`experiments/run_replan_rollout.py`): replay the same day with "keep" at one decision; the difference is the exact value of that choice. 702 decisions from 150 days: re-planning **made no difference in 639 (91%)**, helped in 43, hurt in 20 (mean +0.02 min per decision).
- Exam (30 unseen days): the learned rule ties best_of_all (100.28 vs 100.29 min at 15 stops, 152.45 vs 152.34 at 25 stops, no significant difference) while re-planning about 3 times a day instead of 4.7-4.9. The hand-written rule "re-plan only if a big saving is promised" re-plans 0.6 times a day and loses 0.2-0.4 min (not significant).
- **Conclusion**: in this simulator, deciding WHEN to re-plan barely changes driving time, because re-planning with best_of_all almost never hurts. Its value is computing: the same result with about 40% fewer re-plans (learned rule) or nearly the same with about 87% fewer (simple rule).
- Memory: a 4-worker run was stopped by Claude Code when the laptop ran low on memory (Cursor/Chrome); the rollout script now saves each day in `.cache/rollout/` and resumes; one worker needs about 80 MB.

## Dec 2026: Stage 7b, statistical tests
- `utils/stats.py`: paired Wilcoxon signed-rank test + Holm correction + bootstrap 95% CI; differences below 1e-6 min count as ties (rounding). `experiments/run_stats.py` writes `results/stats_tests.csv` and `docs/STATS.md`.
- With the mid-sem 10 cities almost nothing was significant (only ACO vs NN at 20 stops). Re-ran with 50 cities: `python -m experiments.run_static 50`, `python -m experiments.run_dynamic 50` -> `results/*_50.csv` (mid-sem files and figures untouched).
- **Proven with 50 cities**: ACO beats NN at 8 stops (4.3 min) and 20 stops (12.5 min); ACO and ACO + 2-opt beat NN + 2-opt at 20 stops (2.5 and 3.1 min); in the one-event test every re-planning method beats no re-plan at 15 stops (3.6-4.4 min) and reroute/cold/warm ACO do at 25 stops (2.5-3.5 min); warm ACO beats NN + 2-opt at 25 stops (2.5 min); best_of_all beats never re-planning in the full day (2.2 and 2.0 min).
- **NOT proven**: warm vs cold ACO (0.3 and 1.0 min, mostly identical routes; the mid-sem headline must be softened); warm ACO vs plain rerouting; differences at 8 stops between ACO, NN + 2-opt and Q-learning (all near the optimum); any Stage 6 rule vs best_of_all.
- Q-learning (20k episodes) found the optimum on all 50 eight-stop cities.
- `scipy==1.18.1` added to requirements. 12 tests, all pass.

## Dec 2026: Stage 8, final system, report and slides
- **Figures** (`experiments/make_endsem_figures.py`): 12 uncertain day, 13 replay decisions, 14 final test on unseen days, 15 statistical tests, plus 50-city versions of figures 05, 06, 09 and 10. All checked by eye (label overlaps fixed; figure 15 notes that its intervals are per comparison, while "proven" uses Holm).
- **Demo** (`demo.py`): new steps 7-8 run one uncertain day with never re-plan, try all, and the learned replay rule, and print each decision. `--no-day` runs only the mid-sem steps. On seed 0 "try all" loses 12.6 min (jams cleared soon after the detours); the demo says that this is one day and points to the 30-day average.
- **Report** (`docs/report/End_Sem_Report.tex`, built by `docs/report/build_end_sem_report.py` from the mid-sem file, so the NSUT format stays identical): new sections for the uncertain day, the RL decision layer, replay learning and the statistical method; all static and one-event tables updated to 50 cities; new results sections (perfect judge, uncertain day, learning when, statistical tests, why no Deep RL); warm-start claim corrected; progress table, problems table, conclusion and future work updated; 6 new references (Bertsekas x2, Demšar, Holm, Efron, SciPy). Every number was re-checked against the CSV files, and every citation and cross-reference was checked by script. No LaTeX on this laptop: compile on Overleaf with `docs/End_Sem_Report_Overleaf.zip`.
- **Slides** (`docs/presentation/build_endsem_slides.js` -> `End_Sem_Presentation.pptx`): 15 slides, Times New Roman, at least 24 pt. Speaker notes and `END_SEM_SPEAKER_SCRIPT.md` are generated from `endsem_speaker_notes.json`. About 12:40 of speaking, split A 3:15, B 3:10, C 2:40, D 3:35. PowerPoint 2007 on this laptop could not open the file by automation, so the layout was checked by measuring every text box with Times New Roman font metrics (0 overflows). Open it once in PowerPoint before presenting.
- **Story** (`docs/END_SEM_STORY.md`): the whole project in simple language for all members, including the 4-house example, the existing methods, why plans changed, why no Deep RL, likely questions and the demo script.
