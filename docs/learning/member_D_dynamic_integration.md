# Learning Guide: Member D, Dynamic Events, Integration, Experiments & Demo (The Dispatcher)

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

# PART 2: MEMBER D DEEP DIVE (Dynamic Events, Integration, Experiments & Demo, "The Dispatcher")

**You own:** `simulation/events.py`, `simulation/runner.py`, `experiments/` (all three), `visualization/plots.py`, `demo.py`, `main.py`, `tests/`
**You must explain deeply:** static vs dynamic routing, the two events, the re-planning loop, the 6 strategies, cheapest insertion, the warm start (at a high level), experiment design (seeds, mean ± std, wins/ties/losses), how to read every figure, and how to run the demo.
**You are also the integrator:** you should know at a basic level how A's, B's and C's parts plug in.
**Study time:** about 4 hours (plus 30 minutes practising the demo).

## D1. Static vs dynamic, the real-world difference

- **Static routing:** the Swiggy/Zomato app plans your 15 deliveries at 9 am and assumes nothing changes. Nice on paper.
- **Dynamic routing:** at 11 am a truck breaks down on the road ahead (**traffic spike**) and a customer places a new order (**new order**). Following the 9 am plan now means sitting in the jam *and* making a big detour later for the new order.

**Adaptive system:** detects the change, takes the van's **current position** and the **remaining** deliveries (plus the new one), and computes a new plan using the **new** travel times.

## D2. Our two events (`simulation/events.py`)
| Event | Real world | What the code does |
|---|---|---|
| `TrafficSpike(centre_node, radius_km=1.0, factor=3.0)` | accident or rally slows an area | every road whose middle lies within 1 km of the centre gets traffic × 3, then Dijkstra is re-run |
| `NewOrder(node)` | a customer orders mid-day | adds a new stop, then Dijkstra is re-run; the matrix grows by one row and one column |

**Where is the jam placed?** In the middle of the roads of the van's **next leg** (`runner.py` lines 84–90), i.e. right on its way.

We first placed it *at a customer's door*, and re-routing had **zero** effect, because no one can avoid a jam at the destination. Moving it onto the road is realistic and is documented as problem P4. **Be ready to say this; it shows you understand experiment design.**

**Where does the new order appear?** At a random intersection that isn't already a location (lines 91–92, seeded so it can be reproduced).

## D3. One simulated day: `run_scenario()` (`simulation/runner.py`, line 66)

