# Mid-sem demo script and presentation outline

## Before the evaluation (the night before and the morning of)
1. `source .venv/bin/activate && python -m pytest -q`. It should say **8 passed**.
2. `python demo.py`. It should finish in a few seconds and print 6 steps.
3. Open these files in Preview as a **backup** in case the live demo fails:
   `results/figures/demo_1_city.png`, `demo_2_before_after.png`, `03_aco_convergence_seed0.png`, `07_rl_training_curve_seed0.png`, `09_dynamic_saved_15.png`.
4. Increase the terminal font size (Cmd +) so the professors can read the output.
5. Laptop on charger, notifications off (Focus mode), and close other apps.

## Live demo (about 4 minutes, Member D drives; each owner speaks for their step)
| Step | Who speaks | What to run or show | What to say (in your own words) |
|---|---|---|---|
| 1 | A | `python demo.py` → STEP 1, then open `demo_1_city.png` | "This is our simulated city: 64 intersections and about 96 roads, one depot and 15 customers. Dijkstra turns the road map into a 16×16 table of fastest travel times." |
| 2 | A → B | STEP 2 output | "Nearest-neighbour gives 88.2 minutes. 2-opt untangles it to 79.1. ACO, with 20 ants over 100 rounds, gives 80.0 minutes on this city. On average over 10 cities ACO beats NN + 2-opt, but not on every city, and seed 0 is one where it doesn't." *(Be honest; the professor can see the numbers.)* |
| 3 | B | open `03_aco_convergence_seed0.png` and `04_...pheromone...png` | "The blue line is the best route found so far. The heatmap shows pheromone collecting on a few good legs." |
| 4 | D | STEP 3 + STEP 4 | "The van has done 5 deliveries. Now a jam appears on the road ahead and a new order comes in. The city recomputes every travel time." |
| 5 | D | STEP 5 table | "Keeping the old plan costs 100.3 minutes. Re-planning brings it down to 97.2, which is the true optimum for this case. Warm ACO re-uses the morning pheromone with a partial reset." |
| 6 | D | open `demo_2_before_after.png` | "Grey is already driven, red is the jam, orange is the new plan, dashed blue is the old plan it abandoned." |
| 7 | C | open `07_rl_training_curve_seed0.png` and `08_rl_state_explosion.png` | "Our Q-learning driver learns the optimal order for 8 stops after about 6,000 practice rounds. The table size doubles with every extra stop, so this is a small-scale prototype for now." |
| 8 | D | open `09_dynamic_saved_15.png` | "Over 10 cities, every adaptive strategy saves time on average. The spread is large, so this result is preliminary." |

If the professor asks for a different city: run `python demo.py --seed 3` and read out the new table. The numbers will differ, which proves nothing is hard-coded.

## If something breaks
- `ModuleNotFoundError`: you forgot `source .venv/bin/activate`, or you are not in the project folder.
- Anything else: switch to the backup figures and say "here is the output from the same script, run this morning".

---

## Presentation outline (about 15 slides)
1. **Title**: project name, 4 names, guide.
2. **Problem**: a delivery van with many stops; the world changes during the day.
3. **Motivation**: last-mile delivery costs; traffic and new orders are normal, not rare.
4. **Existing approaches**: shortest path (Dijkstra, which covers only A→B), TSP/VRP heuristics (NN, 2-opt), metaheuristics (ACO), RL for routing.
5. **Limitations**: static plans ignore change; re-planning from scratch throws away good work; tabular RL does not scale.
6. **Proposed system**: city simulator → planner (ACO / baselines / Q-learning) → event → re-plan from the current position.
7. **Architecture diagram**: copy the diagram from the learning files, Part 1.
8. **Environment**: synthetic seeded city, travel-time matrix via Dijkstra (figure 01).
9. **Baselines**: NN, 2-opt, Held-Karp as the optimum reference.
10. **ACO**: how it works, convergence plus pheromone figures (03, 04).
11. **Q-learning**: state / action / reward, training curve, state explosion (07, 08). Mark it **Preliminary**.
12. **Dynamic re-planning**: two events, 6 strategies, before/after figure (11).
13. **Results**: the static table (8 stops) plus the dynamic 15-stop table, marked "simulated, preliminary".
14. **Problems we faced**: 3 best items from ERRORS_AND_PROBLEMS (P1 learning rate, P4 jam placement, P5 warm start).
15. **Limitations + status**: Stages 1–5 done, 6–8 remaining (one line each). **Conclusion.**

Rule for the slides: every number on a slide must appear in `docs/RESULTS.md`.
