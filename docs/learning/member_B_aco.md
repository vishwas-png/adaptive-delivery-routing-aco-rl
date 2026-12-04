# Learning Guide: Member B, Ant Colony Optimization (The Ant Keeper)

**Project:** Adaptive Route Planning for Dynamic Delivery Systems using ACO and RL (mid-sem, Stages 1–5)
**Member name:** ____________________

**How to use this file**
1. Read **Part 1** (the whole project, simple words). It is the same in all 4 files, and everyone must know it.
2. Read **Part 2** (your part, in depth). Run every command it shows, open the files it mentions, and look at the lines it points to.
3. Read **Part 3** (why we did it this way) and **Part 4** (your slides in the presentation). It explains every decision and every problem we faced, with real numbers. This is what professors probe most.
4. Answer the viva questions **aloud, in your own words**, without reading. Then swap files with a teammate and quiz each other.
5. Numbers in this file are copied from `results/*.csv` and `docs/RESULTS.md`. All data is **simulated**.

---

# PART 1: THE WHOLE PROJECT IN SIMPLE WORDS (same in all 4 files)

> Read Part 1 even if you only care about your own part. In the viva, **any** of us can be asked about **any** part at a basic level.

## 1.1 The problem, told as a real story

Think of **Raju, a delivery rider for Amazon/Flipkart** in a city. Every morning he leaves the warehouse (the **depot**) with 15 parcels. He must reach all 15 houses (the **stops**) and come back. His company pays for fuel and time, so he wants the **fastest round trip**.

Two things make his day hard:
1. **Order matters.** He has 15 houses. The number of possible visiting orders is 15! ≈ **1.3 trillion**. He cannot try them all.
2. **The world changes while he is driving.** At 11 am there is a **traffic jam** on MG Road, and at 11:05 a **new customer** orders something. His morning plan is now out of date.

Our project builds a computer version of Raju's day and tests different "brains" for planning and re-planning his route.

## 1.2 Why Google Maps is not enough

Google Maps answers: *"What is the fastest way from point A to point B?"* That is the **shortest path problem**, and it is solved by **Dijkstra's algorithm**.

Raju's question is different: *"In what ORDER should I visit 15 houses?"* That is the **Travelling Salesman Problem (TSP)**. With more vans, capacities and so on, it is called the **Vehicle Routing Problem (VRP)**.

So we use both:
- **Dijkstra** works out the fastest travel time between every pair of places (depot + houses). The result is a table, the **cost matrix**.
- A **planner** (Nearest-Neighbour, 2-opt, ACO or Q-learning) then decides the **order**, using that table.

> One-line viva answer: *"Dijkstra tells us how to go from one stop to the next; our planners decide which stop comes next."*

## 1.3 What "dynamic" and "adaptive" mean in our project
- **Static:** nothing changes after planning. You plan once in the morning and you are done.
- **Dynamic:** things change *during* the delivery. We simulate exactly 2 changes:
  1. **Traffic spike:** roads in one area become 3× slower (like an accident or a rally).
  2. **New order:** one new customer is added mid-route.
- **Adaptive:** when a change happens, the system **re-plans from where the van is right now**, using the new travel times, instead of blindly following the old plan.

## 1.4 The 4 "brains" (planners) we compare

| Planner | Real-world picture | Clever? | Speed |
|---|---|---|---|
| **Nearest-Neighbour (NN)** | "Always go to the closest house next." What most people would do. | Greedy, often leaves a long last trip | instant |
| **2-opt** | Look at your route on a map; wherever two lines cross, untangle them. | Fixes obvious mistakes | instant |
| **Ant Colony Optimization (ACO)** | 20 riders each try a route; good roads get "marked"; next day more riders follow the marks. | Learns *during* the search | fraction of a second |
| **Q-learning (RL)** | A new rider practises thousands of days and remembers "from here, going there next was good". | Learns from experience | seconds, only for small cities |

We also compute the **true best route** (the *optimum*) with an exact method called **Held-Karp**, but only for small cities (12 stops or fewer). It is a **measuring stick**, not part of our system.

## 1.5 System architecture

```
                 ┌─────────────────────────────────────────┐
                 │  environment/city.py  (SIMULATED CITY)   │
                 │  roads + traffic + depot + stops         │
                 │  Dijkstra ──► cost matrix (minutes)      │
                 └───────────────┬─────────────────────────┘
                                 │ cost matrix
          ┌──────────────────────┼──────────────────────────┐
          ▼                      ▼                          ▼
  baseline/ (NN, 2-opt,   aco/ant_colony.py          rl/q_learning.py
  Held-Karp = reference)  (ACO + pheromone memory)   (Q-table driver, small cities)
          │                      │                          │
          └──────────┬───────────┘                          │
                     ▼                                      │
     simulation/runner.py   (THE DAY)                       │
     1. morning plan (ACO)                                  │
     2. drive some stops                                    │
     3. simulation/events.py: traffic spike + new order     │
        ──► city recomputes Dijkstra                        │
     4. re-plan from the current stop (6 strategies)        │
     5. measure total time                                  │
                     │                                      │
                     ▼                                      ▼
     experiments/ (10 random cities each) ──► results/*.csv ──► visualization/plots.py ──► figures
     demo.py = one narrated day for the live demo
```

## 1.6 The Journey of Parcel #42 (who built what)