1. **Build the city** (Member A's code) with 15 stops.
2. **Morning plan:** ACO with 100 iterations (Member B's code). Its pheromone is kept for later (lines 72–73).
3. **Drive** the first 5 stops of the plan (line 76). Time already spent is measured with the morning traffic (line 78).
4. **Events hit:** the jam on the road ahead + a new order (line 93). The city recomputes the travel-time matrix.
5. **Re-plan from the current stop** with each of the 6 strategies (loop at line 101).
6. **Measure** total = time already driven + time of the remaining plan **under the new traffic**.
7. **Check** every plan is valid, i.e. every remaining stop plus the new one is visited exactly once (line 119).
8. **Reference:** if 12 or fewer stops remain, compute the true best remaining route (Held-Karp) as a measuring stick (lines 130–132).

**Simplification (say it honestly):** events are noticed only when the van is **at a stop**, not in the middle of a road.

## D4. The 6 strategies, a ladder from "do nothing" to "smart"

| Strategy | Real-world picture | Changes roads? | Changes order? |
|---|---|---|---|
| `no_replan` | driver ignores the news, keeps the planned roads (drives into the jam), squeezes the new order in where it's cheapest | ❌ | only inserts the new stop |
| `reroute_roads_only` | driver keeps the same order but lets Google Maps re-route each leg around the jam | ✅ | only inserts the new stop |
| `nn_2opt` | re-plan the remaining order with nearest-neighbour + 2-opt | ✅ | ✅ |
| `aco_cold_30` | ACO from scratch, 30 iterations | ✅ | ✅ |
| `aco_warm_30` | ACO that reuses the morning pheromone (partially reset), 30 iterations | ✅ | ✅ |
| `aco_cold_100` | ACO from scratch, 100 iterations (more compute) | ✅ | ✅ |

**Cheapest insertion** (`cheapest_insertion`, line 38): try putting the new stop between every consecutive pair in the old order, and choose the position that adds the fewest extra minutes: `extra = cost[a,new] + cost[new,b] − cost[a,b]`. It is a fair, realistic "minimal change" for the non-adaptive strategies.

**Warm start (in one line; B knows the details):** the morning pheromone is blended 50/50 with its average, so the ants remember good legs but can still escape the old, now-bad order.

## D5. Experiment design: how we make results trustworthy
- **Seeds:** one seed produces one random city (roads, stops, jam, new order). We use **10 seeds** per setting, so results are not just one lucky city.
- **Same conditions for all strategies:** in each seed, every strategy faces the *same* city, the *same* morning plan and the *same* events. This is a **paired** comparison.
- **Mean ± std:** the average and the spread over 10 cities. A big std means results vary a lot between cities.
- **Wins/ties/losses:** because the std is large, we also count city by city who was better. This is often more convincing than averages.
- **Two sizes:** 15 stops (optimum computable) and 25 stops (bigger, no optimum).
- **Everything automated:** `python main.py` regenerates every CSV and figure. **No number is typed by hand.**

## D6. Results and how to read them (from `results/dynamic_summary.csv`)

**15 stops (true optimum on average: 99.20 min)**
| Strategy | Total (min) | Saved vs no re-plan | Best in | Worse than no re-plan in |
|---|---|---|---|---|
| no_replan | 105.33 | 0 | 2/10 | – |
| reroute_roads_only | 101.33 | 4.01 | 6/10 | 0/10 |
| nn_2opt | 99.76 | 5.57 | 8/10 | 0/10 |
| aco_cold_30 | 100.02 | 5.31 | 6/10 | 2/10 |
| **aco_warm_30** | **99.72** | **5.61** | 7/10 | 1/10 |
| aco_cold_100 | 100.02 | 5.31 | 6/10 | 2/10 |

**25 stops**
| Strategy | Total (min) | Saved | Best in | Worse than no re-plan in |
|---|---|---|---|---|
| no_replan | 155.56 | 0 | 3/10 | – |
| reroute_roads_only | 151.25 | 4.31 | 7/10 | 0/10 |
| nn_2opt | 153.47 | 2.08 | 4/10 | 4/10 |
| aco_cold_30 | 152.88 | 2.68 | 4/10 | 3/10 |
| **aco_warm_30** | **150.86** | **4.70** | 7/10 | 1/10 |
| aco_cold_100 | 152.83 | 2.73 | 4/10 | 3/10 |

**The four take-aways (say them in this order):**
1. **Adapting pays:** every strategy saves time on average compared with ignoring the events (about 2–6 min per round, roughly 2–5%). Across a fleet doing hundreds of rounds per day, that adds up.
2. **Just re-routing roads (Google Maps style) already gives most of the gain** (4.0–4.3 min), and it never made things worse.
3. **Re-planning from scratch can backfire:** at 25 stops, NN + 2-opt and cold ACO were *worse* than doing nothing in 3–4 of 10 cities, because they throw away a good morning plan.
4. **Warm ACO had the best average in both settings and was rarely worse than doing nothing (1/10).** **But the spread is large and warm vs cold is 2 better / 6 tie / 2 worse at 15 stops, so this is preliminary, not proven.**

**Why are aco_cold_30 and aco_cold_100 identical?** On these problem sizes, the extra 70 iterations found nothing better. ACO converges early. This suggests the 30-iteration budget is enough and the remaining gap is due to stagnation, not too little time.

## D7. How to read every figure (`results/figures/`)
| File | What it shows | One sentence to say |
|---|---|---|
| 01_city | roads, depot (black square), stops (circles) | "Our simulated city: 64 intersections, 15% of roads removed at random." |
| 02_static_routes_seed0 | NN vs NN + 2-opt vs ACO on the same 20-stop city | "NN wanders (120.5 min); 2-opt and ACO give tidy loops (99.0 and 98.4 min)." |
| 03_aco_convergence | best and average ant cost per iteration | "The best route stabilises by about iteration 13, below both baselines." |
| 04_aco_pheromone_evolution | the pheromone matrix at iterations 1, 10, 50, 100 | "Memory concentrates on a few legs: the colony agrees." |
| 05_static_gap_small | % above optimum, 8 stops | "NN 9.4%, 2-opt 1.6%, ACO 0.1%, ACO + 2-opt and Q-learning 0%." |
| 06_static_cost_medium | mean route time, 20 stops | "ACO is about 12.6% better than NN and about 2.3% better than NN + 2-opt on average." |
| 07_rl_training_curve | Q-learning practice | "It learns the optimal 8-stop route after about 6,000 practice rounds." |
| 08_rl_state_explosion | states vs stops (log scale) | "Every extra stop doubles the table, so tabular RL can't scale." |
| 09 / 10_dynamic_saved | minutes saved vs no re-plan | "All adaptive strategies save time; warm ACO is best on average; big error bars mean preliminary." |
| 11_dynamic_before_after | morning plan vs adapted plan | "Grey = driven, red = jam, orange = new plan, dashed blue = abandoned old plan." |

**Why error bars go below zero on 09/10:** in some cities a strategy was worse than doing nothing, so the "saving" was negative. The bars start at 0 on purpose, because cutting the axis exaggerates small differences.

## D8. The live demo (`demo.py`), your responsibility
```bash
source .venv/bin/activate
python -m pytest -q      # 8 passed, a 2-second confidence check
python demo.py           # 6 narrated steps, about 2 seconds
python demo.py --seed 3  # if asked "try another city"
```
Expected for seed 0: NN 88.2, NN + 2-opt 79.1, ACO morning plan 80.0 (yes, slightly worse than 2-opt on this city; say so honestly). After the events: no_replan 100.3, reroute_roads_only 99.8, and all re-planners 97.2 = the true optimum.
Full step-by-step script with who-says-what: `docs/DEMO_SCRIPT.md`.

## D9. Integration: how the parts plug together (the interfaces)
- Everything talks through **one object and one table**: `City` (A) exposes `cost_matrix` and `paths`.
- Every planner has the same shape: `solve(cost_matrix, start, to_visit, end) → route`, where a route is a list of location indices. NN, 2-opt, Held-Karp, ACO and Q-learning all follow this. That's why the runner can swap them freely.
- `utils/metrics.py` (`route_cost`, `is_valid_route`) is the shared judge.
- Tests (`tests/test_core.py`, 8 tests) check each piece *and* the full runner.

## D10. Run it yourself
```bash
python -c "
from simulation.runner import run_scenario
s = run_scenario(seed=4)
print(s['events'])
for k, v in s['results'].items(): print(f'{k:20s} {v[\"total_cost\"]:.1f}')
print('optimum', round(s['optimal_total'], 1))
"
python -m experiments.run_dynamic     # about 20 s, rewrites results/dynamic_*.csv and figures 09-11
```
Try `run_scenario(seed=4, spike_factor=6.0)` (a worse jam) or `event_after=10` (events late in the day) and predict the effect *before* running it. This is great viva practice.

## D11. Viva questions for Member D

### Basic
**Q1. What makes your system "dynamic"?**
- *Ideal:* "Two events happen while the van is on its route: a traffic spike on the road ahead and a new order. The travel-time matrix is recomputed and the remaining route is re-planned from the van's current stop."
- *Wrong:* "Traffic is random." Everyday traffic is fixed per city. The *change* during the day is what makes it dynamic.
- *Follow-up:* "When does the event happen?" After 5 of 15 stops (8 of 25 in the larger setting).

**Q2. What is the difference between re-routing and re-planning?**
- *Ideal:* "Re-routing changes the roads between the same stops (like Google Maps avoiding a jam). Re-planning changes the order of stops too. We measure both separately."

**Q3. How do you make sure the comparison is fair?**
- *Ideal:* "For each seed, all strategies share the same city, the same morning plan and the same events. We run 10 seeds and report mean ± std plus city-by-city wins."

**Q4. How much time does adapting save?**
- *Ideal:* "On average 4–5.6 minutes on a 105-minute round at 15 stops (about 4–5%), and 2–4.7 minutes at 25 stops, depending on the strategy. All of it is simulated."

### Intermediate
**Q5. Why is warm ACO better than cold ACO?**
- *Ideal:* "It reuses the morning pheromone, the knowledge of good legs, instead of starting blind. That's safer: it was worse than no re-plan in only 1/10 cities. But the difference from cold is not statistically established; at 15 stops it's 2 better, 6 tie, 2 worse."
- *Follow-up:* "Then why claim it?" We don't claim it's significantly better. We report it as a promising preliminary observation.

**Q6. Why can re-planning be worse than doing nothing?**
- *Ideal:* "The morning plan came from 100 ACO iterations on the full problem and is very good. A fast re-plan from scratch may produce a worse order for the remaining stops, and that loss can exceed the gain from avoiding the jam."

**Q7. What is cheapest insertion and why use it for no_replan?**
- *Ideal:* "It places the new order where it adds the fewest minutes without touching the rest. Even a non-adaptive dispatcher must serve the new order somehow, and this is the most reasonable minimal-change way. It keeps the baseline fair."

**Q8. Why is your jam on the road and not at a stop?**
- *Ideal:* "We tried it at a stop first and every strategy was equal, because a jam at the destination can't be avoided. A jam on the road ahead is realistic and lets us test whether the system reacts."

### Difficult
**Q9. Your standard deviations are larger than the differences. What can you conclude?**
- *Ideal:* "The std mostly reflects that cities differ in size (some rounds are 80 min, some 130). That's why we also use paired, city-by-city counts. Conclusions: adapting helps on average; re-routing never hurt; warm ACO is promising but needs more seeds and a paired statistical test (e.g. the Wilcoxon signed-rank test) before a firm claim."

**Q10. What are the limitations of your simulation?**
- *Ideal:* "It's a synthetic grid city, with one van and no capacity or time windows. Events are only detected at stops. Only 2 event types, 10 seeds, and runtimes were measured on a busy laptop."

**Q11. Why don't you use Q-learning in the dynamic scenario?**
- *Ideal:* "A tabular Q-agent is trained for one fixed city. After a jam or a new order, the travel times and the set of stops change, so the table would need retraining (seconds to minutes). ACO adapts in about 0.06 s. Connecting RL with ACO is the next stage."

### Implementation-specific
**Q12. Where are travel times recomputed after an event?**
- *Ideal:* "`City.apply_traffic_spike` and `City.add_stop` both call `refresh()`, which re-runs Dijkstra and rebuilds `cost_matrix` and `paths`."

**Q13. How is no_replan's cost computed, given it keeps old roads?**
- *Ideal:* "Before the events we store the road paths of the old legs (`old_roads`, line 80). Afterwards, for each old leg we sum the **new** travel times of those same roads with `city.path_minutes` (line 122). Legs involving the new order use the new matrix."

**Q14. How do you guarantee no strategy skips a delivery?**
- *Ideal:* "`assert is_valid_route(plan, current, to_visit, 0)` at line 119. If any strategy produced an invalid plan the experiment would crash, not silently continue."

**Q15. How long does the full set of experiments take, and how do you reproduce it?**
- *Ideal:* "`python main.py` takes about 5 minutes on a laptop. Fixed seeds mean identical numbers every time (except runtimes)."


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

## 3B. Member D: why the dynamic experiment is designed this way, and the problems we hit

### D-1. Why the van re-plans only when it is **at a stop**
- **Problem:** handling an event in the middle of a road means tracking the van's exact position on the road, partial legs and U-turns. That is a lot of extra work.
- **What we chose:** events are noticed at the next stop. It is a simple, honest simplification, and we state it in every limitation list.
- **Real-world picture:** the rider checks the app after handing over a parcel, not while riding.

### D-2. Why the events happen after 5 of 15 stops (8 of 25)
- **Reason 1:** about a third of the route is done, so there is still plenty left to re-plan.
- **Reason 2:** with 15 stops, after 5 there are 10 left plus 1 new order = **11 stops**. That's small enough for the exact solver (12 or fewer), so we can also report the **true best** remaining route (99.20 min on average) as a ruler.

### D-3. Why the jam is ×3 slower within 1 km
- **Reason:** the jam must be strong enough to matter, but local enough that a smart driver can go around it. ×3 on about 5–8 roads near the van's next leg does both.

### D-4. Problem P4: "re-routing around the jam" had ZERO effect
- **Situation:** our first version put the jam around a **customer's house**.
- **What happened:** "keep the order but re-route the roads" gave **exactly** the same time as "do nothing", in every test city.
- **Why:** if the jam is at the customer's door, *every* road into that house is jammed. No route can avoid it, so the test could never show a benefit.
- **What we changed:** the jam now sits **in the middle of the road the van is about to take** (`simulation/runner.py`, lines 84–90).
- **Result:** road re-routing now saves 4.01 min (15 stops) and 4.31 min (25 stops) on average.
- **Lesson / viva line:** *"The way you design a test can hide an effect. We noticed, understood why, and fixed the design, and we report that openly."*

### D-5. Why 6 strategies, as a "ladder"
- **Problem:** with only "old plan vs ACO", we couldn't tell **where** the saving comes from: avoiding the jam's roads, or changing the order of stops?
- **What we chose:** a ladder, with each step adding one ability:

  | Step | Strategy | New ability added |
  |---|---|---|
  | 1 | no_replan | nothing (baseline) |
  | 2 | reroute_roads_only | avoid jammed roads |
  | 3 | nn_2opt | also re-order the stops (simple) |
  | 4 | aco_cold_30 / aco_cold_100 | re-order with ACO from scratch (small / big budget) |
  | 5 | aco_warm_30 | re-order with ACO **plus** the morning memory |
- **What it revealed:** most of the gain comes from step 2. Re-ordering helps a bit more on average, but it can also hurt (D-7).

### D-6. Why "do nothing" still inserts the new order cheaply, and uses the old roads
- **New order:** even a lazy dispatcher must deliver the new parcel. Adding it at the very end would be an unfairly bad baseline. So it goes where it costs the fewest extra minutes (cheapest insertion).
- **Old roads:** "do nothing" must really mean the driver drives into the jam on the planned roads. We re-price those old roads with the new traffic using Member A's `path_minutes`. Otherwise "do nothing" would secretly avoid the jam.

### D-7. Problem P6: re-planning from scratch was sometimes WORSE than doing nothing
- **What happened (25 stops, 10 cities):**

  | Strategy | Times it was worse than doing nothing |
  |---|---|
  | nn_2opt | **4 / 10** |
  | aco_cold (30 or 100) | **3 / 10** |
  | aco_warm_30 | **1 / 10** |
  | reroute_roads_only | 0 / 10 |
- **Why:** the morning plan came from 100 ACO iterations on the whole problem, so it is very good. A quick re-plan from zero can produce a *worse* order for the remaining stops, and that loss can be bigger than the jam it avoids.
- **Why this is a good finding, not a bad one:** it shows *why* memory (warm start) matters. That is the heart of our "adaptive" story.

### D-8. Why 10 cities, a paired design, and wins/ties/losses
- **Paired:** in each city, all 6 strategies face the same city, the same morning plan and the same events. The only difference is the strategy.
- **Why we count city by city:** the spread (std) is large, 5–8 minutes, mostly because some cities are simply bigger than others. Win/tie/loss counts are fairer. They show warm vs cold ACO is 2/6/2 at 15 stops, so we say "**preliminary**", not "proven".

### D-9. Problem P8: figures that misled
- **What happened:**
  - In the bar charts, the numbers were hidden behind the error bars.
  - In the before/after map, the "old plan" line was drawn *on top of* the "already driven" line.
- **What we fixed:**
  - Numbers now sit at the foot of each bar.
  - Bars always start at 0, because a cut axis makes small differences look huge.
  - Drawing order is now: old plan (dashed) → new plan → driven part on top.

### D-10. Problem P9: the same run took 0.36 s once and 2.8 s another time
- **Why:** other programs were using the laptop at the same moment.
- **What we do:** timing is reported as "indicative only". Our claims are about **route quality** (minutes of driving), which is identical on every re-run.

### D-11. Why `assert` checks and automated tests
- **Problem:** a bug could make a strategy silently skip a delivery. Its time would then look amazing, and it would be fake.
- **What we chose:** the runner checks every plan: every remaining stop plus the new order is visited exactly once. If not, the experiment **crashes** instead of reporting a false number. The 8 tests also run the full dynamic scenario.

### D-12. Why the demo uses seed 0, even though ACO loses there
- On seed 0, the ACO morning plan (80.0) is slightly worse than NN + 2-opt (79.1). We kept it because:
  - hiding it would be dishonest;
  - the dynamic part still shows the key point clearly: 100.3 → 97.2 min, which equals the true best;
  - if asked, we run `python demo.py --seed 3` live to show nothing is hard-coded.

### D-13. Problem P7: a Mac-specific surprise
- A command-line text edit (`sed`) behaves differently on macOS than on Linux: a newline in the replacement was silently ignored. We switched to Python for edits. This is also why all project scripts are in Python, so they work the same on Mac and Windows.

### Member D: likely "why" questions
- **"Why is the jam on the road and not at a stop?"** → D-4: at a stop it can't be avoided, so the test would be meaningless.
- **"How do you know adapting really helps?"** → Every strategy saves time on average, and road re-routing never made things worse (0/10 cities). We also show where re-planning can hurt (D-7).
- **"Why didn't you use the RL agent in the dynamic test?"** → It would need retraining after every change; connecting RL and ACO is the next stage.

---

# PART 4: YOUR SLIDES IN THE MID-SEM PRESENTATION (Member D: Dynamic re-planning & Integration)

> The slides are split by what each of us learned: you present the slides about **your** part. The NSUT rules still say any member can be asked about any slide, so keep Part 1 and Part 3A fresh too.

| Your slide | Time | Revise first |
|---|---|---|
| Slide 8: Proposed Methodology / Work Flow | 1:00 | D3, D5, D9; Part 3A D7 |
| Slide 11: Work Completed III: Re-planning (Preliminary) | 1:10 | D2-D6; Part 3B D-4, D-7, D-8 |
| Slide 14: Conclusion / Current Status | 0:45 | D6; Part 3A problem timeline |
| Slide 15: References | 0:20 | Report references |

## Slide 8: Proposed Methodology / Work Flow
**What to say (in your own words):** Top row: the input city goes to Dijkstra, which builds the travel-time table; a planner (NN, 2-opt, ACO or Q-learning) chooses the order; the van starts driving. Then a traffic jam and a new order arrive. The table is recomputed, and we re-plan from the van's current stop using six strategies, from doing nothing to warm-started ACO. The output is routes, metrics and figures. Every experiment runs on 10 seeded cities, and we report the mean, the spread and city-by-city wins.

**Your handover line:** [B] will now show the static routing results.

**Be ready for:**
- Why 10 cities and win/tie/loss counts? (Part 3A D7: one city can be lucky; paired comparison)

## Slide 11: Work Completed III: Re-planning (Preliminary)
**What to say (in your own words):** Left is the morning ACO plan. After 5 deliveries, a traffic jam appears on the road ahead (red) and a new order arrives (star). We re-plan from the van's current stop. On this city, ignoring the change costs 100.3 minutes; re-planning gives 97.2, which equals the true optimum. Over 10 cities with 15 stops, every strategy saves 4.0 to 5.6 minutes on average. Warm-started ACO has the best average and was worse than doing nothing in only 1 of 10 cities. Because the spread is large, we call this preliminary.

**Your handover line:** Now [C] will show our progress against the original plan.

**Be ready for:**
- Why is the jam on the road, not at a stop? (D-4)
- Can re-planning be worse than doing nothing? (D-7: yes, 3-4 of 10 cities for from-scratch methods at 25 stops)

## Slide 14: Conclusion / Current Status
**What to say (in your own words):** To conclude: ACO is within 0.07 percent of the optimum on small cities, Q-learning finds optimal orders on 8 stops, and re-planning saves 4 to 5.6 minutes on average in dynamic scenarios. Stages 1 to 5 of 8 are complete. The main challenges were tuning Q-learning, designing a meaningful traffic jam, and ACO getting stuck on old pheromone; all were identified and fixed. All data is simulated, and the dynamic results are preliminary.

**Be ready for:**
- What is your contribution? (an implementation and integration study with a reproducible comparison; no new algorithm claimed)

## Slide 15: References
**What to say (in your own words):** These are our key references, numbered as in the report; the full list of 25 IEEE references is in the report. Thank you. We are happy to take questions, and we can run the live demo.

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

## 5.2 Member D: your part at end-sem
- **The uncertain-day simulator** (`simulation/day.py`): 1–3 jams (2, 3 or 5 times slower; radius 0.5, 1 or 1.5 km) placed on roads of the morning plan, each **clearing after a hidden time**; 1–3 new orders; events at random times in the first 60% of the morning plan's length. At each stop where something changed, a policy decides. Every policy sees the same day (same seed), so comparisons are fair.
- **Sanity checks you ran:** jams that never clear → re-planning saves about 3 min; new orders only → about equal; normal clearing jams → depends on the day.
- **The 8-day vs 30-day lesson:** 8 days said "re-planning hurts"; 30 days said the opposite. This is your best story for *why statistics* (slide 12).
- **Statistics** (`utils/stats.py`, `experiments/run_stats.py` → `docs/STATS.md`): paired Wilcoxon signed-rank test, Holm correction across each experiment's comparisons, 95% bootstrap confidence interval, and differences under 0.000001 min counted as ties. 45 comparisons in total.
- **Memory problem you solved:** the replay run was stopped when the laptop ran low on memory. Fix: 2 worker processes and a saved result per day (`.cache/rollout/`), so the run resumes where it stopped.
- **Demo steps 7–8** are yours. On seed 0, "try all" loses 12.6 min on that one day; explain that single days vary and the 30-day average is what counts (`END_SEM_STORY.md` Part 9).

## 5.3 Extra viva questions for Member D
- *Why Wilcoxon and not a t-test?* Paired data with outliers and many ties; Wilcoxon does not assume a normal distribution (Demšar 2006 recommends it).
- *What does Holm do?* With many tests, some look significant by luck. Holm makes the threshold stricter for each extra test, so "proven" stays trustworthy.
- *A confidence interval excludes zero but the result is "not proven". How?* The interval is for one comparison on its own; "proven" also passes the Holm correction for all comparisons together.
- *Why is the van told about events only at stops?* A simplification. Reacting mid-road is future work.

## 5.4 Your slides in the END-SEM presentation (`docs/presentation/End_Sem_Presentation.pptx`)
Full script for every slide: `docs/presentation/END_SEM_SPEAKER_SCRIPT.md`.

### Slide 5: Project Journey: What Led to What (1:05)
This is the story of the project in one picture. Stages 1 to 3: the city, the simple methods and the exact solver. Stage 4: ACO gave the best routes. Stage 5: the van re-plans after a jam and a new order. At mid-sem the plan was to make RL pick the best re-planning method. Before building it, we did a check: if a perfect judge picked the best method every time, how much would we gain? We found that simply trying all methods and keeping the fastest plan already equals the perfect judge. So learning had nothing to add there. That is why, in Stage 6, we built a harder day where jams clear after an unknown time, and asked RL a question that has no easy answer: should we re-plan now, or wait? Stage 7 was proving everything with 50 cities and statistical tests. Stage 8 is this final system, report and demo.

- Why did you change the plan after mid-sem? (A: a measurement showed the original plan could not beat a simple rule. Building it anyway would have wasted the time.)

### Slide 6: Methodology: The Final System (0:50)
This is how the final system works. The city gives a travel-time table through Dijkstra. ACO makes the morning plan. The van drives. At every stop, the van checks: did anything change? A jam started, a jam cleared, or a new order arrived. If yes, the RL decision layer looks at three simple facts: how many stops are left, how much a quick re-plan promises to save, and how new the jam is. These three facts make only 27 situations. For each situation the agent has learned one answer: keep the plan, or re-plan. Re-plan means: run ACO, 2-opt and the other methods, and keep the fastest plan. So ACO plans the route, and RL decides when ACO should run.

- Why only 27 situations? (A: the mid-sem Q-table needed 22 million rows at 20 stops. Three simple facts give 27 rows at any city size, so a plain table is enough and easy to explain.)

### Slide 9: The Uncertain Day (0:50)
So we built a full working day. One to three jams appear, and each one clears after a time the van does not know. One to three new orders arrive during the day. Every policy faces exactly the same day, so the comparison is fair. The chart shows minutes saved per day compared with never re-planning, over 30 days. Always re-planning with one fixed method is a gamble: on average it is about equal to never re-planning, and it loses on 7 to 15 of the 30 days, because the van detours around a jam that clears soon after. Only 'try all, keep the best' saves time reliably, about 2 minutes a day, and the test confirms it.

- Why does re-planning sometimes lose? (A: the van changes its route to avoid a jam. If the jam clears a few minutes later, the detour was for nothing.)

### Slide 12: Proving It: Statistical Testing (0:50)
Why statistics? With 8 days, our first run said re-planning hurts. With 30 days, the opposite was true. Small samples can lie. So for every claim we used the Wilcoxon signed-rank test: it compares two methods city by city and asks, could this difference be luck? Because we made 45 comparisons, some would look good by chance, so we used the Holm correction, which makes the test stricter when there are many comparisons. In the chart, a filled dot means proven, a grey dot means could be luck. Proven: ACO beats the simple methods, re-planning beats not re-planning, and 'try all' beats never re-planning on the uncertain day. Not proven: warm versus fresh ACO, and any learned rule versus 'try all'.

- Why not a t-test? (A: our differences have outliers and many exact ties; Wilcoxon does not assume a normal distribution, and Demsar recommends it for comparing algorithms.)
- What is a p-value in simple words? (A: the chance of seeing a difference this big if the two methods were actually equal. Below 5 percent, after correction, we call it proven.)
