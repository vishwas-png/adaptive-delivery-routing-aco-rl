# Errors and problems we faced (and how we fixed them)

This is an honest record. Most of our problems were not crashes. The code ran, but the results were wrong or unconvincing, and working out *why* taught us the most. Every number below came from a real run during the build (27 Sep 2026).

Each entry lists: **symptom → how we noticed → root cause → fix → lesson (what to say in the viva).**

---

### P1. Q-learning gave terrible routes (8 stops)
- **Symptom:** the first training runs (learning rate 0.1, 20,000 episodes) produced routes much worse than even the simple baseline:

  | seed | Q-learning | true optimum | NN + 2-opt |
  |---|---|---|---|
  | 0 | 121.62 min | 65.71 | 65.71 |
  | 1 | 65.35 | 46.68 | 46.68 |
  | 2 | 89.03 | 57.38 | 59.64 |
- **How we noticed:** we compared every algorithm against the exact optimum (Held-Karp). Without that reference we might have believed the RL result.
- **Root cause:** the learning rate (0.1) was too small. Each update moves a Q-value only 10% of the way toward its new target. The information "this path is good" has to travel back through 9 steps, so 20,000 episodes were not enough.
- **Fix:** we tested 4 settings on 5 seeds. With learning rate 0.5 or 1.0, the optimum was found on 5/5 seeds. We chose **0.5**. This is safe because our city is *deterministic*: the same action always gives the same travel time, so there is no noise to average out. The reasoning is written as a comment in `rl/q_learning.py`.
- **Lesson:** textbook defaults (α = 0.1) assume noisy environments. Always compare against a known reference.

### P2. Q-learning needs many more episodes as stops increase
- **Symptom:** at 10 stops, 20,000 episodes failed on every seed (gap about 68%), but 40,000 succeeded on every seed.
- **Root cause:** the number of states doubles with every extra stop, (stops + 1) × 2^stops: 8 stops = 2,304 states, 10 stops = 11,264 states. More states need more episodes.
- **What we did:** we did not hide this. It became Experiment 2(b) (`results/rl_episode_sweep_summary.csv`) and the "state explosion" figure. This is the measured reason why tabular RL is limited to small problems.
- **Lesson:** "RL works" is only true at a given problem size and training budget.

### P3. The training curve jumps suddenly instead of improving smoothly
- **Symptom:** the greedy route cost moves around between 70 and 135 min for about 6,000 episodes, then jumps straight to the optimum (figure 07).
- **Root cause:** the Q-table starts at 0, while all rewards are negative. A never-tried action (Q = 0) therefore looks *better* than any tried one, which is called "optimistic initialisation". The greedy route keeps picking untried actions until almost all of them have been tried. Then the true values take over.
- **Fix:** this is not a bug; it is expected behaviour, and optimistic initialisation actually encourages exploration. We documented it so we can explain the shape of the curve.

### P4. Re-routing around a traffic jam had zero effect
- **Symptom:** in the first dynamic experiment, `reroute_roads_only` gave exactly the same time as `no_replan` on every seed.
- **Root cause:** we had placed the jam *centred on a delivery stop*. If the jam is at the customer's door, every road into that stop is slow, so no strategy can avoid it.
- **Fix:** the jam is now placed in the middle of the road the van is about to take (radius 1 km). This is realistic: jams happen on roads, not only at destinations. The reason is written in `simulation/runner.py`.
- **Lesson:** the experiment design can hide or create an effect. We state our event design openly.

### P5. Warm-started ACO was WORSE than starting from scratch
- **Symptom:** we reused the morning pheromone after the events. Warm ACO (30 iterations) averaged 101.82 min, while cold ACO averaged 100.02 min (15 stops, 10 seeds).
- **Root cause:** after 100 morning iterations, the pheromone is concentrated on the *old* stop order. After the jam, that order is no longer good, but the ants keep following the strong old trails (stagnation).
- **Fix:** a partial reset, which blends the old pheromone halfway toward the average (`warm_start_pheromone(..., reset_strength=0.5)`). We tested four values:

  | reset_strength | 0.0 | 0.5 | 0.8 | 1.0 |
  |---|---|---|---|---|
  | warm ACO mean (min) | 101.82 | **99.72** | 99.85 | 100.33 |

  This idea comes from published work on ACO for dynamic TSP (Guntsch & Middendorf, 2001, *"Pheromone modification strategies for ant algorithms applied to dynamic TSP"*). We use their idea; we did not invent it.
- **Side note:** reset 1.0 is not identical to a cold start. After a full reset every trail sits at the *average* morning pheromone level, which is much higher than the cold starting value (tau0). New deposits therefore change the probabilities more slowly.
- **Lesson:** memory helps only if you also let it forget.

### P6. Re-planning from scratch is sometimes worse than keeping the old plan
- **Symptom:** in the 25-stop dynamic setting, NN + 2-opt re-planning was *worse* than no re-planning on 4 of 10 seeds, and cold ACO on 3 of 10.
- **Root cause:** the morning plan came from 100 ACO iterations on the full problem, so it is a very good order. A quick heuristic that starts from zero can lose that quality.
- **Why it matters:** this is exactly the argument for warm starting. Warm ACO was worse than no re-planning on only 1 of 10 seeds in each setting.

### P7. macOS `sed` silently ignored a newline
- **Symptom:** a command-line text replacement (`sed -i '' 's|...|...\n...|'`) did not insert the comment we wanted, and it printed no error.
- **Root cause:** macOS ships BSD `sed`, which does not turn `\n` into a newline in the replacement text (GNU/Linux `sed` does).
- **Fix:** we made the edit with a Python script or an editor instead.
- **Lesson:** Mac and Linux shell tools differ. Keep project scripts in Python.

### P8. Figures that misled or hid information
- **Symptom:** the numbers on the bars were hidden behind the error bars, and in the before/after map the "old plan" line was drawn on top of the "already driven" line.
- **Fix:** values are now printed at the foot of each bar, bars always start at 0 (a cut y-axis makes small differences look huge), and the drawing order is: old plan (dashed) → new plan → driven part on top.

### P9. Runtimes are noisy
- **Symptom:** ACO on 20 stops took 2.8 s per run in one full experiment run, but 0.36 s when run alone and in a later re-run.
- **Root cause:** other programs were using the laptop's CPU at the same time.
- **What we do:** runtime numbers are reported as *indicative only*. Our claims are about route quality, not speed.

---

## Things that went right first time (also worth saying)
- Held-Karp exact solver matched brute force on 5/5 test cities (`tests/test_core.py`).
- 2-opt fixed a crossed route correctly in the first self-test (6.0 → 4.0 on a toy square).
- The Dijkstra matrix is symmetric (max difference 3.6e-15, which is floating-point rounding), as expected for two-way roads.