- **Chapter 1, The Cartographer (Member A: Environment & Baselines).** Before any parcel moves, someone must draw the city. Member A's code builds the roads, puts in traffic, picks the depot and houses, and uses Dijkstra to make the travel-time table. Then A sends the first van the "obvious" way: nearest-neighbour, untangled with 2-opt. That is the score everyone else must beat. A also owns the "true best" measuring stick (Held-Karp).
- **Chapter 2, The Ant Keeper (Member B: ACO).** B releases 20 virtual ants. Each ant builds a full route, preferring legs that are short *and* legs that earlier good routes used (pheromone). Pheromone slowly evaporates so bad choices are forgotten. After 100 rounds the colony settles on a very good route.
- **Chapter 3, The Apprentice Driver (Member C: Q-learning).** C trains a driver who knows nothing. The driver tries random orders, gets "punished" by the minutes spent, and fills a big table of "how good is going to stop X from here". After enough practice he drives the optimal route for small cities. C also shows *why* this table becomes impossibly big for large cities.
- **Chapter 4, The Dispatcher (Member D: Dynamic events, integration, experiments, demo).** Halfway through the day, D's code creates a traffic jam on the road ahead and a new order. The van re-plans from where it stands, using 6 different strategies, and D measures which strategy finishes the day fastest over 10 different cities. D also produces all the tables, figures and the live demo.

## 1.7 Headline results (all simulated, preliminary)
- **Small city (8 stops):** Nearest-Neighbour is on average **9.4%** worse than the best possible route; NN + 2-opt is **1.6%** worse; ACO is **0.07%** worse; ACO + 2-opt and Q-learning found the best route in all 10 cities.
- **Medium city (20 stops):** average route time is 109.7 min (NN), 98.2 (NN + 2-opt), 95.9 (ACO) and 95.1 (ACO + 2-opt).
- **Q-learning** needs much more practice as the city grows: 8 stops needs about 10,000 practice runs, 10 stops about 40,000. The table size doubles with every extra stop.
- **Dynamic (jam + new order):** every re-planning strategy saves time on average (about 2–6 minutes). ACO that **remembers** its morning pheromone, with a partial reset, had the best average and was rarely worse than doing nothing. Because the spread between cities is large, we call this **preliminary**.

## 1.8 Honesty checklist (memorise this)
- ✅ Real, working code; every number comes from `experiments/` and is saved in `results/`.
- ⚠️ **Simulated:** the city, the traffic and the orders are all generated by our code (seeded, so they can be reproduced).
- ⚠️ **Preliminary:** Q-learning works only on small cities (10 stops or fewer); dynamic results use 10 cities with no statistical test yet.
- ❌ **Not done yet (after mid-sem):** combining RL with ACO, a larger-scale RL method, multiple vans/capacities/time windows, real maps.

## 1.9 Where we are (8-stage plan)
| # | Stage | Status |
|---|---|---|
| 1 | Setup & problem definition | ✅ |
| 2 | Simulated city (environment) | ✅ |
| 3 | Baselines (NN, 2-opt, exact reference) | ✅ |
| 4 | ACO | ✅ |
| 5 | Dynamic events + re-planning; Q-learning prototype | ✅ (RL small-scale) |
| 6 | Hybrid ACO + RL | after mid-sem |
| 7 | Scale-up & bigger experiments | after mid-sem |
| 8 | Final system & report | after mid-sem |

## 1.10 Mini-glossary
| Word | Plain meaning |
|---|---|
| Graph | dots (intersections) connected by lines (roads) |
| Node / edge | an intersection / a road segment |
| Depot | warehouse where the van starts and ends |
| Cost matrix | table: row = from, column = to, value = fastest minutes |
| Route | the visiting order, e.g. Depot → 3 → 1 → 2 → Depot |
| Heuristic | a quick rule of thumb that is usually good but not guaranteed best |
| Optimum | the truly best possible route |
| Gap to optimum | how many % worse than the best |
| Seed | the number that fixes the "randomness", so the same seed gives the same city |
| Pheromone | ACO's memory of which legs were part of good routes |
| Q-value | RL's score for "in this situation, doing this action" |
| Episode | one full practice day for the RL driver |

## 1.11 Five questions ANY of us must answer
1. **What is your project in one line?** *We plan and re-plan the delivery order for a van in a simulated city whose traffic and orders change during the day, comparing classical heuristics, Ant Colony Optimization and Q-learning.*
2. **Why not just Dijkstra?** Dijkstra gives the fastest path between two points. We must decide the order of many points (TSP). We use Dijkstra inside, to build the travel-time table.
3. **What is dynamic in your system?** A traffic jam on the road ahead and a new order, both happening while the van is driving. We re-plan from the van's current stop.
4. **Is your data real?** No. It is a synthetic, seeded city. We chose this so we can control events and repeat every experiment exactly. Real maps are future work.
5. **What is done and what is left?** Stages 1–5 are done: city, baselines, ACO, dynamic re-planning, and a small-scale Q-learning prototype. Left: combining RL with ACO, scaling up, and more realistic constraints.

---

# PART 2: MEMBER B DEEP DIVE (Ant Colony Optimization, "The Ant Keeper")

**You own:** `aco/ant_colony.py`, and the warm-start idea used in `simulation/runner.py` (`warm_start_pheromone`).
**You must explain deeply:** ants, pheromone, heuristic (closeness), α, β, ρ, the choice probability, evaporation, deposit, the elitist deposit, convergence, stagnation, and warm starts.
**Study time:** about 3–4 hours.

## B1. The real ants story

Real ants looking for sugar walk around almost randomly. When one finds food, it walks back leaving a chemical trail called **pheromone**. Other ants **prefer** paths with more pheromone.

The clever part: on a **short** path, an ant goes and returns faster, so it lays pheromone **more often**. The short path's smell grows faster, more ants choose it, and it grows even faster. Meanwhile pheromone **evaporates**, so long, unused paths fade away. Nobody is in charge, yet the colony finds the shortest path. This is called **emergent behaviour**.

**Delivery version:** imagine 20 new delivery riders on day 1, each trying a random-ish route. In the evening, the roads (legs) used by the fastest riders get marked with chalk. The next day every rider prefers chalk-marked legs *and* nearby houses. Old chalk slowly fades in the rain. After a few weeks, everyone follows almost the same very good route.

## B2. Mapping every ACO word to our project

