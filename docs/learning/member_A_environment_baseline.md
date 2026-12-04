# Learning Guide: Member A, Environment & Baselines (The Cartographer)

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

# PART 2: MEMBER A DEEP DIVE (Environment & Baselines, "The Cartographer")

**You own:** `environment/city.py`, `baseline/nearest_neighbor.py`, `baseline/two_opt.py`, `baseline/exact.py`, `utils/metrics.py`
**You must explain deeply:** graphs, Dijkstra, the cost matrix, TSP and why it is hard, Nearest-Neighbour, 2-opt, the optimum reference, and how the city is simulated.
**Study time:** about 3–4 hours. Read a section, then run the matching command, then answer the section's questions aloud.

## A1. Graphs, the language of maps

**Real world:** look at a city map. Intersections are points and roads join them. That is a **graph**.
- **Node** = intersection. Our city has 64 (an 8×8 grid).
- **Edge** = road between two intersections. There are about 96 after we remove some.
- **Weight** = the "cost" of using that road. For us, this is **minutes to drive it**.

Our edge weight formula (`environment/city.py`, the `weight` lambda at line 106):

```
minutes = length_km × traffic_factor / 30 km/h × 60
```
- `length_km` is the straight-line length between the two intersections.
- `traffic_factor` is 1.0 on a free road and 1.3 on a normally busy one. During a jam it becomes ×3.
- Example: a 1 km road with traffic 1.2 takes 1 × 1.2 / 30 × 60 = **2.4 minutes**.

**Why a grid?** Many Indian and planned cities (Chandigarh, parts of Bengaluru) are roughly grid-like. We shake each intersection by up to ±0.25 km (lines 49–50) and remove 15% of roads at random (lines 60–70), so it is not a perfect chessboard. A road is removed only if the city **stays connected** (line 67). Otherwise some house could become unreachable.

**Seed:** `City(n_stops=15, seed=3)` always creates the *same* city. This is like a video game "level number": level 3 is always the same map. It lets anyone re-run our experiments and get identical numbers.

## A2. Dijkstra, the fastest way from A to B

**Real world:** you are at home and want the fastest way to the railway station. Dijkstra works like a spreading wave:
1. Start at home with time 0. Every other place is "unknown (∞)".
2. Take the **closest not-yet-finished** place. Look at each road leaving it and ask: "is going through here faster than what I knew before?" If yes, update.
3. Mark that place finished. Repeat until everything is finished.

**Tiny example:** Home→A = 4 min, Home→B = 1 min, B→A = 2 min.
- Finish Home (0). Update: A = 4, B = 1.
- Closest unfinished is B (1). Via B, A = 1 + 2 = 3 < 4, so update A = 3.
- Finish A (3). The fastest route Home→A is Home→B→A, taking 3 minutes, not the direct road.

**Key property:** it works only when road costs are **not negative**, which is always true for travel time.

**In our code** (`refresh()`, line 98 onward): for every location (depot + each stop) we run `nx.single_source_dijkstra` (line 112). That gives the fastest time to every intersection. We keep only the values for our locations, which gives the **cost matrix**, and we also keep the actual roads in `paths` for drawing.

```
cost_matrix[i][j] = fastest minutes from location i to location j
```
For 15 stops + depot, that is a 16×16 table. **Every planner only looks at this table.** The planners never see the roads themselves.

**Why re-run Dijkstra after a jam?** When traffic changes, the fastest way between two houses may change (drive around the jam). `apply_traffic_spike` and `add_stop` both call `refresh()` automatically.

## A3. The Travelling Salesman Problem (TSP), and why it is hard

**Problem:** start at the depot, visit every stop exactly once, return to the depot, and make the total time as small as possible.

**Why hard:** with n stops there are n! possible orders.
| stops | possible orders |
|---|---|
| 5 | 120 |
| 10 | 3,628,800 |
| 15 | 1,307,674,368,000 |
| 20 | 2.4 × 10¹⁸ |

Even checking a billion routes per second, 20 stops would take about 77 years. TSP is **NP-hard**: no one knows a method that always finds the best route quickly for large n. So in practice we use **heuristics**, quick rules that give good but not guaranteed-best answers.

**Our version** is the simplest VRP: 1 van, no capacity limits, no time windows.

## A4. Nearest-Neighbour (NN), the greedy baseline

