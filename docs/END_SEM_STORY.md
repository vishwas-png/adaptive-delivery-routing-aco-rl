# The Whole Project, Explained Simply (End-Sem)

This file tells the story of the project from start to finish, in plain words, so that **any member can explain any part** to the guide, including someone who is not an ML expert. Every number here comes from the result files (`results/*.csv`), the report (`docs/report/End_Sem_Report.tex`) and the statistics (`docs/STATS.md`).

How to use it:
- Read Parts 1–7 once, start to end. They follow the order of the slides.
- Part 8 is a list of likely questions with short answers. Practise saying them out loud.
- Part 9 is the live demo: what to type and what to say.

---

## Part 0: Who built what

| Member | Built | Explains on slides |
|---|---|---|
| A | The simulated city, the travel-time table (Dijkstra), the simple methods (Nearest-Neighbour, 2-opt), the exact solver, the 50-city static runs | 1, 2, 3, 7 |
| B | Ant Colony Optimization (ACO), warm start, "try all, keep the best", the perfect-judge check | 4, 8, 14, 15 |
| C | Q-learning router, the RL agent that decides when to re-plan, replay learning | 10, 11, 13 |
| D | Dynamic events, the uncertain-day simulator, the experiments, the statistical tests, the figures and the demo | 5, 6, 9, 12 |

---

## Part 1: The problem, with an example

### 1.1 The everyday situation

A delivery rider leaves the shop with parcels for several houses. The rider must visit every house once and come back to the shop. The **order** of the visits decides how long the round takes.

### 1.2 A small example: 4 houses on one street

Imagine one long, straight street. The shop is in the middle. The houses are at these driving times from the shop:

```
  D        B     Shop  A           C
 -5       -2      0   +1          +4      (minutes from the shop)
```

Driving time between two places is the gap between their numbers. For example, A (+1) to C (+4) is 3 minutes.

**Order 1: Shop → A → B → C → D → Shop**

| Leg | Time |
|---|---|
| Shop → A | 1 |
| A → B | 3 (from +1 to −2) |
| B → C | 6 (from −2 to +4) |
| C → D | 9 (from +4 to −5) |
| D → Shop | 5 |
| **Total** | **24 minutes** |

The rider zig-zags left, right, left across the shop again and again.

**Order 2: Shop → A → C → B → D → Shop**

| Leg | Time |
|---|---|
| Shop → A | 1 |
| A → C | 3 |
| C → B | 6 |
| B → D | 3 |
| D → Shop | 5 |
| **Total** | **18 minutes** |

Same houses, same rider, 6 minutes saved just by changing the order. This is the best order for this street.

### 1.3 Why we cannot just try every order

With 4 houses there are 4 × 3 × 2 × 1 = **24** possible orders. A computer can try all of them instantly.

With 15 houses there are 15 × 14 × … × 1 ≈ **1.3 trillion** orders. Even checking a million orders per second would take about 15 days. So for real numbers of stops we need a **clever method that finds a very good order quickly**, even if it does not check every order.

### 1.4 The second difficulty: the day changes

The plan is made in the morning. Then, while the rider is driving:
- a **traffic jam** appears on a road ahead, or
- a **new order** comes in.

The morning plan may now be bad. The question becomes: **should the rider change the plan (re-plan), and if yes, how?**

### 1.5 Why Google Maps is not the answer