| ACO word | In our delivery problem | In our code |
|---|---|---|
| Ant | one virtual rider building one complete route | `_build_route()` |
| Colony | 20 ants per iteration | `n_ants=20` |
| Iteration | one "day": all 20 ants build routes, then pheromone is updated | loop at line 64, `n_iterations=100` |
| Pheromone τ[i,j] | learned "goodness" of driving directly from location i to j, a memory of good past routes | `pheromone` (n×n matrix) |
| Heuristic η[i,j] | common sense: closer is better, η = 1 / travel time | `closeness` (line 49) |
| α (alpha) | how much ants trust memory (pheromone) | `alpha=1.0` |
| β (beta) | how much ants trust closeness | `beta=3.0` |
| ρ (rho) | evaporation: fraction of pheromone that fades each iteration | `rho=0.3` |
| Deposit | good routes add pheromone to the legs they used | `_deposit()` |
| Elitist deposit | the best route found so far gets an extra bonus | `elitist_weight=2.0` |

**Pheromone is NOT an abstract formula.** τ[3, 7] is simply a number in a 16×16 table that says *"routes that went directly from stop 3 to stop 7 have tended to be short."*

## B3. How an ant chooses the next stop

The ant is at stop i. For each **unvisited** stop j it computes an attractiveness score:

```
attractiveness(j) = τ[i,j]^α × η[i,j]^β          where η[i,j] = 1 / cost[i,j]
P(i → j) = attractiveness(j) / sum of attractiveness over all unvisited stops
```
Then it **rolls a weighted die** (line 100, `rng.choice(..., p=probabilities)`).

**Worked example.** The ant is at the depot and has 3 unvisited stops:

| stop | travel time | η = 1/time | η³ (β = 3) | τ | τ¹ × η³ | probability |
|---|---|---|---|---|---|---|
| A | 2 min | 0.5 | 0.125 | 1 | 0.125 | **0.72** |
| B | 4 min | 0.25 | 0.0156 | 2 | 0.031 | 0.18 |
| C | 5 min | 0.2 | 0.008 | 2 | 0.016 | 0.09 |

A is closest, so it is most likely. But B and C still have a chance. **That chance is exploration.** Later, if routes through B turn out to be great, τ for B grows and B's probability rises.

**What α and β do:**
- β = 0 means the ant ignores distance and uses memory only. It learns slowly at the start.
- α = 0 means the ant ignores memory. It is just a randomised nearest-neighbour and never learns.
- **Large β** (we use 3) makes ants strongly prefer close stops. This is good for travel-time problems.

**Exploration vs exploitation:** choosing randomly *in proportion to* the score means ants mostly exploit what looks good but sometimes explore. Evaporation also helps exploration, because old beliefs fade.

## B4. Updating pheromone after each iteration (lines 73–81)

```python
pheromone *= (1 - rho)                              # 1) evaporation: 30% of every trail fades
for route, cost in all_ants:                        # 2) deposit
    add 1/cost on every leg of that route           #    short route = more pheromone
add elitist_weight/best_cost on best-so-far route   # 3) elitist bonus
pheromone = max(pheromone, tiny floor)              # 4) never exactly zero
```
- **Why 1/cost?** A 50-minute route deposits 0.02 per leg and a 100-minute route deposits 0.01. Better routes shout louder.
- **Why evaporate?** Without it, early (random, bad) choices would stay strong forever. Evaporation is **forgetting**.
- **Why elitist?** It makes sure the best route ever found keeps getting reinforced, so the colony converges faster.
- **Why a floor?** If a leg's pheromone hit 0, its probability would be 0 forever and that leg could never be tried again.
- Pheromone is added in **both directions** (τ[i,j] and τ[j,i]) because roads are two-way.

**Starting pheromone (cold start, line 54):** τ0 = 1 / (n × rough route cost), the same everywhere. At the beginning every leg is equally trusted, so the ants rely mainly on closeness.

## B5. Convergence: what our figures show
- `results/figures/03_aco_convergence_seed0.png` (20 stops):
  - The **blue line** (best so far) drops from 119 to about 99.8 within 2 iterations, then to **98.4** at around iteration 13, and stays there. It is below NN (120.5) and slightly below NN + 2-opt (99.0).
  - The **green line** (average ant) falls from about 139 to about 105. Ants keep exploring, so the average never equals the best. **That is healthy.**
- `04_aco_pheromone_evolution_seed0.png`: at iteration 1 the heatmap is noisy. By iterations 50 and 100, only a few dark cells remain, one or two per row. The colony "agrees" on which leg follows which stop.
- **Convergence** means the best cost stops improving and pheromone concentrates on one route.
- **Stagnation** is the danger: converging too early on a *non-optimal* route. Evaporation, exploration and the pheromone floor fight it.

## B6. Results (from `results/static_summary.csv`)
| | 8 stops: avg % above optimum | 8 stops: optimum found | 20 stops: mean min |
|---|---|---|---|
| NN | 9.43% | – | 109.66 |
| NN + 2-opt | 1.65% | – | 98.16 |
| **ACO** | **0.07%** | 8/10 | **95.87** |
| **ACO + 2-opt** | **0.00%** | 10/10 | **95.08** |

- 20 stops, city by city: ACO beats NN + 2-opt in 6, ties in 2, loses in 2. **ACO is not always better. Say this honestly.**
- ACO + 2-opt = ACO's best route, then polished by 2-opt. This is a common combination in the literature ("ACO with local search").
- Time: about 0.15 s (8 stops) and 0.38 s (20 stops) per run, with 20 ants × 100 iterations.

## B7. Warm start: ACO's memory in a changing world (dynamic part)

**Real world:** your riders spent the morning learning great routes (the chalk marks). At 11 am there is a jam and a new order. Should you **wipe all the chalk** and start from zero (cold start), or **keep it** (warm start)?