**Real world:** "From wherever I am, go to the closest house I haven't delivered to yet."

**Code** (`baseline/nearest_neighbor.py`, line 18):
```python
next_stop = min(remaining, key=lambda s: (cost_matrix[current, s], s))
```
Pick the remaining stop with the smallest travel time from `current`. If two are equally close, take the smaller index, so the result is always the same.

**Why it is bad sometimes:** it is **short-sighted**. It happily grabs easy nearby houses and leaves a far-away one for last, which means a long drive at the end, plus the drive back. Our results: on average **9.4% worse** than the best, and **28% worse** in the worst city.

**Why still use it?** It is what a human would do. It is instant, and it is the standard **baseline**, the number every smarter method must beat. Without a baseline, "ACO takes 95 minutes" means nothing.

## A5. 2-opt, untangling crossings

**Real world:** draw your route on paper. If two lines **cross**, you can always make the route shorter by "uncrossing" them. Picture an X becoming =.

**How:** take two legs, a→b and c→d. Replace them with a→c and b→d, and reverse everything between b and c. Keep the change if it saves time. Repeat until no swap helps (a **local optimum**).

**The check** (`baseline/two_opt.py`, line 23):
```python
change = (cost[a,c] + cost[b,d]) - (cost[a,b] + cost[c,d])
if change < 0:  reverse best[i..j]
```
Only 4 numbers need comparing. The rest of the route doesn't change cost, because roads cost the same in both directions (our matrix is **symmetric**).

**Tiny example (self-test in the file):** 4 houses on a square, route 0→2→1→3→0 (crossed) = 6.0. After 2-opt: 0→1→2→3→0 = 4.0.
Run: `python -m baseline.two_opt`

**Results:** NN + 2-opt is **1.6%** above the best on average (down from 9.4%).

**Limitation:** "local optimum" means *no single uncrossing helps*. It does NOT mean best overall. That is why ACO can beat it.

## A6. Held-Karp, the measuring stick (the true best)

**Real world:** a smart version of trying everything. Instead of listing all 10! orders, it remembers: *"the fastest way to have visited exactly {houses 1, 4, 7} and be standing at house 4"*. Many different orders share these sub-answers, so each one is computed once.

- Work: about n² × 2ⁿ. For 12 stops that is about 590,000 steps (fast). For 25 stops it is about 21 billion (too slow in Python).
- File: `baseline/exact.py`. `best[(mask, k)]` stores (cost, previous stop). `mask` is a binary number where bit k = 1 means "stop k visited".
- **We use it ONLY to measure** "% above optimum" for small cities. It is not a planner in our system, because it doesn't scale.
- Verified: it gives exactly the same answer as brute force on 5 test cities (`tests/test_core.py`).

## A7. Metrics (`utils/metrics.py`)
- `route_cost(route, matrix)` adds up the matrix values for each consecutive pair. Route [0, 3, 1, 0] costs M[0,3] + M[3,1] + M[1,0].
- `is_valid_route` checks that the route starts and ends correctly and visits every stop exactly once. Every algorithm's output is checked with it in the tests and in the runner.
- **Gap to optimum** = (cost / optimum − 1) × 100%.

## A8. Run it yourself
```bash
source .venv/bin/activate
python -m baseline.two_opt                    # toy self-test: 6.0 -> 4.0
python -c "
from environment.city import City
from baseline.nearest_neighbor import nearest_neighbor
from baseline.two_opt import two_opt
from baseline.exact import held_karp
from utils.metrics import route_cost
c = City(n_stops=8, seed=0); M = c.cost_matrix
print(M.round(1))                              # the 9x9 travel-time table
nn = nearest_neighbor(M); t = two_opt(nn, M); opt = held_karp(M)
print('NN', nn, round(route_cost(nn, M), 2))
print('2-opt', t, round(route_cost(t, M), 2))
print('optimum', opt, round(route_cost(opt, M), 2))
"
```
Expected: NN 74.37, 2-opt 65.71, optimum 65.71. Here 2-opt happened to reach the optimum.
Figures to know: `results/figures/01_city.png`, `02_static_routes_seed0.png`, `05_static_gap_small.png`.

## A9. Your results table (from `results/static_summary.csv`)
| 8 stops, 10 cities | Avg % above optimum | Worst |
|---|---|---|
| NN | 9.43% | 28.09% |
| NN + 2-opt | 1.65% | 6.45% |