Google Maps answers: *"What is the fastest road from A to B?"* That is a solved problem (Dijkstra's algorithm, 1959).

Our question is different: *"In what order should 15 places be visited, and should the order be changed when the roads change?"* We still use Dijkstra **inside** our system. It builds a table of travel times between every pair of places, and our planners choose the order using that table.

### 1.6 Problem statement (one sentence)

> Given a road network with changing traffic, a shop (depot) and delivery stops, find a visiting order with the least total travel time, and re-plan the rest of the route when a traffic jam appears or a new order arrives.

---

## Part 2: Existing solutions and the papers behind them

Think of the existing methods as a ladder, from simple to clever.

### 2.1 Exact methods: always the best answer, but slow

**Held–Karp (1962).** A clever way to find the true best order without trying all orders. It still becomes impossibly slow after about 15–20 stops.
*Our use:* we use it only as a **measuring stick** on small cities (8 stops), to know how far each method is from the true best.

### 2.2 Simple rules (heuristics): fast, but short-sighted

**Nearest-Neighbour:** always go to the closest house you have not visited yet.
On our street: from the Shop, the closest is A (1 min). From A, both B and C are 3 minutes away; it picks B. From B, the closest is D. Then C. Then home.
Shop → A → B → D → C → Shop = 1 + 3 + 3 + 9 + 4 = **20 minutes**, which is 2 minutes worse than the best.
It is short-sighted: it never thinks, *"if I go there now, I will have to come all the way back later."*

**2-opt (Croes, 1958):** take a route and reverse one section of it, if that makes the route shorter. Repeat until no reversal helps.
On our street: reverse the section "A, B, D" into "D, B, A": Shop → D → B → A → C → Shop = 5 + 3 + 3 + 3 + 4 = **18 minutes**. Fixed.
2-opt repairs most mistakes, but it can get stuck in a route that no single reversal improves, even though a better route exists.

### 2.3 Nature-inspired methods (metaheuristics): ACO

**Ant System (Dorigo, 1996)** copies how real ants find short paths to food. Real ants leave a smell called *pheromone*. Shorter paths get walked more often, so they collect more smell, so more ants follow them.

In the computer:
1. 20 virtual ants each build a full route. At each step an ant prefers houses that are **close** and roads that have **more pheromone**.
2. Short routes leave more pheromone on their roads.
3. Old pheromone slowly **evaporates**, so bad old choices are forgotten.
4. Repeat 100 times. The pheromone concentrates on the roads of good routes.

Why we chose ACO: the pheromone is a **memory**. When the day changes, the memory of good roads can be reused instead of starting from zero. **Guntsch and Middendorf (2001)** showed this for changing problems. That is our *warm start*.

### 2.4 Learning methods: Reinforcement Learning (RL)

**Q-learning (Watkins and Dayan, 1992).** An agent learns by trial and error. It keeps a table: *"in this situation, how good is each choice?"* After each try it updates the table with what happened. Like a new rider who slowly learns the area by doing many rounds.

**Deep RL (Mnih 2015; Nazari 2018; Kool 2019).** Replaces the table with a neural network. These methods get very close to the best routes, but need a GPU and hours of training.

**Ant-Q (Gambardella and Dorigo, 1995)** mixed ACO and Q-learning. It inspired our idea of combining the two.

### 2.5 Changing (dynamic) problems

**Psaraftis (1988), Pillac et al. (2013)** describe delivery problems where things change during the day. The two main changes are new orders and changing travel times, which are exactly our two events.

### 2.6 Papers we used after mid-sem

**Rollout (Bertsekas, Tsitsiklis and Wu, 1997).** To judge a decision, simulate the future once with that decision and once without it, and compare. This became our *replay practice* (Part 4.4).

**Fair comparison of algorithms (Demšar 2006, Wilcoxon 1945, Holm 1979).** How to check whether one method is really better than another, or only looked better by luck (Part 4.5).

### 2.7 The gap we fill

Many papers study one method at a time, on their own test problems. We put the simple rules, ACO and RL **side by side in the same changing city**, with the same events, and check every claim with statistics. We also ask a practical question: **where in a delivery system is learning actually useful?** We do not claim a new algorithm.

---

## Part 3: Stages 1–5 (before mid-sem)

| Stage | What we did | Why | What it led to |
|---|---|---|---|
| 1 | Wrote the problem as maths: a route is an order; its cost is the sum of leg times | So every method is judged by the same number | A clear goal: minimise total minutes |
| 2 | Built a simulated city: 8 × 8 grid of crossings, some roads removed, random traffic on each road; Dijkstra builds the travel-time table | Real map data is messy. With a simulator we can create jams and orders on demand, and repeat every experiment exactly (same seed = same city) | A test-bed for all methods |
| 3 | Nearest-Neighbour, 2-opt, and the exact Held–Karp solver | To have something to beat, and to know the true best on small cities | Showed how far simple rules are from the best |
| 4 | ACO: 20 ants × 100 rounds | Closest to the best among fast methods; pheromone can be reused after a change | ACO became our main planner |
| 5 | Dynamic events: a jam on the road ahead + a new order; 6 ways to re-plan from where the van is now. Also a Q-learning router | To test adapting to change. Q-learning to see how well a learning agent plans routes | Re-planning saves time; Q-learning cannot grow to big cities |

**What we learned about Q-learning in Stage 5:** it found the true best route on 8-stop cities, but its table has one row for every *(where am I, which houses are done)* pair. That is (n+1) × 2ⁿ rows: 2,304 rows at 8 stops, but **22 million** at 20 stops. Training needs grow in the same way. So it cannot be our route planner for real sizes.

**The mid-sem plan for after mid-sem:** Stage 6, a hybrid where RL helps ACO. Stage 7, scale up (maybe Deep RL) and add statistical tests. Stage 8, the final system.

---

## Part 4: After mid-sem: what we did and why

### 4.1 First, a check: is there anything for RL to learn? (the "perfect judge")

The mid-sem idea was: *when a jam happens, let RL choose which re-planning method to use* (keep roads, 2-opt, fresh ACO, warm ACO…).

Before spending weeks on it, we asked: **what is the best possible result of choosing well?** We imagined a *perfect judge* who always knows which method will turn out best, and measured it on 50 more cities with different jam strengths and sizes.

| | 15 stops | 25 stops |
|---|---|---|
| Always warm ACO | 105.75 min | 162.41 min |
| Perfect judge | 104.80 min | 160.70 min |
| "Try all, keep the best" | **104.80 min** | **160.70 min** |

So choosing well is worth 1 to 1.7 minutes. **But a simple rule gets all of it:** run every method (all of them together take about a second) and keep the fastest plan. Once the jam has happened, the new travel times are known, so we can simply calculate which plan is fastest. There is nothing to *guess*, so there is nothing to *learn*.

**Conclusion:** an RL agent choosing the method could at best tie with "try all". We needed a question that has no easy answer.

### 4.2 A harder question: the uncertain day

In real life, **a jam does not last forever**, and the rider does not know when it will clear. That creates a real dilemma:
- Re-plan around the jam now. If the jam clears in 5 minutes, the detour was wasted.
- Keep the plan and drive into it. If the jam lasts an hour, that was a mistake.

So we built a second simulator: a **full uncertain day**.
- 1 to 3 jams appear at random times, with random strength (2, 3 or 5 times slower) and size.
- Each jam **clears after a hidden time**.
- 1 to 3 new orders arrive during the day.
- At every stop, the van learns what changed since the last stop and must decide what to do.
- Every policy faces **exactly the same day**, so the comparison is fair.

Results over 30 days:

| Policy | 15 stops | 25 stops | Days worse than "never re-plan" |
|---|---|---|---|
| Never re-plan | 102.49 min | 154.30 min | – |
| Always re-plan with 2-opt | 102.42 | 157.68 | 7 / 15 of 30 |
| Always re-plan with warm ACO | 101.47 | 154.22 | 8 / 10 of 30 |
| **Try all, keep the best, at every change** | **100.29** | **152.34** | 2 / 1 of 30 |

**Re-planning with one fixed method is a gamble.** "Try all" is the only policy that saves time reliably: about 2 minutes a day, proven by the statistical test.

*An honest correction:* our first run used only 8 days and suggested that re-planning **hurts** on such days. With 30 days it did not hold. This is one reason we added statistical testing (Part 4.5).

### 4.3 RL attempt 1: learning from whole days (failed)

Now RL has a real question: **at this stop, should we re-plan (try all) or keep the plan?**

What the agent looks at (only 3 simple facts):
1. **Stops left:** few, some or many.
2. **Promise:** how much faster a quick re-plan would be right now: none, small (up to 2%) or big.
3. **Jam age:** no jam, a new jam, or an old jam.

3 × 3 × 3 = **27 situations**, whatever the size of the city. Compare that with the 22 million rows of the mid-sem route table. For each situation the agent learns: keep or re-plan.

We trained it with Q-learning on 600 practice days. **It lost about 1 minute a day** compared with "try all".

**Why it failed: noise.** One day differs from another by 20–30 minutes (different city, different jams). One decision changes a day by about 1 minute. The agent is trying to hear a whisper in a noisy room.

*Medicine example:* to test a medicine, you give it to patient X and not to patient Y, and compare. But X and Y differ in age, weight and health, and those differences are far bigger than the effect of the medicine. You learn nothing.

### 4.4 RL attempt 2: replay practice (worked)

The fix: **test on the same patient twice.**
1. Play a practice day with "try all" at every decision. Write down the total minutes.
2. Replay **exactly the same day**, the same jams and the same orders, but at decision number k choose "keep" instead.
3. The difference in total minutes is exactly what decision k was worth. No noise.

This is the rollout idea of Bertsekas (Part 2.6). It is allowed because practice happens in the simulator. In the final test, the agent sees only the present (the 3 facts).

What the replay showed, over 702 decisions on 150 practice days:

| Effect of re-planning | Decisions |
|---|---|
| No difference at all | 639 (91%) |
| Helped | 43 (6%) |
| Hurt | 20 (3%) |

Most of the time "try all" picks the same order the van already has, so it makes no difference. The agent's rule for each of the 27 situations is simple: **re-plan if, on average, it helped in practice.** It learned to **keep the plan when a jam has just started** (a new jam may clear soon), and to re-plan otherwise.

### 4.5 Proving it: statistical testing

**Why:** small samples can mislead. With 8 days, "re-planning hurts". With 30 days, it doesn't. With the mid-sem 10 cities, only **one** of our claims survived a proper test. So we re-ran everything on **50 cities** (30 days for the uncertain day, because each day is slow to simulate).

**Wilcoxon signed-rank test (1945), in simple words:** compare two methods **city by city**. For each city, note which method won and by how much. If one method wins most cities, especially by big margins, it is probably really better. The test gives a **p-value**: the chance of seeing such a result if the two methods were actually equal. Below 5% means "very unlikely to be luck".

Why not the usual t-test? Our differences have outliers and many exact ties. Wilcoxon does not assume a bell-shaped distribution, and Demšar (2006) recommends it for comparing algorithms.

**Holm correction (1979), in simple words:** we made 45 comparisons. If you test 45 things at a 5% luck level, about 2 will look "proven" just by chance, like flipping many coins and finding a lucky one. Holm makes the bar stricter when there are many tests. Only results that pass after this correction are called proven.

**Confidence interval:** a range that probably contains the true average saving, for example "2.5 minutes, between 1.3 and 3.8".

**What is proven:**
- ACO beats Nearest-Neighbour (8 and 20 stops) and Nearest-Neighbour + 2-opt (20 stops).
- Re-planning after a jam beats keeping the plan.
- Warm ACO beats Nearest-Neighbour + 2-opt at 25 stops.
- On the uncertain day, "try all" beats never re-planning.

**Not proven (could be luck):**
- Warm ACO vs fresh ACO. At mid-sem we said warm start looked better. With 50 cities the extra gain is 0.3–1 minute and not proven, so **we corrected that claim**.
- Any difference between ACO, 2-opt and Q-learning on 8 stops (all are within 1% of the best).
- The learned rule vs "try all" (they are equal).

---

## Part 5: Final results

**Route planning (50 cities, 20 stops):**

| Method | Average route time |
|---|---|
| Nearest-Neighbour | 109.07 min |
| NN + 2-opt | 99.09 min |
| ACO | 96.61 min |
| ACO + 2-opt | 95.97 min |

ACO is **12.5 minutes faster** than Nearest-Neighbour and **2.5 minutes faster** than NN + 2-opt. Both are proven. On 8 stops, ACO is 0.26% above the true best. Q-learning found the true best on all 50 small cities, but cannot grow to 20 stops.

**Re-planning after a jam (50 cities):** saves 2.5–4.4 minutes per round (proven).

**Deciding when to re-plan (30 unseen days):**

| Policy | 15 stops | 25 stops | Re-plans per day |
|---|---|---|---|
| Never re-plan | 102.49 | 154.30 | 0 |
| Try all, at every change | 100.29 | 152.34 | 4.7–4.9 |
| Hand-written rule (re-plan only if the promise is big) | 100.47 | 152.74 | 0.6 |
| RL attempt 1 (whole days) | 101.14 | 153.30 | 2.1 |
| **RL replay rule** | **100.28** | **152.45** | **3.0** |

**The honest bottom line:** the learned rule does **not** drive less than "try all". It drives **the same**, with **about 40% fewer re-plans** (less computing), and it worked on 25-stop days even though it practised only on 15-stop days. The replay explains why the gain is small: 91% of decisions make no difference.

**The final system:** ACO plans the route; the RL decision layer decides when ACO (and the other methods) should re-plan.

---

## Part 6: Why we did not use Deep RL, and how we found out

The mid-sem plan said: *"Stage 7: scale up with Deep RL (DQN)."* The reason was the 22-million-row table. Here is how the results removed that reason, step by step.

1. **As a route planner, RL would compete with ACO.** ACO is already 0.26% from the best on small cities and is proven better than the simple rules on 20 stops. Published Deep RL routing methods come close to strong classical methods at these sizes, but generally do not beat them. So the most Deep RL could do here is tie ACO, after hours of GPU training.

2. **As a decision layer, the table no longer explodes.** We changed *what* RL decides. Instead of "which house next" (22 million situations), it decides "keep or re-plan" from 3 facts (27 situations). It moved from 15 to 25 stops without retraining. A neural network is used when a table is too big, and ours is not.

3. **We measured how much there is left to gain.** This is the key point. The replay (Part 4.4) told us the value of every decision: 91% make no difference, and our 27-row table already matches the best simple rule. A bigger, smarter model can only find gains that exist, and the measurement shows there is very little left.

4. **Practical costs.** Deep RL needs a GPU, many training runs with different seeds to be tested fairly with statistics, and it is hard to explain why it made a decision.

**How to say it to the guide:**
> "We did not skip Deep RL because it was difficult. We measured the maximum possible gain first. In the route-planning role, ACO is already near the best. In the decision role, a 27-row table works at any size and already equals the best simple rule, and the replay shows 91% of decisions don't change anything. So Deep RL had almost nothing left to improve in our setting. It becomes useful for much bigger problems, which is in our future work."

---

## Part 7: Limitations and future scope

**Limitations (say them before you are asked):**
- The city is simulated, not a real map.
- One van, no capacity limit, no customer time windows.
- The van reacts only at stops, not in the middle of a road.
- The savings are a few minutes per round. That is small for one van, but adds up across a fleet and many rounds a day.

**Future scope:**
1. **Real maps** from OpenStreetMap with recorded travel times.
2. **Many vans**, with capacity and delivery time windows. Then "which van takes the new order?" gives the learning part much more to decide.
3. **Reacting mid-road**, not only at stops.
4. **Settings where timing matters more:** a cost for every change of plan (drivers dislike frequent changes), or predictable rush hours that a learner could anticipate.
5. **Deep RL for very large problems** (100+ stops, many vans), where a trained network could plan faster than ACO.
6. **Ant-Q-style mixing:** use learned values to set the starting pheromone.
7. **Tuning study** of ACO settings and the warm-start reset strength.

---

## Part 8: Likely questions and short answers

**Q: Is your data real?**
No. It is a simulated city with a fixed random seed, so every result can be repeated exactly and we can create jams on demand. Real maps are future work.

**Q: What is new in your project?**
No new algorithm. The contribution is a careful, repeatable comparison of simple rules, ACO and RL in the same changing city, checked with statistics, and the finding of where RL is useful: deciding *when* to re-plan, not *which route*.

**Q: Why ACO and not a genetic algorithm?**
ACO keeps a memory (pheromone) that can be reused after the day changes. It also gave the best routes in our tests.

**Q: Your RL did not beat the simple rule. Is the project a failure?**
No. It matched the best rule with about 40% fewer re-plans, and it transfers to bigger cities. More importantly, we measured *why* the gain is limited (91% of decisions don't matter). A clear, proven negative result is a valid research result.

**Q: Isn't replay cheating? It knows the future.**
Only during practice in the simulator, the way a pilot trains in a flight simulator. In the final test on unseen days, the agent sees only the present: stops left, promise and jam age.

**Q: Why did you change the plan after mid-sem?**
A measurement (the perfect-judge check) showed the original plan could at best tie with a simple rule. Building it anyway would have wasted the time.

**Q: What does p < 0.05 mean?**
If the two methods were really equal, a difference this big would happen by luck less than 5% of the time. We also used Holm correction because we made 45 comparisons.

**Q: Why 50 cities and not 10?**
With 10 cities, only one claim survived the statistical test. Small samples can mislead; our 8-day run even pointed the wrong way.

**Q: Why did warm-start ACO lose its advantage?**
It did not get worse. With 50 cities its extra gain over fresh ACO was small (0.3–1 minute) and the test says it could be luck. We report that honestly.

**Q: Why not just always use "try all"?**
You can, and it is a strong choice. The learned rule gives the same driving time while re-planning 40% less often, which matters when re-planning is expensive (big cities, many vans, or drivers who dislike frequent changes).

**Q: How long does re-planning take?**
One "try all" re-plan takes about 0.6 seconds at 15 stops and about 1 second at 25 stops on a laptop. ACO is the slowest part.

**Q: How does the van know about a jam?**
In the simulator, when the van reaches a stop it is told what changed since the last stop. In real life this would come from a traffic feed.

---

## Part 9: Live demo

**Best visual: the animated map.** `python visualize_day.py` (seed 12 by default) plays one uncertain day on three maps side by side: never re-plan, try all, and the learned rule. The vans drive in real time, jams appear and clear as red zones, new orders pop up as stars, and a banner under each map shows every decision with the situation the agent saw. On seed 12, both re-planning policies end at 113.4 min against 118.6 for never re-planning, and the learned rule uses 3 re-plans instead of 4. Say: *"Same day three times. Watch the banners: the learned rule keeps the plan when a jam has just started, and re-plans otherwise."* `--seed 8` is another good day; a saved copy is in `results/figures/day_animation_seed12.gif` in case the window does not open.

**Text demo:**

Command (takes 30–60 seconds):

```
python demo.py            # seed 0
python demo.py --seed 3   # a different day
```

What to say at each step:

| Step | On screen | Say |
|---|---|---|
| 1 | City: crossings, roads, stops | "This is our simulated city. Dijkstra builds the travel-time table." |
| 2 | NN vs NN+2-opt vs ACO | "Same city, three planners. ACO gives the shortest morning plan." |
| 3–4 | Van drives, jam + new order | "Five stops later, a jam appears ahead and a new order comes in." |
| 5 | Table of re-planning methods | "Every method re-plans from where the van is now. Compare with keeping the old plan." |
| 6 | Figure saved | Open `results/figures/demo_2_before_after.png`: "Left: morning plan. Right: adapted plan avoiding the jam." |
| 7 | List of the day's events with times | "Now a full uncertain day. Jams clear at times the van does not know." |
| 8 | Never / Try all / Learned rule | "Same day, three ways of deciding when to re-plan." |

**Important about seed 0:** on this particular day, "try all" drives 12.6 minutes **more** than never re-planning, because it detoured around jams that cleared soon after. The learned rule kept the plan at the new jams and lost nothing. Say: *"This is one day. Over 30 days, 'try all' saves about 2 minutes a day on average, and the learned rule matches it with fewer re-plans. Single days vary a lot, which is exactly why we used 30 days and statistics."*