- **Keep everything (reset 0):** we measured this was **worse** than a cold start (101.82 vs 100.02 min, 15 stops, 10 cities). The old trails pull ants back to the old order, which runs through the jam. The colony gets **stuck** (stagnation).
- **Partial reset (our choice, 0.5):** blend each trail halfway toward the average: `new = 0.5 × old + 0.5 × average` (`simulation/runner.py`, `warm_start_pheromone`, line 59). Strong trails stay somewhat stronger, but the ants are free to explore again. Result: **99.72 min**, the best of the ACO variants at 15 stops.
- The new customer has no history, so its row and column get the **average** pheromone.
- This idea is from published work (Guntsch & Middendorf, 2001, pheromone modification strategies for dynamic TSP). **We applied it; we did not invent it.**

**Dynamic results for ACO (from `docs/RESULTS.md`):**
| | 15 stops: saved vs no re-plan | 25 stops: saved | worse than no re-plan (15 / 25 stops) |
|---|---|---|---|
| ACO cold, 30 iterations | 5.31 min | 2.68 min | 2 / 3 cities |
| **ACO warm, 30 iterations** | **5.61 min** | **4.70 min** | **1 / 1 city** |
| ACO cold, 100 iterations | 5.31 min | 2.73 min | 2 / 3 cities |

Honest reading: warm is best on average and safest, but warm vs cold is 2 better / 6 tie / 2 worse at 15 stops. **We do not claim it is significantly better yet.**

## B8. Run it yourself
```bash
source .venv/bin/activate
python -c "
from environment.city import City
from aco.ant_colony import AntColony
from utils.metrics import route_cost
M = City(n_stops=20, seed=0).cost_matrix
colony = AntColony(seed=0)
route = colony.solve(M)
print('best', round(route_cost(route, M), 2))
print('best after iters 1, 10, 50, 100:', [round(colony.best_cost_history[i], 1) for i in (0, 9, 49, 99)])
for beta in (0, 1, 3, 5):
    r = AntColony(beta=beta, seed=0).solve(M); print('beta', beta, round(route_cost(r, M), 2))
"
```
Try changing `rho` (0.05 vs 0.9) and `n_ants` to *see* the effect of each parameter. This is the best way to prepare for "what if" questions.

## B9. Viva questions for Member B

### Basic
**Q1. What is pheromone in your project?**
- *Ideal:* "A number for each pair of locations i→j, stored in an n×n matrix. It's high if short routes have often driven directly from i to j. It's the colony's memory."
- *Wrong:* "A chemical" (only in real ants), or "the distance".
- *Follow-up:* "How is it different from the heuristic?" The heuristic (1/travel time) is fixed common sense. Pheromone is *learned* during the search.

**Q2. How does an ant choose the next stop?**
- *Ideal:* "Probability proportional to τ^α × (1/cost)^β over the unvisited stops, then a random draw. Good and close stops are likely, but not certain."
- *Follow-up:* "Why random? Why not always the best?" Always-best means no exploration, which is just a nearest-neighbour with memory, and it gets stuck.

**Q3. What is evaporation and why is it needed?**
- *Ideal:* "Each iteration all pheromone is multiplied by (1−ρ) = 0.7. It forgets old, possibly bad information and prevents early random choices from dominating."
- *Follow-up:* "What if ρ = 0? What if ρ = 1?" With ρ = 0 there is no forgetting, so it converges early and stagnates. With ρ = 1 all memory is erased every iteration, so there is no learning.

**Q4. What are your parameter values?**
- *Ideal:* "20 ants, 100 iterations, α = 1, β = 3, ρ = 0.3, elitist weight 2. These are standard textbook values; we did not tune them heavily."

### Intermediate
**Q5. What do α and β control?**
- *Ideal:* "The balance between memory and greed. A higher β makes ants more greedy toward close stops, and a higher α makes them follow the crowd more."

**Q6. How do you know ACO converged?**
- *Ideal:* "The best-so-far curve flattens. In seed 0 with 20 stops it was flat from about iteration 13. The pheromone heatmap becomes sparse, with one or two strong legs per row."
- *Follow-up:* "Is converged the same as optimal?" No. On 8 stops it converged to a non-optimal route in 2 of 10 cities.

**Q7. Why does ACO sometimes lose to NN + 2-opt?**
- *Ideal:* "ACO is stochastic and we didn't add local search inside it. With limited iterations it can settle in a local optimum. Adding 2-opt afterwards (ACO + 2-opt) fixes most of this: 0% gap on 8 stops."

**Q8. What is the elitist deposit?**
- *Ideal:* "An extra 2/best_cost of pheromone on the best route found so far, every iteration. It speeds up convergence by constantly reinforcing the best-known answer."

### Difficult
**Q9. Why did the naive warm start perform worse, and how did you fix it?**
- *Ideal:* "The morning pheromone was concentrated on the old order, which now goes through the jam, so the ants stagnated. We blend it 50% toward the average, which is a partial reset from the dynamic-ACO literature. That changed the result from 101.82 to 99.72 min on average."
- *Follow-up:* "Why is reset = 1.0 not the same as cold?" After the reset every trail equals the *average morning* level, which is much bigger than τ0. New deposits then change the probabilities more slowly.

**Q10. What is the time complexity of your ACO?**
- *Ideal:* "Iterations × ants × n² roughly: each ant makes n choices, and each choice looks at up to n candidates. With 100 × 20 × 20² that's about 800k operations, under half a second."

**Q11. Is ACO guaranteed to find the optimum?**
- *Ideal:* "No. It is a metaheuristic. Some ACO variants have theoretical convergence proofs in the limit of infinite time, but in practice there is no guarantee. That's why we measure the gap against Held-Karp."

### Implementation-specific
**Q12. Where is the probability computed?**
- *Ideal:* "`aco/ant_colony.py` lines 97–99: attractiveness = τ^α × closeness^β over candidates, divided by the sum. Line 100 draws the next stop."