| 20 stops, 10 cities | Mean minutes |
|---|---|
| NN | 109.66 |
| NN + 2-opt | 98.16 |

## A10. Viva questions for Member A

### Basic
**Q1. What is a graph in your project?**
- *Testing:* do you know the basic data structure?
- *Ideal:* "Intersections are nodes and roads are edges. Each edge has a travel time in minutes, which is length × traffic factor converted at 30 km/h."
- *Wrong:* "A graph is the chart of results."
- *Follow-up:* "How many nodes and edges?" Answer: 64 nodes and about 96 edges (8×8 grid minus 15% of roads).

**Q2. What does Dijkstra do and where do you use it?**
- *Ideal:* "It finds the fastest path from one point to all others by always finalising the closest unfinished node. We run it from the depot and each stop to fill the cost matrix."
- *Wrong:* "Dijkstra solves our routing problem." It doesn't. It doesn't decide the order.
- *Follow-up:* "Why can't Dijkstra solve TSP?" Because TSP asks for an order visiting *all* stops. Dijkstra only gives point-to-point shortest paths.

**Q3. Why do you need a baseline?**
- *Ideal:* "To prove the smarter methods actually help. 95 minutes for ACO means nothing unless we know NN gives 110."
- *Follow-up:* "Why NN and not random?" Random is too weak. NN is what a real rider would do, so beating it is meaningful.

**Q4. Is your data real?**
- *Ideal:* "No. It's a synthetic city generated from a seed. That lets us control traffic and new orders and repeat experiments exactly. Real maps are future work."
- *Wrong:* inventing a dataset name.

### Intermediate
**Q5. Why is TSP hard? Give numbers.**
- *Ideal:* "n! orders: 10 stops ≈ 3.6 million, 20 stops ≈ 2.4 × 10¹⁸. It's NP-hard, so we use heuristics for large n and an exact method only for small n."
- *Follow-up:* "What does NP-hard mean, simply?" There is no known method that is always fast *and* always optimal for large inputs.

**Q6. Explain 2-opt with a drawing.**
- *Ideal:* draw an X-shaped crossing, replace it with two parallel legs, and reverse the middle part. "We accept the swap if the new two legs are cheaper than the old two legs."
- *Follow-up:* "Why do only 4 numbers change?" The middle segment is reversed, but its internal legs cost the same in both directions, because the matrix is symmetric.

**Q7. How do you know how good your routes are?**
- *Ideal:* "For 12 stops or fewer we compute the true optimum with Held-Karp dynamic programming, and report the % gap. For 20 stops we compare methods with each other."

**Q8. Why remove roads, and why check connectivity?**
- *Ideal:* "To make the city irregular like a real one. If removing a road disconnected the city, some houses would be unreachable and Dijkstra would fail. So we put the road back."

### Difficult
**Q9. Is the cost matrix always symmetric? What if it weren't?**
- *Ideal:* "Here yes, because roads are two-way and traffic is the same in both directions. With one-way streets it would be asymmetric, and 2-opt would need to recompute the reversed segment's cost, because reversing changes direction."
- *Follow-up:* "Does the tiny asymmetry 3.6e-15 matter?" No. It's floating-point rounding.

**Q10. What is the complexity of your approach?**
- *Ideal:* "Dijkstra from each of n+1 locations, about (n+1) × E log V. NN is O(n²). One 2-opt pass is O(n²) and it repeats until no improvement. Held-Karp is O(n² 2ⁿ), which is why we use it only to 12 stops."

**Q11. Could NN + 2-opt be the optimum? When?**
- *Ideal:* "Yes, sometimes. In seed 0 with 8 stops it hit 65.71, which is the optimum. But there's no guarantee: in one city it was 6.45% worse."

### Implementation-specific
**Q12. Where exactly does traffic enter the calculation?**
- *Ideal:* "`city.py` line 106, the weight function: length × traffic / 30 × 60. Everyday traffic is random between 1.0 and 1.3 (line 76). A jam multiplies it by 3 in `apply_traffic_spike`."

**Q13. What happens when a new order is added?**
- *Ideal:* "`add_stop` appends the node to `stops` and calls `refresh()`. The matrix grows by one row and column and Dijkstra is re-run. The new stop gets the last index."

**Q14. Why do you break ties by index in NN?**
- *Ideal:* "So the result is deterministic. The same city always gives the same NN route, which keeps experiments reproducible."

