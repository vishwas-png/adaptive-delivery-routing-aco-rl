# Results (mid-sem, PRELIMINARY, SIMULATED)

Every number here is copied from `results/*.csv`, which the scripts in `experiments/` produce. Run `python main.py` to regenerate everything.
All cities are synthetic (seeded). Times are simulated travel minutes.

---

## Experiment 1: Static routing (nothing changes)
`python -m experiments.run_static` → `results/static_summary.csv`

### 8 stops, 10 cities (true optimum known from Held-Karp)
| Method | Mean route (min) | Avg % above optimum | Worst % above optimum | Cities where it found the optimum |
|---|---|---|---|---|
| Nearest-Neighbour | 66.68 ± 7.37 | 9.43% | 28.09% | – |
| NN + 2-opt | 62.20 ± 8.00 | 1.65% | 6.45% | – |
| ACO | 61.21 ± 7.65 | 0.07% | 0.66% | 8 / 10 |
| ACO + 2-opt | 61.18 ± 7.71 | 0.00% | 0.00% | 10 / 10 |
| Q-learning (20k episodes) | 61.18 ± 7.71 | 0.00% | 0.00% | 10 / 10 |

### 20 stops, 10 cities (optimum too expensive to compute)
| Method | Mean route (min) |
|---|---|
| Nearest-Neighbour | 109.66 ± 14.63 |
| NN + 2-opt | 98.16 ± 9.24 |
| ACO | 95.87 ± 8.53 |
| ACO + 2-opt | 95.08 ± 7.56 |

ACO vs NN + 2-opt, city by city: ACO better in 6, tie in 2, worse in 2.

**What this means:** the greedy baseline leaves about 10% on the table. ACO closes almost all of that gap. On small cities Q-learning also finds the optimum, but it needs about 8× more compute time than ACO (1.29 s vs 0.15 s; runtimes are indicative only, see ERRORS P9), and it cannot be run at 20 stops (see Experiment 2).

Figures: `02_static_routes_seed0.png`, `03_aco_convergence_seed0.png`, `04_aco_pheromone_evolution_seed0.png`, `05_static_gap_small.png`, `06_static_cost_medium.png`.

---

## Experiment 2: Q-learning (tabular RL), preliminary
`python -m experiments.run_rl`

### (a) Training curve, 8 stops, seed 0
The learned route is 65.71 min, which equals the optimum (65.71). The Q-table has 18,432 entries. The greedy route reaches the optimum at around 6,000 episodes (figure `07_rl_training_curve_seed0.png`; the sudden jump is explained in ERRORS P3).

### (b) How many episodes are needed? (5 cities each; "optimal" = number of cities where the optimum was found)
| Stops \ episodes | 2k | 5k | 10k | 20k | 40k | 60k |
|---|---|---|---|---|---|---|
| 6 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| 8 | 0/5 (49%) | 0/5 (36%) | 5/5 | 5/5 | 5/5 | 5/5 |
| 10 | 0/5 (63%) | 0/5 (67%) | 0/5 (72%) | 0/5 (68%) | 5/5 | 5/5 |

The percentage in brackets is the average gap to the optimum when the optimum was not found.

### (c) State explosion, states = (stops + 1) × 2^stops
| Stops | 8 | 10 | 12 | 15 | 20 |
|---|---|---|---|---|---|
| States | 2,304 | 11,264 | 53,248 | 524,288 | 22,020,096 |

**What this means:** tabular Q-learning *can* learn optimal delivery orders, but the training it needs grows very fast with the number of stops. This measured limit is why RL stays a small-scale prototype at mid-sem. Figure: `08_rl_state_explosion.png`.

---

## Experiment 3: Dynamic routing (traffic jam + new order while driving)
`python -m experiments.run_dynamic` → `results/dynamic_summary.csv`

Scenario: the morning ACO plan is followed for 5 stops (8 stops in the 25-stop setting). Then a traffic jam (roads 3× slower within 1 km) appears on the road ahead, and one new order arrives. Each strategy then finishes the round from the van's current stop.

### 15 stops, 10 cities
| Strategy | Total time (min) | Saved vs no re-plan (min) | Best in (of 10) | Worse than no re-plan in (of 10) | Re-plan time |
|---|---|---|---|---|---|
| no_replan | 105.33 ± 16.67 | 0 | 2 | – | 0 |
| reroute_roads_only | 101.33 ± 18.55 | 4.01 ± 4.29 | 6 | 0 | ~0 |
| nn_2opt | 99.76 ± 18.69 | 5.57 ± 5.68 | 8 | 0 | ~0 |
| aco_cold_30 | 100.02 ± 19.93 | 5.31 ± 7.34 | 6 | 2 | 0.06 s |
| **aco_warm_30** | **99.72 ± 18.86** | **5.61 ± 6.28** | 7 | 1 | 0.06 s |
| aco_cold_100 | 100.02 ± 19.93 | 5.31 ± 7.34 | 6 | 2 | 0.20 s |
| *(true optimum, reference)* | *99.20* | | | | |

### 25 stops, 10 cities
| Strategy | Total time (min) | Saved vs no re-plan (min) | Best in (of 10) | Worse than no re-plan in (of 10) | Re-plan time |
|---|---|---|---|---|---|
| no_replan | 155.56 ± 25.95 | 0 | 3 | – | 0 |
| reroute_roads_only | 151.25 ± 24.91 | 4.31 ± 4.34 | 7 | 0 | ~0 |
| nn_2opt | 153.47 ± 25.44 | 2.08 ± 8.15 | 4 | 4 | ~0 |
| aco_cold_30 | 152.88 ± 28.73 | 2.68 ± 6.88 | 4 | 3 | 0.10 s |
| **aco_warm_30** | **150.86 ± 25.28** | **4.70 ± 5.06** | 7 | 1 | 0.10 s |
| aco_cold_100 | 152.83 ± 28.72 | 2.73 ± 6.86 | 4 | 3 | 0.33 s |

Warm ACO vs cold ACO (30 iterations), city by city: at 15 stops, better 2, tie 6, worse 2. At 25 stops, better 4, tie 5, worse 1.

**What this means (carefully):**
1. **Adapting helps.** Every re-planning strategy saves time on average compared with ignoring the change.
2. **Re-planning from scratch is risky.** At 25 stops, NN + 2-opt and cold ACO were worse than doing nothing on 3–4 of 10 cities, because they throw away a good morning plan.
3. **Warm-started ACO (memory + partial reset) had the best average in both settings** and was worse than doing nothing on only 1 of 10 cities. **However, the spread is large, and at 15 stops warm vs cold is 2 better / 6 tie / 2 worse, so we do NOT claim a statistically significant advantage.** More cities and a statistical test are needed.
4. At 15 stops the best strategies are within about 0.5 min of the true optimum (99.20).

Figures: `09_dynamic_saved_15.png`, `10_dynamic_saved_25.png`, `11_dynamic_before_after_seed0.png`.

---

## Limitations (say these before the professor does)
- The city is synthetic (an 8×8 or 10×10 grid), not a real map.
- There is one van, with no capacity limits or time windows.
- Events are noticed only when the van is at a stop.
- Q-learning is tabular and limited to about 10 stops. It is not yet connected to ACO.
- ACO parameters are textbook values and were not tuned.
- 10 seeds per setting, and no significance test yet.
- Runtimes were measured on a laptop with other programs running, so they are indicative only.

## Next steps (after mid-sem, brief)
Connect RL with ACO (hybrid); scale RL beyond about 10 stops (a function approximator such as DQN); add more realistic constraints and larger or real-map cities; run more seeds with statistical tests.