**Q13. Why add 1e-9 to the cost matrix before dividing?**
- *Ideal:* "The diagonal is 0 (the cost from a place to itself), so dividing by zero would give infinity. Ants never actually choose the diagonal, but it avoids warnings and NaN values."

**Q14. What does `snapshot_iterations` do?**
- *Ideal:* "It stores copies of the pheromone matrix at chosen iterations, only for plotting the heatmap figure."

**Q15. How does the warm start get the pheromone of the morning?**
- *Ideal:* "After `solve()` the colony keeps `self.pheromone`. The runner takes `morning_colony.pheromone`, blends and pads it for the new order, and passes it as `initial_pheromone` to a new colony."


---

# PART 3: WHY WE DID IT THIS WAY (the story behind every decision)

> Professors rarely ask "what is ACO?". They ask **"why did you do it like that?"** and **"what went wrong?"**. This part answers those questions.
> Every item follows the same pattern:
> **Situation → Problem → What we considered → What we chose, and why → What changed (real numbers) → How to say it in the viva.**
> Part 3A is the same in all 4 files, because everyone must know the big decisions. Part 3B is about your own part.

## 3A. The big decisions of the whole project (everyone must know these)

### D1. Why we treat it as "visit all stops in the best order" (TSP) and not "shortest path"
- **Situation:** the project title says "route planning". The first idea most people have is "use Dijkstra or A*, like Google Maps".
- **Problem:** Google Maps answers "fastest way from **A to B**". A delivery rider with 15 parcels has a different question: "**in which order** do I visit 15 houses?" Dijkstra can't answer that. It doesn't choose an order.
- **What we chose:** two layers.
  1. **Dijkstra** works out the fastest time between every pair of places. That gives the travel-time table.
  2. A **planner** (NN, 2-opt, ACO, Q-learning) chooses the order using that table.
- **Real-world picture:** Dijkstra is the rider's phone map for each single trip. The planner is the rider deciding the order of the day's deliveries.
- **Viva line:** *"Dijkstra tells us how to go from one stop to the next; our planners decide which stop comes next."*

### D2. Why a simulated city and not real data
- **Situation:** we wanted real delivery data with traffic changes and new orders arriving mid-route.
- **Problem:** no public dataset gives us *live traffic changes + mid-route new orders + the ability to repeat the exact same day*. We also had only about 3 days before mid-sem.
- **Options considered:**
  - Public benchmark files (TSPLIB): static only, with no traffic and no events.
  - Real maps (OpenStreetMap): real roads, but no control over when a jam happens, and much more setup work.
  - **A simulated city: full control and repeatable.** ✅
- **Why:** to *test adaptation*, we must create the same jam at the same moment for every method. That is only possible in a simulator. We use a **seed**, like a video-game level number, so city #3 is always exactly the same city.
- **What it costs us:** results are **simulated**, and we must say that openly. Real maps are future work.
- **Viva line:** *"We chose a seeded simulator so every method faces the identical city and identical events, which makes the comparison fair and repeatable."*

### D3. Why we built a "dumb" baseline first
- **Problem:** "ACO takes 95 minutes" means nothing on its own. Is that good or bad?
- **What we chose:** Nearest-Neighbour (what a normal rider would do) and 2-opt (the standard quick fix). Every smart method must beat these.
- **Real-world picture:** before claiming a new diet works, you compare it with people who didn't follow it.
- **What it gave us:** NN is 9.43% above the best route on average, and that is the number ACO has to beat. ACO gets it down to 0.07%.

### D4. Why we also compute the true best route (Held–Karp), even though it's "not part of the system"
- **Problem:** comparing methods only with each other hides how far *all* of them might be from perfect.
- **What we chose:** for small cities (12 stops or fewer), compute the **exact optimum** as a measuring stick and report "% above optimum".
- **Why it mattered, and why this decision saved us:** this measuring stick is how we **caught the Q-learning bug** (see 3B for Member C). Without it, we might have believed a route that was 85% worse than optimal.
- **Viva line:** *"The exact solver is our ruler, not our method. It only works for small cities, but that's enough to validate the heuristics."*

### D5. Why tabular Q-learning and not DQN / PPO
- **Problem:** "RL" usually makes people think of deep learning. But deep RL needs neural networks, many settings, GPUs and days of debugging.
- **What we chose:** a **table** (Q-table). For 10 stops or fewer it fits in memory, trains in seconds, and every number can be checked.
- **The catch we measured:** the table doubles with every extra stop (10 stops gives 11,264 states; 20 stops gives about 22 million). That measurement is our **reason** for DQN after mid-sem. We didn't skip DQN out of laziness; we showed exactly when the table stops working.
- **Viva line:** *"We chose the simplest RL that works at our size, and we measured its limit, which tells us when we'll need DQN."*

### D6. Why exactly two dynamic events (traffic spike + new order)
- **Problem:** "dynamic" can mean many things: road closures, time windows, breakdowns, multiple vans. Doing all of them in 3 days would mean doing all of them badly.
- **What we chose:** the two most common real disruptions in last-mile delivery.
  - A **traffic jam** changes *how long roads take*.
  - A **new order** changes *what must be visited*.

  Together they test both kinds of adaptation.
- **Viva line:** *"One event changes the costs, the other changes the task. Together they cover both kinds of change."*

### D7. Why 10 cities (seeds), mean ± std, and "wins/ties/losses"
- **Problem:** one city can be lucky. On city #0 our ACO morning plan (80.0 min) was actually slightly *worse* than NN + 2-opt (79.1). If we had tested only one city, we could have reached the wrong conclusion in either direction.
- **What we chose:**
  - Every setting is run on **10 different cities**. We report the average and the spread (std).
  - Because the spread is large, we also count city by city who won. This is a **paired** comparison: every method faces the same city.