**Q15. Show me that your exact solver is correct.**
- *Ideal:* "`tests/test_core.py::test_held_karp_matches_brute_force` compares it with trying every permutation on 3 cities. Run `python -m pytest -q`."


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

## 3B. Member A: why the city and the baselines are built this way

### A-1. Why a grid city, "shaken", with some roads removed
- **Situation:** we needed a road map to test on.
- **Problem:** a perfect chessboard is unrealistic (every route has many ties), but random lines everywhere are unrealistic too.
- **What we chose:**
  - An 8×8 grid of intersections (64 in total), like a planned city such as Chandigarh.
  - Every intersection is moved by up to 0.25 km, so no two roads are exactly the same length.
  - 15% of roads are removed at random (16 of 112), like parks, rivers or closed lanes. That leaves 96 roads.
- **Why 8×8:** it is big enough for 20–25 stops, and small enough that Dijkstra runs instantly.
- **Viva line:** *"A grid gives city-like structure; the jitter and missing roads make it irregular like a real city."*

### A-2. Why we check the city is still connected after removing roads
- **Problem:** if we remove the wrong road, a house can become unreachable. Then Dijkstra has no answer and every algorithm crashes.
- **What we chose:** remove a road, test `nx.is_connected`, and put the road back if the test fails (`environment/city.py`, lines 58–70).
- **Real-world picture:** the city can close a lane, but it can't wall off a whole colony.

### A-3. Why travel **time** (minutes) and not distance (km)
- **Problem:** a delivery company pays for **time**, not kilometres. A short road in a jam is worse than a longer free road. With distance only, a traffic jam would change nothing.
- **What we chose:** minutes = km × traffic factor ÷ 30 km/h × 60.
  - 30 km/h is a typical city driving speed.
  - The everyday traffic factor is random between 1.0 and 1.3, so some roads are normally a bit slower.
- **Why it matters:** this is exactly what makes the dynamic part possible. The jam multiplies the traffic factor, so the travel times change.

### A-4. Why Dijkstra runs once for every pair of places and is stored as a table
- **Problem:**
  - NN, 2-opt, ACO and Q-learning all ask "how long from stop *i* to stop *j*?" thousands of times. ACO alone asks about 800,000 times.
  - Running Dijkstra on every question would be very slow.
- **What we chose:** run Dijkstra once from each place and store the answers in a (stops+1)×(stops+1) table, the cost matrix. After any event, `refresh()` rebuilds the table.
- **Bonus:** we also store the actual roads (`paths`) so we can draw routes and cost the old roads after a jam. See A-8.
- **Viva line:** *"All planners only see the table, so they're independent of the map; changing the map just means rebuilding the table."*

### A-5. Why Nearest-Neighbour breaks ties by index
- **Problem:** if two houses are equally close, choosing randomly would give different routes on different runs. Then results would not repeat exactly.
- **What we chose:** on a tie, pick the smaller stop number. The same city always gives the same NN route.

### A-6. Why 2-opt comes after NN (and not something fancier)
- **Problem:** NN often creates crossing routes. It was 9.43% above the best route on average and 28% in the worst city.
- **Options:** 3-opt, Or-opt, or exact methods (more complex or too slow) versus 2-opt (simple and well known).
- **What we chose:** 2-opt. It removed most of NN's mistakes (average 1.65% above the best) and runs instantly.
- **Self-check we did:** on a crossed square it went from 6.0 to 4.0, exactly as expected.

### A-7. Why we tested the exact solver against brute force
- **Problem:** the exact solver is our ruler. If the ruler is wrong, every "% above optimum" number is wrong.
- **What we did:** on 5 cities with 7 stops, we compared Held–Karp against trying all 5,040 orders. They matched on every city. This is also an automated test.
- **Another check:** the travel-time table should be symmetric, because roads are two-way. The largest difference was 0.0000000000000036 (3.6e-15), which is only computer rounding. This confirmed the table is built correctly.

### A-8. Why the city stores roads and has `path_minutes` (needed after problem P4)
- **Situation:** Member D needed a truly "do nothing" strategy: the driver keeps the **same roads** even after the jam.
- **Problem:** the table only stores the *new best* roads after the jam, so it can't answer "how long do the *old* roads take now?"
- **What we added:** the city keeps each leg's road list, and `path_minutes(path)` re-prices those old roads with the new traffic.
- **Why it matters:** without this, "no re-plan" would secretly avoid the jam, and the benefit of adapting would be hidden.