- **Real-world picture:** you don't judge a cricket batter on one innings.
- **Viva line:** *"Averages hide a lot, so we also compare city by city. That's why we call the warm-ACO advantage preliminary."*

### D8. Why tests and a one-command re-run
- **Problem:** with 4 people and fast changes, one small edit could silently break a result.
- **What we chose:**
  - 8 automated tests (`python -m pytest -q`).
  - `python main.py` regenerates every number and figure.
  - We re-ran everything from scratch and got **identical** results (only the timings changed).
- **Viva line:** *"Every number in our report comes from a script, and anyone can regenerate all of them with one command."*

### The problem timeline (in the order it actually happened)
| # | When | What went wrong | What we did | Whose part |
|---|---|---|---|---|
| P1 | Building Q-learning | Learned routes 30–85% worse than optimal | Learning rate 0.1 → 0.5 | C |
| P2 | Testing 10 stops | Q-learning failed on every city at 20k episodes | Measured how much training is needed and turned it into an experiment | C |
| P3 | First training plot | Curve jumped suddenly instead of improving smoothly | Explained it (optimistic start); not a bug | C |
| P4 | First dynamic test | "Re-route around the jam" had zero effect | Moved the jam from the customer's door onto the road ahead | D |
| P5 | First dynamic test | Reusing ACO's morning memory made it *worse* | Partial pheromone reset (λ = 0.5) | B + D |
| P6 | 25-stop dynamic test | Re-planning from scratch was sometimes worse than doing nothing | Kept it as a key finding; it supports the warm start | D + B |
| P7 | Editing files on the Mac | A Mac command silently did the wrong edit | Used Python for edits instead | everyone |
| P8 | Making figures | Numbers hidden behind error bars; lines drawn in the wrong order | Fixed the plotting code | D |
| P9 | Measuring time | The same run took 0.36 s once and 2.8 s another time | Reported runtimes as "indicative only" | D |

The full details are in `docs/ERRORS_AND_PROBLEMS.md`.

## 3B. Member B: why ACO is built this way, and the problems we hit

### B-1. Why ACO at all (and not just 2-opt)
- **Problem:** 2-opt stops at the first "no single swap helps" point, a local optimum. It still left 1.65% on the table on 8 stops, and it has **no memory** to reuse when the city changes.
- **Why ACO fits our project:** its pheromone table is a **memory of good legs** that survives after the search. When a jam hits, we can reuse that memory instead of starting blind. That is the core of "adaptive".
- **Real-world picture:** an experienced delivery team shares knowledge ("the lane behind the temple is always quick") instead of each rider learning from zero.

### B-2. Why the plain Ant System with an elitist bonus (not ACS or MAX–MIN)
- **Options:** Ant System (the original, simplest), Ant Colony System (extra rules), MAX–MIN Ant System (pheromone limits).
- **What we chose:** Ant System plus two small, well-known additions:
  - an **elitist deposit** (extra pheromone on the best route so far), so it converges faster;
  - a **pheromone floor** (never exactly zero), so no leg becomes impossible.
- **Why:** every line can be explained in the viva, and it was already enough. ACO found the optimum on 8 of 10 small cities and beat NN + 2-opt on 6 of 10 medium cities.
- **Honest note:** α = 1, β = 3, ρ = 0.3, 20 ants and 100 iterations are **standard textbook values, not tuned**. Tuning is future work.

### B-3. Why β = 3 (a strong preference for close stops)
- **Reason:** in delivery, going to a nearby house is usually a good idea. A higher β makes ants "greedier" at the start, when the pheromone is still meaningless, so they find decent routes quickly. You can see this in figure 03: the best route drops from 119 to about 99.8 within 2 iterations.

### B-4. Why a pheromone floor
- **Problem:** after many evaporations, a leg's pheromone can get close to 0. Its choice probability then becomes 0 **forever**, so the colony could never rediscover it, even after a jam makes it the best leg.
- **What we chose:** keep every trail at least 1/1000 of the starting value (`aco/ant_colony.py`, line 81).
- **Real-world picture:** even a road nobody has used for months is still on the map.

### B-5. Why pheromone is added in both directions, and why it's kept after solving
- **Both directions:** roads are two-way, so "3 → 7 was good" also says "7 → 3 is good".
- **Kept after `solve()`:** the colony object remembers its final pheromone. Member D's warm start depends on this.

### B-6. Problem P5: the warm start made things WORSE at first
- **Situation:** after the morning ACO plan, a jam and a new order arrive. Our idea was to re-plan by reusing the morning pheromone, since it is useful memory.
- **What happened (15 stops, 10 cities):** full reuse gave **101.82 min**, *worse* than starting from scratch (**100.02 min**).
- **Why:** after 100 morning iterations, the pheromone was extremely strong on the **old order**, and the old order now runs through the jam. The ants kept following the old trails, so the colony got stuck (stagnation).
- **Real-world picture:** a rider who has done the same route for a year keeps taking the usual road even on the day it's flooded.
- **What we tried:** blend the old memory towards the average, i.e. forget part of it. We tested 4 strengths:

  | Reset strength λ | 0 (keep all) | **0.5** | 0.8 | 1.0 (forget all) |
  |---|---|---|---|---|
  | Warm ACO, mean total (min) | 101.82 | **99.72** | 99.85 | 100.33 |

- **What we chose:** λ = 0.5. It keeps half the memory and frees the ants to explore. We found the same idea in published research (Guntsch & Middendorf, 2001). We applied it; we did not invent it.
- **A puzzle worth understanding:** why is "forget all" (1.0) **not** the same as a cold start (100.02)? After a full reset, every trail sits at the *average morning level*, which is much higher than the cold starting value. New deposits then shift the probabilities more slowly, so learning is slower.
- **Viva line:** *"Memory only helps if you also allow forgetting. A partial reset gave the best of both."*

### B-7. Why we also report "ACO + 2-opt"
- **Problem:** ACO sometimes stopped just short of the best route (optimum found in 8 of 10 small cities).
- **What we chose:** polish ACO's final route with 2-opt. This is a common combination in the literature ("ACO with local search"). It reached the optimum in **10 of 10** small cities, and 95.08 min on the 20-stop cities.

### B-8. Why cold ACO with 100 iterations gave the same result as with 30
- **Observation:** in both dynamic settings, the cold 30- and 100-iteration results were identical.
- **What it tells us:** the colony **converges early**. The remaining gap comes from stagnation, not a lack of time. That is useful: re-planning with 30 iterations is enough and takes about 0.06–0.10 s.

### B-9. Being honest about seed 0 in the demo
- On the demo city (seed 0, 15 stops), the ACO morning plan was **80.0 min**, while NN + 2-opt was **79.1 min**. We show it anyway. ACO wins *on average* (95.87 vs 98.16 on 20 stops) but **not in every city** (6 wins, 2 ties, 2 losses). Hiding this would be dishonest, and a professor may spot it.

### Member B: likely "why" questions
- **"Why not MAX–MIN ACO, which is better?"** → Our simple version was enough for this stage. The pheromone floor gives part of MAX–MIN's protection. A proper comparison is future work.
- **"Why reset only half the pheromone?"** → We measured it: 0.5 gave the lowest mean (99.72), better than full reuse (101.82) and cold (100.02).
- **"Is warm start proven better?"** → Not yet. It is best on average, but against cold ACO it is 2 better / 6 tie / 2 worse (15 stops), so we call it preliminary.

---

# PART 4: YOUR SLIDES IN THE MID-SEM PRESENTATION (Member B: ACO)

> The slides are split by what each of us learned: you present the slides about **your** part. The NSUT rules still say any member can be asked about any slide, so keep Part 1 and Part 3A fresh too.