### A-9. Why a new order gets the last number
- **Problem:** when a customer orders mid-route, the table must grow without renumbering the existing stops. Renumbering would break the plans already made.
- **What we chose:** `add_stop` adds the new customer at the end (index 16 in a 15-stop city) and rebuilds the table.

### Member A: likely "why" questions
- **"Why not real Google Maps data?"** → D2: we need identical, repeatable events for a fair comparison. Real maps are future work.
- **"Why is your baseline so weak?"** → It is what a real rider does. We also include 2-opt (a strong baseline) and the exact optimum as a ruler.
- **"How do you know your distances are right?"** → The symmetry check (3.6e-15) and the brute-force test of the exact solver.

---

# PART 4: YOUR SLIDES IN THE MID-SEM PRESENTATION (Member A: Environment & Baselines)

> The slides are split by what each of us learned: you present the slides about **your** part. The NSUT rules still say any member can be asked about any slide, so keep Part 1 and Part 3A fresh too.

| Your slide | Time | Revise first |
|---|---|---|
| Slide 1: Title | 0:30 | Part 1.6 (who built what) |
| Slide 2: Introduction | 1:00 | Part 1.1-1.3; A-3; Part 3A D1 |
| Slide 3: Objectives | 0:45 | Part 1.9 (stage table) |
| Slide 4: Technical Background I: Problem Model | 1:00 | A1-A6; Part 3B A-1 to A-7 |

## Slide 1: Title
**What to say (in your own words):** Good morning. We are presenting our B.Tech project, Adaptive Route Planning for Dynamic Delivery Systems using Ant Colony Optimization and Reinforcement Learning, under the guidance of [Supervisor]. Each member introduces themselves in one line: name and the part they built (A: city and baselines, B: ACO, C: Q-learning, D: dynamic re-planning and experiments).

## Slide 2: Introduction
**What to say (in your own words):** Think of a delivery rider with 15 parcels. He must visit every house and come back, as fast as possible. Two things make this hard. First, the order: 15 stops have about 1.3 trillion possible orders. Second, the day changes: a traffic jam appears or a new order comes in while he is already driving. Google Maps answers the fastest way from A to B. Our problem is different: which order to visit many stops, and how to re-plan when things change. Saving minutes on every round saves fuel and cost for delivery fleets.

**Be ready for:**
- Why not just use Dijkstra / Google Maps? (A: it solves A-to-B, not the order; we use it inside to build the travel-time table)

## Slide 3: Objectives
**What to say (in your own words):** We had five objectives, and each one is a stage we have completed: a seeded road-network simulator, baselines, Ant Colony Optimization, a Q-learning prototype, and re-planning after traffic spikes and new orders. Deliverables are tested code, comparisons over 10 simulated cities, figures, a live demo and the report.

**Be ready for:**
- Is your data real? (No: a synthetic seeded city, so every method faces identical events; real maps are future work)

## Slide 4: Technical Background I: Problem Model
**What to say (in your own words):** Our city is a graph: intersections are nodes, roads are edges. Each road's travel time is length times a traffic factor divided by 30 km/h. Dijkstra computes the fastest time between every pair of stops and gives us a table; every planner only reads this table. The goal is the minimum total route time C(pi). Our baselines are Nearest-Neighbour, always go to the closest house, and 2-opt, which untangles crossing legs. For small cities Held-Karp gives the exact best route, which we use only as a ruler.

**Your handover line:** Now [B] will explain how Ant Colony Optimization works.

**Be ready for:**
- Why travel time instead of distance? (A-3: jams change time, not distance)
- Why is TSP hard? (n! orders; 20 stops about 2.4 x 10^18)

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