| Your slide | Time | Revise first |
|---|---|---|
| Slide 5: Technical Background II: ACO and Q-learning (shared with C) | 0:30 + 0:30 | B: B2-B4; C: C2-C4 |
| Slide 6: Literature Survey I: Routing and ACO | 1:00 | B7 (warm start origin); Part 3B B-2, B-6 |
| Slide 9: Work Completed I: Simulator, Baselines and ACO | 1:00 | B5, B6; Part 3B B-7, B-9 (A's baseline numbers: A9) |
| Slide 13: Work to be Completed by End Semester | 0:45 | B6 (pheromone reuse); Part 1.9 |

## Slide 5: Technical Background II: ACO and Q-learning
**What to say (in your own words):** [B, top half] In ACO, 20 virtual ants each build a full route. An ant picks the next stop with probability proportional to pheromone to the power alpha times closeness to the power beta. Pheromone is the memory of legs used by good routes; evaporation rho slowly forgets old choices. [C, bottom half] In Q-learning the driver learns from experience. The state is where he is plus which stops are done, the action is the next stop, and the reward is minus the travel time. After each move the Q-value is nudged towards reward plus the best value of the next state, using the rule shown.

**Your handover line:** [B -> C, mid-slide] Now [C] will explain the Q-learning part. [C at the end] Now [B] will present the literature on routing and ACO.

**Be ready for:**
- B: What is pheromone in your project? (a number per leg i->j, high if good routes used it)
- C: Why negative reward? (RL maximises reward; maximising minus time minimises time)

## Slide 6: Literature Survey I: Routing and ACO
**What to say (in your own words):** Dantzig and Ramser defined the vehicle routing problem in 1959. Croes introduced 2-opt, which we use as a baseline. Dorigo's Ant System and Ant Colony System are the basis of our ACO. Guntsch and Middendorf showed that partially resetting pheromone helps ACO adapt after a change; that is exactly the idea we use for our warm start. The common gap: these works are mostly static or not compared side by side under the same events.

**Your handover line:** Now [C] will cover dynamic routing and reinforcement learning.

**Be ready for:**
- Why the simple Ant System and not MAX-MIN? (B-2: enough at this stage, explainable; the pheromone floor gives part of MMAS's protection)

## Slide 9: Work Completed I: Simulator, Baselines and ACO
**What to say (in your own words):** The simulator, baselines, exact reference and ACO are complete, with 8 automated tests. On 8-stop cities, Nearest-Neighbour is 9.43 percent above the best possible route, 2-opt brings it to 1.65, and ACO to only 0.07 percent; ACO plus 2-opt and Q-learning hit the optimum every time. On 20 stops, ACO is 12.6 percent faster than Nearest-Neighbour, 95.9 versus 109.7 minutes. To be honest, ACO wins on average, not on every city: 6 wins, 2 ties, 2 losses against 2-opt.

**Your handover line:** Now [C] will present the Q-learning results.

**Be ready for:**
- How do you know ACO converged? (B5: best curve flat from about iteration 13)
- Why does ACO sometimes lose to 2-opt? (stochastic, limited iterations; ACO + 2-opt fixes it)

## Slide 13: Work to be Completed by End Semester
**What to say (in your own words):** Stage 6, in October: the hybrid, where learned values guide ACO's pheromone, in the spirit of Ant-Q. Stage 7: scaling the learning part with DQN, more cities and a statistical test. Stage 8, by mid-November: the final integrated system, demo and report. The expected result is a hybrid planner compared against the baselines and ACO, with statistically tested results.

**Your handover line:** [D] will conclude.

**Be ready for:**
- How will RL and ACO be combined? (learned values initialise or bias pheromone, Ant-Q style; to be designed in stage 6)

**Practice tip:** say each slide aloud 3 times without reading, then do one full run with the team and a timer. Your total is about 3:15.


---

# PART 5: END-SEM (Stages 6–8): what changed and what you must know

**First read `docs/END_SEM_STORY.md` from start to end.** It is the whole project in simple language and is the same for all four members. The guide may ask anyone about any slide. Parts 1–4 above describe the mid-sem state (10 cities). Where the numbers differ, the 50-city numbers below and in `docs/RESULTS.md` are the final ones.

## 5.1 The five end-sem facts everyone must be able to say
1. **ACO gives the best routes:** 12.5 min faster than Nearest-Neighbour and 2.5 min faster than NN + 2-opt at 20 stops, over 50 cities (proven).
2. **Re-planning after a jam saves 2.5–4.4 min** (proven). Warm-starting ACO is **not proven** better than a fresh ACO; we corrected the mid-sem claim.
3. **Perfect-judge check:** "try all methods, keep the fastest plan" already equals a perfect judge after a single event, so RL should not pick the method. That is why we built the uncertain day.
4. **Uncertain day:** jams clear at unknown times. Re-planning with one fixed method is a gamble; "try all" saves about 2 min a day (proven).
5. **RL decides *when* to re-plan** (27 situations). Learning from whole days failed (noise). Replay practice worked: it matches "try all" with about 40% fewer re-plans, and 91% of re-plan decisions make no difference. That is also why Deep RL was not needed.

## 5.2 Member B: your part at end-sem
- **ACO stays the route planner** of the final system. It makes the morning plan and is two of the methods inside "try all" (warm and fresh).
- **The warm-start claim was corrected.** Over 50 cities, warm ACO vs fresh ACO gives 0.33 min (15 stops) and 1.04 min (25 stops) extra saving, with the identical route in 34/50 and 21/50 cities. The Wilcoxon test with Holm correction says it could be luck (p_Holm = 0.48 and 0.15). Say it like this: *"Warm start never hurt on average and was proven better than NN + 2-opt at 25 stops, but its edge over a fresh ACO is not proven."*
- **"Try all, keep the best" (`best_of_all`)** runs every re-planning method and keeps the plan with the lowest remaining time. After a single event the traffic does not change again, so the fastest plan can simply be calculated.
- **The perfect-judge check** (`experiments/oracle_check.py`, 50 varied scenarios per size): a judge who always picks the best method beats always-warm-ACO by 0.96 min (15 stops) and 1.71 min (25 stops), and "try all" equals the judge exactly. That one measurement changed the plan for Stage 6 (see `END_SEM_STORY.md` Part 4.1).
- With varied jams, warm ACO was not even the best single method at 25 stops (rerouting roads was 0.6 min better on average).

## 5.3 Extra viva questions for Member B
- *If warm start is not proven, why keep it?* It is free (same 30 iterations), it never hurt on average, and it is one of the candidates in "try all". The honest result is useful too.
- *Why not let RL choose the ACO method?* We measured it: the best possible chooser equals "try all", so there was nothing to learn.
- *How long does "try all" take?* About 0.6 s per re-plan at 15 stops and about 1 s at 25 stops on our laptop; ACO is most of that time.

## 5.4 Your slides in the END-SEM presentation (`docs/presentation/End_Sem_Presentation.pptx`)
Full script for every slide: `docs/presentation/END_SEM_SPEAKER_SCRIPT.md`.

### Slide 4: Literature Survey (1:05)
This slide shows the existing work we built on. Dantzig and Ramser defined the delivery-truck problem in 1959. Croes gave 2-opt, which removes crossings in a route. Dorigo's Ant System is the basis of our ACO: many virtual ants build routes and leave 'pheromone', a memory of good roads. Guntsch and Middendorf showed that after a change you can reuse the old pheromone; that is our warm start. Watkins gave Q-learning. Deep RL papers like Kool's reach near-best routes, but need GPUs and long training. Two works we added after mid-sem: Bertsekas's rollout idea, which means trying a decision both ways on the same simulated future and comparing, and Demsar and Holm, which tell us how to test whether one algorithm is really better than another. The gap we fill: one simple, repeatable comparison of all these ideas on the same changing city, with honest statistics.

- Is your method new? (A: no new algorithm is claimed. Our contribution is a careful, repeatable comparison and the finding of WHERE learning actually helps.)
- Why ACO and not a genetic algorithm? (A: ACO keeps a memory, the pheromone, that can be reused after a change. That fits a changing day.)

### Slide 8: Results II: Re-planning After a Jam (1:00)
Now a jam and a new order appear after a few deliveries. On 15-stop cities, keeping the old plan takes 104.3 minutes. Every re-planning method saves time, warm ACO the most among single methods: 4.4 minutes. At mid-sem we said warm-starting ACO with old pheromone looked better than starting fresh. With 50 cities, the extra gain is only 0.3 minutes and the test says it could be luck, so we have corrected that claim. On the right is the perfect-judge check. A perfect judge that always picks the best method gains about 1 to 1.7 minutes over always using warm ACO. But 'try all, keep the best' gets exactly the same result, because after the jam the costs are fully known. That told us RL should not choose the method; it should decide when to re-plan.

- So was warm start useless? (A: it never hurt on average and was proven better than Nearest-Neighbour+2-opt at 25 stops. Its advantage over a fresh ACO is just not proven.)

### Slide 14: Conclusion and Future Scope (0:50)
To conclude. ACO gives the best routes, proven on 50 cities. Re-planning after a change saves 2.5 to 4.4 minutes per round, proven. When the future is uncertain, re-planning with one fixed method is a gamble, and trying all methods and keeping the best is the safe choice. RL is most useful not as a route planner but as a decision maker about when to re-plan; learned by replay, it matches the best rule with 40 percent fewer re-plans. The main lesson: measure before you build, and test before you claim. Future scope: real maps from OpenStreetMap, many vans with capacity and time windows, reacting in the middle of a road, and Deep RL for very large cities. Thank you.

- What would you do with 6 more months? (A: real road data and several vans. Then the question 'which van takes the new order' gives the learning part much more to decide.)

### Slide 15: References (0:15)
These are the main references. The full list of 31 IEEE references is in the report. We are happy to take questions, and we can run the live demo.