## 5.2 Member A: your part at end-sem
- **Your experiments were repeated on 50 cities** (`python -m experiments.run_static 50` → `results/static_raw_50.csv`). New numbers at 8 stops: NN 7.07% above the optimum (found it in 11/50 cities), NN + 2-opt 0.99% (38/50), ACO 0.26% (44/50), ACO + 2-opt 0.24% (47/50), Q-learning 0% (50/50). At 20 stops: NN 109.07, NN + 2-opt 99.09, ACO 96.61, ACO + 2-opt 95.97 min.
- **Why the numbers moved from mid-sem:** different cities (seeds 0–49 instead of 0–9). The story is the same; the averages are now more trustworthy.
- **Your exact solver became even more important.** The "perfect judge" in the end-sem work is the same idea as Held–Karp: measure the best possible result first, before building something to reach it.
- **Your simple methods live on in "try all":** NN + 2-opt is one of the methods "try all" runs at every re-plan, and it is the "quick re-plan" whose promise the RL agent looks at (fact 2 of its 3 facts).
- **The 4-house street example** in `END_SEM_STORY.md` Part 1 is yours to present (slide 2). Practise it with your hands: shop in the middle, A at +1, B at −2, C at +4, D at −5.

## 5.3 Extra viva questions for Member A
- *Why are the 50-city numbers different from mid-sem?* Different random cities; 50 is a bigger, more reliable sample. The ranking of the methods did not change.
- *Is ACO really better than 2-opt at 8 stops?* Not proven: both are within 1% of the optimum and the test says the difference could be luck. At 20 stops ACO is proven better.
- *Why does the uncertain day use only 30 days?* Each day runs ACO many times and takes seconds; 30 days per size was enough for the main result to be proven.

## 5.4 Your slides in the END-SEM presentation (`docs/presentation/End_Sem_Presentation.pptx`)
Full script for every slide: `docs/presentation/END_SEM_SPEAKER_SCRIPT.md`.

### Slide 1: Title (0:30)
Good morning. We are presenting the final evaluation of our B.Tech project, Adaptive Route Planning for Dynamic Delivery Systems using Ant Colony Optimization and Reinforcement Learning, under the guidance of [Supervisor]. Each member says one line: name and the part they built. A: the city simulator and the simple methods. B: Ant Colony Optimization. C: the learning (RL) part. D: the changing-day simulator, the experiments and the statistics.

### Slide 2: Introduction and Problem (1:20)
Think of a delivery rider who leaves the shop with parcels for 4 houses on one long street: A is 1 minute to the right of the shop, B 2 minutes to the left, C 4 minutes to the right and D 5 minutes to the left. The rider must visit every house once and come back. The order matters. Going Shop, A, B, C, D, Shop zig-zags left and right and takes 24 minutes. Going Shop, A, C, B, D, Shop takes 18 minutes. With 4 houses there are only 24 orders, so we could try them all. With 15 houses there are about 1.3 trillion orders, so trying all of them is impossible. That is the first problem: choosing a good order fast. The second problem is that the day changes. A traffic jam appears on the road ahead, or a new order comes in while the rider is already driving. The plan made in the morning may no longer be good. Google Maps answers 'fastest way from A to B'. Our question is different: in what order should many stops be visited, and should the plan be changed when the road changes?

- Why not just use Google Maps? (A: it finds the fastest road between two points. It does not choose the order of 15 stops. We use the same idea, Dijkstra, inside our system to build the travel-time table.)
- Is the data real? (A: no, it is a simulated city with a fixed random seed, so every experiment can be repeated exactly. Real maps are future work.)

### Slide 3: Objectives (0:40)
We had six objectives. One, build a simulated city where we control the traffic. Two, build simple methods to compare against, plus an exact solver that gives the true best answer for small cases. Three, build Ant Colony Optimization. Four, build a learning agent with Q-learning. Five, make the system re-plan when a jam or a new order appears. Six, the end-semester objective: combine learning with ACO, and prove every claim with statistical tests on many cities, not just a few. All six are complete.

### Slide 7: Results I: Planning the Route (0:45)
Results on 50 different cities. At mid-sem we had only 10. On 20-stop cities, Nearest-Neighbour, which always goes to the closest house, takes 109.1 minutes on average. Adding 2-opt brings it to 99.1. ACO gives 96.6, and ACO plus 2-opt 96.0. So ACO is 12.5 minutes faster than Nearest-Neighbour and 2.5 minutes faster than Nearest-Neighbour with 2-opt, and both differences passed the statistical test. On small 8-stop cities, ACO is only 0.26 percent above the true best. Q-learning found the true best on all 50 small cities, but its table would need 22 million rows at 20 stops, so it cannot be used as a route planner.

- Is 2.5 minutes important? (A: for one van, a little. For a fleet doing many rounds a day, it adds up. And it is proven, not luck.)
