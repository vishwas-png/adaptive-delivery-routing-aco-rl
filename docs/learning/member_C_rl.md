# Learning Guide: Member C, Reinforcement Learning / Q-learning (The Apprentice Driver)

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

# PART 2: MEMBER C DEEP DIVE (Reinforcement Learning / Q-learning, "The Apprentice Driver")

**You own:** `rl/q_learning.py`, `experiments/run_rl.py`
**You must explain deeply:** agent, environment, state, action, reward, policy, episode, value, Q-value, the Q-learning update, learning rate, γ, ε-greedy, training vs greedy evaluation, convergence, and the state explosion (why a table does not scale).
**Study time:** about 4 hours. RL is the part professors probe the most, so go slowly.

## C1. What is Reinforcement Learning, in one story

**Real world:** a new delivery boy, Sonu, joins in a new city. Nobody gives him a map of the best orders. Each day he:
1. picks the next house (sometimes randomly, sometimes what he thinks is best),
2. notices how long the drive took (a "punishment": more minutes is worse),
3. slowly updates his memory: "from house 3, going to house 7 next worked out well overall."

After thousands of days, he knows the best order without thinking. **That is RL: learning by trial and error from rewards, with no teacher giving correct answers.**

How it differs from the ML you studied before:
- **Supervised learning** (e.g. spam detection) learns from labelled examples (the "correct answer" is given).
- **RL** has no correct answer given. It learns from **reward** after trying things.

## C2. The RL vocabulary, mapped to our project

| RL word | Plain meaning | In our project | In `rl/q_learning.py` |
|---|---|---|---|
| **Agent** | the decision maker | the driver choosing "which stop next" | `QLearningRouter` |
| **Environment** | the world that reacts | the city's travel-time table | `cost_matrix` |
| **State s** | the situation right now | (where am I, which stops are done) | `(position, mask)` |
| **Action a** | a choice | drive to one of the undelivered stops | `action` |
| **Reward r** | a score for the action | **minus** the minutes of that drive (scaled) | `reward = -leg / self.scale` (line 89) |
| **Episode** | one full attempt | one delivery round: depot → all stops → depot | one pass of the `while` loop |
| **Policy π** | the rule for choosing actions | "pick the action with the highest Q" (after training) | `greedy_route()` |
| **Q(s, a)** | how good action a is in state s, counting *all future* reward | expected total (negative) minutes from here if you go to a next | `q_table[position, mask, action]` |

**Why negative minutes as reward?** RL *maximises* reward. Maximising (−minutes) means minimising minutes. Example: a route of 60 min has total reward about −60/scale, and one of 70 min about −70/scale. The first is higher, so it is better.

**Why include "which stops are done" in the state?** Knowing only "I'm at house 3" is not enough. The right next move depends on what's left. This makes the problem **Markov**: the state contains everything needed to decide. That is what "MDP" (Markov Decision Process) means.

**The bitmask, simply:** with 8 stops, "done" is stored as an 8-digit binary number. `00100101` means stops 0, 2 and 5 are done. It is one integer (37), so it can be used as a table index.

## C3. Value and Q-value

**Value V(s):** "how good is it to *be* here?" For example: "standing at house 3 with 4 houses left, expect about 20 more minutes."
**Q-value Q(s, a):** "how good is it to be here **and** do this action?" For example: "at house 3 with 4 left, going to house 7 next means about 18 more minutes, but going to house 2 next means about 25."

If you knew the true Q for every (state, action), the best policy is trivial: **always pick the action with the highest Q.** Q-learning is a way to *learn* Q from experience.

## C4. The Q-learning update rule (the heart of it)

After each step (state s, action a, reward r, new state s′):

```
Q(s,a) ← Q(s,a) + α × [ r + γ × max over a′ of Q(s′,a′)  −  Q(s,a) ]
                           \________________________________/
                                      "target"
                          \_________________________________________/
                                    "error" (surprise)
```
- **Target** = what I just got (r) + the best I can expect from the new situation.
- **Error** = target − my old belief. If it is positive, it went better than expected; if negative, worse.
- **α (learning rate)**: how far to move toward the target. We use **0.5**.
- **γ (discount)**: how much future reward counts. We use **1.0**, meaning every minute counts equally whether it's now or later.
- On the **last** delivery, the reward also includes the drive back to the depot, and there is no future (target = r).

**Tiny numeric example:** Q(s,a) = −2.0, the drive gave r = −1.0, and the best Q in the next state is −0.5.
Target = −1.0 + 1.0 × (−0.5) = −1.5. Error = −1.5 − (−2.0) = +0.5.
New Q = −2.0 + 0.5 × 0.5 = **−1.75**. The belief moved halfway toward the target.

In code: lines 91–99 of `rl/q_learning.py`.

**Why is it called "off-policy"?** The update uses `max Q(s′, ·)`, the best action, even if the agent actually explores randomly next. So it learns the value of the *best* behaviour while *behaving* partly randomly. (SARSA, a related method, would use the action actually taken next.)

## C5. Exploration vs exploitation: ε-greedy

**Real world:** if Sonu always goes to his current favourite next house, he never discovers a better order (**exploitation only**). If he always picks randomly, he never uses what he learned (**exploration only**).

**ε-greedy:** with probability ε pick a random allowed stop, otherwise pick the highest-Q stop (lines 79–82).
- ε starts at **1.0** (fully random: learn the city) and **decays exponentially** to **0.01** by the end (almost always use knowledge). The decay is on line 70 and applied on line 105.

**Optimistic start (important for our curve):** the Q-table starts at **0**, but all real rewards are negative. So an untried action (Q = 0) *looks better* than any tried one. Even when acting "greedily", the agent is pushed to try new things. This explains the shape of our training curve (C7).

## C6. Why tabular Q-learning, and why it can't scale (the state explosion)

"Tabular" means we store **one number per (state, action)** in a big table (`np.zeros((m+1, 2**m, m))`, line 65).

Number of states = (stops + 1) × 2^stops:
| Stops | States | Q-table entries (× actions) |
|---|---|---|
| 8 | 2,304 | 18,432 |
| 10 | 11,264 | 112,640 |
| 15 | 524,288 | about 7.9 million |
| 20 | 22,020,096 | about 440 million |

Every extra stop **doubles** the states. And every state must be visited many times to learn. That's why:
- the code refuses more than 14 stops (line 57),
- we show RL only on small cities (8–10 stops),
- figure `08_rl_state_explosion.png` shows this growth. It is the measured reason why a larger-scale method (a function approximator such as DQN, which learns a formula instead of a table) is **future work, after mid-sem**.

## C7. Our results (from `results/rl_*.csv`)

**Training curve, 8 stops, seed 0** (`07_rl_training_curve_seed0.png`):
- **Green line:** the cost of each practice round, averaged over 200 rounds. It starts at about 120 min (random), stays high until about 6,000 episodes, then falls smoothly to about 66 as ε shrinks.
- **Blue line:** the route you get if you stop training at that moment and follow the Q-table greedily. It jumps around (70–135 min) for the first about 6,000 episodes, then suddenly drops to the **optimum 65.71** and stays there.
- **Why the sudden jump?** Optimistic start: until nearly every action along the good paths has been tried, untried actions (Q = 0) keep hijacking the greedy route. Once they have all been tried, the true values take over. Also, the green line includes exploration moves, so it stays a bit above the optimum even at the end.

**How much practice is needed (5 cities each):**
| Stops \ episodes | 2k | 5k | 10k | 20k | 40k | 60k |
|---|---|---|---|---|---|---|
| 6 | ✅ 5/5 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 8 | ❌ 0/5 | ❌ 0/5 | ✅ 5/5 | ✅ | ✅ | ✅ |
| 10 | ❌ | ❌ | ❌ | ❌ 0/5 | ✅ 5/5 | ✅ |

This is an **all-or-nothing** pattern: with too little training the greedy route is bad (about 35–72% worse), and with enough it is optimal. Bigger cities need much more training.

**Compared with the other methods (8 stops, 10 cities):** Q-learning found the optimum in **10/10**, as did ACO + 2-opt, but it took about 1.3 s vs about 0.15 s for ACO. It must be **retrained from scratch for every new city**, and it cannot run at 20 stops.

## C8. Problems we hit (tell these stories in the viva, they show real understanding)
1. **Learning rate 0.1 failed** (routes 30–85% worse than optimal at 8 stops). With 0.5 it was optimal on 5/5. Reason: our environment is **deterministic** (the same action always gives the same minutes), so large steps are safe. 0.1 is a textbook default meant for noisy environments.
2. **10 stops needed 40k episodes**, which is how we discovered the state explosion in practice.
3. **The weird-looking training curve** is explained by the optimistic initialisation.

## C9. Honest position of RL at mid-sem
- ✅ Working, tested Q-learning that learns optimal orders on small cities.
- ⚠️ **Preliminary / small-scale**: it is not used in the dynamic re-planning experiments. If the city changes, the table would need retraining.
- ❌ Not yet connected to ACO. That combination is planned after mid-sem.

## C10. Run it yourself
```bash
source .venv/bin/activate
python -c "
from environment.city import City
from rl.q_learning import QLearningRouter
from baseline.exact import held_karp
from utils.metrics import route_cost
M = City(n_stops=8, seed=0).cost_matrix
for lr in (0.1, 0.5):
    q = QLearningRouter(n_episodes=20000, learning_rate=lr, seed=0)
    r = q.train(M)
    print('lr', lr, 'learned', round(route_cost(r, M), 2), 'optimum', round(route_cost(held_karp(M), M), 2))
print('Q-table shape', q.q_table.shape)
"
```
Expected: lr 0.1 gives a bad route (about 121.6 min in our earlier run), and lr 0.5 gives the optimum 65.71. The Q-table shape is (9, 256, 8).
Full experiment: `python -m experiments.run_rl` (about 2.5 minutes).

## C11. Viva questions for Member C

### Basic
**Q1. Define state, action and reward in your project.**
- *Ideal:* "State = (current location, set of delivered stops as a bitmask). Action = the next undelivered stop. Reward = minus the travel time of that leg, scaled by the average leg time. The last step includes the return to the depot."
- *Wrong:* "The state is the current location." That misses the visited set, so it's not Markov.
- *Follow-up:* "Why negative reward?" RL maximises reward, and maximising negative time means minimising time.

**Q2. What is a Q-value?**
- *Ideal:* "The expected total future reward if I'm in state s, take action a, and then act optimally. For us, roughly minus the remaining minutes of the round."

**Q3. What is an episode here?**
- *Ideal:* "One complete delivery round from the depot through all stops and back. We trained 20,000 of them for 8 stops."

**Q4. What is ε-greedy? What values did you use?**
- *Ideal:* "With probability ε take a random allowed action, otherwise the best-Q action. ε decays exponentially from 1.0 to 0.01 over training: explore first, exploit later."

### Intermediate
**Q5. Write the Q-learning update and explain every symbol.**
- *Ideal:* Q(s,a) ← Q(s,a) + α[r + γ max Q(s′,a′) − Q(s,a)], with α = 0.5 and γ = 1. Explain target vs error, using the numeric example in C4.
- *Follow-up:* "Difference from SARSA?" SARSA uses the Q of the action actually taken next (on-policy). Q-learning uses the max (off-policy).

**Q6. Why γ = 1? Isn't γ usually 0.9 or 0.99?**
- *Ideal:* "Our episodes always end after exactly n+1 steps, so the sum of rewards is finite even without discounting. We care about *total* time, and a minute at the end costs as much as a minute at the start. With γ < 1 the agent would undervalue the long drive back to the depot."

**Q7. Why did you choose Q-learning and not DQN or PPO?**
- *Ideal:* "The state space is small enough for a table up to about 10 stops. A table is exact, easy to inspect and trains in seconds. DQN/PPO add neural networks and many hyper-parameters, with no benefit at this size. We measured the state explosion that will force us to use function approximation later."

**Q8. How do you know it converged?**
- *Ideal:* "The greedy route stops changing and equals the Held-Karp optimum (65.71 for seed 0). Across 10 cities at 8 stops, it found the optimum every time."

### Difficult
**Q9. Why does the greedy curve jump suddenly instead of improving gradually?**
- *Ideal:* "Optimistic initialisation. The Q-table starts at 0 and all rewards are negative, so untried actions look best. The greedy route keeps selecting untried actions until almost all relevant ones are tried, and then it snaps to the learned best route."

**Q10. Why learning rate 0.5, when textbooks say 0.1?**
- *Ideal:* "Our environment is deterministic, so there's no noise to average. We tested 0.1 and it gave routes 30–85% worse after 20k episodes, while 0.5 and 1.0 found the optimum on 5/5 cities. We chose 0.5."
- *Follow-up:* "Would 0.5 be okay with random traffic?" Probably not. With noisy rewards a smaller α (or one that decays) is needed to average out the noise.

**Q11. Does your RL agent generalise to a new city?**
- *Ideal:* "No. The Q-table is tied to one specific city and its stops. A new city or changed traffic needs retraining. That's a key limitation, and a reason for function-approximation methods later."

**Q12. How many states for 15 stops? Can you train it?**
- *Ideal:* "(15+1) × 2¹⁵ = 524,288 states, times 15 actions, is about 7.9 million Q-values. It would fit in memory, but each would need many visits, so training would take far too long in Python. Our code limits it to 14."

### Implementation-specific
**Q13. Where do you prevent visiting a stop twice?**
- *Ideal:* "`allowed = [a for a in range(m) if not (mask >> a) & 1]` (line 76). Only stops whose bit is 0 can be chosen."

**Q14. Why divide the reward by `self.scale`?**
- *Ideal:* "It keeps Q-values around −1 per leg regardless of city size or units, so the same learning rate behaves consistently. It doesn't change which route is best."

**Q15. How do you evaluate during training?**
- *Ideal:* "Every `eval_every` episodes we run `greedy_route()` (no exploration) and record its true cost. That's the blue line in the figure."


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

## 3B. Member C: why Q-learning is built this way, and the problems we hit

### C-1. Why Q-learning (and not SARSA, DQN or PPO)
- **Options:**
  - **Q-learning:** a table, learns the best behaviour even while exploring.
  - **SARSA:** also a table, but learns the value of what it *actually* does, including random moves.
  - **DQN and PPO:** neural networks; powerful, but heavy.
- **What we chose:** Q-learning.
  - Our city is small enough for a table (10 stops or fewer).
  - We want the *best* route, not a "safe while exploring" route. That is exactly what the max in Q-learning targets.
  - Everything can be checked by hand.
- **Why not DQN now:** it would add a neural network, many settings and days of debugging, with **no benefit** at 8–10 stops. We measured when the table stops working (C-6), and that measurement is our reason for DQN after mid-sem.

### C-2. Why the state is "where I am **+ which stops are done**"
- **Problem:** if the state were only "I'm at house 3", the right next move would depend on what's left, which the agent can't see. The same state would need different answers, and learning breaks.
- **What we chose:** add the set of delivered stops, stored as one number (a bitmask). For example, 00100101 means stops 0, 2 and 5 are done.
- **Real-world picture:** a rider at the same corner decides differently at 10 am (8 parcels left) than at 1 pm (1 parcel left).

### C-3. Why the reward is **negative** travel time, and why it's divided by the average leg
- **Negative:** RL always tries to *maximise* reward. We want to *minimise* time, so reward = −time.
- **Divided by the average leg time:** it keeps Q-values around −1 per leg for any city size. One learning rate then works everywhere, and the best route is unchanged.
- **Last step:** its reward includes the drive back to the depot. Otherwise the agent would happily finish far away from the depot.

### C-4. Why γ = 1 (no discounting)
- **Problem:** the textbook γ = 0.9 or 0.99 makes future minutes count *less* than current ones. The agent would then underrate the long drive back to the depot at the end.
- **Why γ = 1 is safe:** every round always ends after exactly stops + 1 moves, so the total can't blow up.

### C-5. Problem P1: our first Q-learning results were terrible
- **Situation:** first run on 8-stop cities, textbook settings (learning rate 0.1, 20,000 practice rounds).
- **What happened:** the learned routes were much worse than the best, and even worse than the simple NN + 2-opt:

  | City | Q-learning (lr 0.1) | True best | NN + 2-opt |
  |---|---|---|---|
  | 0 | **121.62** | 65.71 | 65.71 |
  | 1 | 65.35 | 46.68 | 46.68 |
  | 2 | 89.03 | 57.38 | 59.64 |
- **How we caught it:** only because we had the exact-best ruler (D4). Without it, we might have reported these numbers.
- **Why it happened:** a learning rate of 0.1 means each update moves the belief only 10% of the way. The news "this route is good" must travel back through 9 steps, so 20,000 rounds weren't enough.
- **What we tried** (5 cities each): learning rate 0.5 → best route in 5/5; 1.0 → 5/5; 0.5 with 50k rounds → 5/5; a different ε end value → 5/5.
- **What we chose:** **0.5**. It is safe because our city is **deterministic**: the same move always costs the same minutes, so there's no noise to average out. (With random traffic we would need a smaller rate.)
- **Viva line:** *"Textbook settings assume noisy environments. Ours is deterministic, so a bigger learning rate is safe, and we verified that against the exact optimum."*

### C-6. Problem P2: 10 stops failed even after the fix
- **What happened:** with learning rate 0.5 and 20,000 rounds, 10-stop cities failed on **every** city (routes about 68% worse).
- **Why:** 10 stops has about 5× more states than 8 stops (11,264 vs 2,304), so it needs much more practice.
- **What we did:** we did not hide it. We turned it into an experiment: 6/8/10 stops × 6 training budgets × 5 cities.
  - 8 stops needs **10k** rounds.
  - 10 stops needs **40k** rounds.
  - It's all-or-nothing: either optimal or much worse.
- **Why it matters:** this is the measured proof that a table can't scale to 20 stops (22 million states), and that DQN is needed later.

### C-7. Problem P3: the training curve looked "broken"
- **What happened:** for about 6,000 rounds the route jumped between 70 and 135 minutes, then suddenly snapped to the best (65.71) and stayed there.
- **Why:** the table starts at 0, while every real reward is negative. So a move never tried (still 0) looks *better* than any tried move, and the agent keeps picking untried moves. Once almost all of them have been tried, the true values take over. This is called **optimistic initialisation**.
- **Is it a bug?** No. It even helps exploration. We explain the curve instead of hiding it.

### C-8. Smaller design choices
- **We check the greedy route every few hundred rounds:** the practice cost includes random moves, so it can't show what the agent has really learned. The greedy route (no randomness) can.
- **The 14-stop limit in the code:** beyond that the table gets huge (15 stops ≈ 7.9 million numbers). The code refuses rather than freezing the laptop.
- **Why Q-learning is not in the dynamic experiment:** the table is tied to one fixed city. After a jam or a new order it would need retraining (seconds to minutes), while ACO adapts in about 0.06 s. Connecting RL with ACO is the next stage.

### Member C: likely "why" questions
- **"Why is your learning rate 0.5 when textbooks say 0.1?"** → C-5: we tested it, and 0.1 failed. Our environment is deterministic.
- **"Your RL only works on 10 stops, so what's the point?"** → It shows RL *can* learn optimal delivery orders, and we measured exactly where the table breaks, which justifies DQN and the hybrid.
- **"Why did the curve jump?"** → C-7: optimistic initialisation.

---

# PART 4: YOUR SLIDES IN THE MID-SEM PRESENTATION (Member C: Q-learning (RL))

> The slides are split by what each of us learned: you present the slides about **your** part. The NSUT rules still say any member can be asked about any slide, so keep Part 1 and Part 3A fresh too.

| Your slide | Time | Revise first |
|---|---|---|
| Slide 5: Technical Background II: ACO and Q-learning (shared with B) | 0:30 + 0:30 | B: B2-B4; C: C2-C4 |
| Slide 7: Literature Survey II: Dynamic Routing and RL | 1:00 | C1, C6; Part 3A D5 |
| Slide 10: Work Completed II: Q-learning (Preliminary) | 1:00 | C7; Part 3B C-5, C-6, C-7 |
| Slide 12: Progress Against Original Plan | 0:45 | Part 1.9; Part 3A D2, D5 |

## Slide 5: Technical Background II: ACO and Q-learning
**What to say (in your own words):** [B, top half] In ACO, 20 virtual ants each build a full route. An ant picks the next stop with probability proportional to pheromone to the power alpha times closeness to the power beta. Pheromone is the memory of legs used by good routes; evaporation rho slowly forgets old choices. [C, bottom half] In Q-learning the driver learns from experience. The state is where he is plus which stops are done, the action is the next stop, and the reward is minus the travel time. After each move the Q-value is nudged towards reward plus the best value of the next state, using the rule shown.

**Your handover line:** [B -> C, mid-slide] Now [C] will explain the Q-learning part. [C at the end] Now [B] will present the literature on routing and ACO.

**Be ready for:**
- B: What is pheromone in your project? (a number per leg i->j, high if good routes used it)
- C: Why negative reward? (RL maximises reward; maximising minus time minimises time)

## Slide 7: Literature Survey II: Dynamic Routing and RL
**What to say (in your own words):** Pillac and colleagues reviewed dynamic routing: new orders and changing travel times are the two main dynamics, which are our two events. Watkins introduced Q-learning, but the table only works for small problems. Ant-Q by Gambardella and Dorigo combined ACO with Q-learning ideas, and it inspires our end-semester hybrid. Deep RL by Nazari and Kool works on large instances but needs heavy training and GPUs. The gap: no simple, reproducible side-by-side of heuristics, ACO and RL under the same dynamic events. Ours is an implementation study; we do not claim a new algorithm.

**Your handover line:** Now [D] will show how the whole system fits together.

**Be ready for:**
- Why not DQN or PPO now? (C-1: a table is exact and enough for 10 stops or fewer; we measured when it breaks)

## Slide 10: Work Completed II: Q-learning (Preliminary)
**What to say (in your own words):** Our Q-learning driver learns the exact best route on all 10 eight-stop cities. The chart shows one city: the greedy route jumps around for about 6,000 practice rounds, then snaps to the optimum of 65.7 minutes. This jump comes from starting the table at zero, which makes untried moves look attractive. At 10 stops it needs about 40,000 rounds, and at 20 stops the table would have 22 million states, so a table cannot scale; that is why DQN comes later. One problem we fixed: the textbook learning rate 0.1 gave routes up to 85 percent worse; 0.5 works because our city is deterministic.

**Your handover line:** Now [D] will show dynamic re-planning.

**Be ready for:**
- Why learning rate 0.5? (C-5)
- Why does the curve jump? (C-7: optimistic initialisation)
- Why is RL not used in the dynamic test? (C-8: needs retraining after every change)

## Slide 12: Progress Against Original Plan
**What to say (in your own words):** Stages 1 to 5 of our 8-stage plan are complete; stages 6 to 8 are for the end semester. Three deviations: we used a synthetic city instead of real maps so every method faces the same events; we used tabular Q-learning instead of deep RL because it is exact and sufficient at this size; and the ACO plus RL hybrid moved to the second half.

**Your handover line:** Now [B] will present the work remaining for the end semester.

**Be ready for:**
- Why a synthetic city? (Part 3A D2)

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

## 5.2 Member C: your part at end-sem (the biggest change)
**The role of RL changed.** At mid-sem, Q-learning planned the route (state = where am I + which houses are done; 22 million states at 20 stops). At end-sem, RL is a **decision layer**: at each stop where something changed, it chooses **keep the plan** or **re-plan (try all)**.

**The state: 3 facts, 27 situations** (`rl/replan_agent.py`, `state_of`):
| Fact | Values | How it is measured |
|---|---|---|
| Stops left | few / some / many | share of today's stops still to visit (≤ 1/3, ≤ 2/3, more) |
| Promise | none / small / big | how much faster a quick NN + 2-opt re-plan would be right now (≤ 0, ≤ 2%, more) |
| Jam age | no jam / new / old | age of the newest jam (new = under 10% of the morning plan's length) |

**Attempt 1 (failed): Q-learning on whole days** (`experiments/run_replan_rl.py`). Reward = minus the minutes driven until the next decision, scaled by the morning plan length. 150 practice days × 4 passes. Result on 30 unseen days: 101.14 and 153.30 min, about 1 min worse than "try all". **Why:** two days differ by 20–30 min; one decision changes a day by about 1 min. The learning signal is buried in noise (the "two different patients" example).

**Attempt 2 (worked): replay practice** (`experiments/run_replan_rollout.py`). For each decision of a practice day, replay the same day with "keep" at that decision only. Difference = exact value of re-planning there (the "same patient twice" example; the idea is *rollout*, Bertsekas 1997). 702 decisions: 639 no difference, 43 helped, 20 hurt. Rule: re-plan in a situation if, on average, it helped there. It learned to **keep the plan when a jam has just started**.

**Final test:** replay rule 100.28 / 152.45 min vs "try all" 100.29 / 152.34, with 3.0 instead of 4.7–4.9 re-plans a day. Trained on 15 stops only, it works at 25.

**Why no Deep RL:** read `END_SEM_STORY.md` Part 6 until you can say the three reasons without notes: (1) ACO is already near the best as a route planner; (2) the 27-row table works at any size; (3) replay measured that 91% of decisions make no difference, so a bigger model has almost nothing to find.

## 5.3 Extra viva questions for Member C
- *Is this still reinforcement learning?* Yes. The agent learns a policy (situation → action) from experience in a simulated environment. Attempt 1 is classic Q-learning; attempt 2 is rollout-based policy improvement, which Bertsekas presents as part of RL.
- *Isn't replay cheating?* Only in practice, inside the simulator. In the test the agent sees only the 3 present facts.
- *Your RL didn't beat "try all". So what did it achieve?* Same driving time with about 40% fewer re-plans, and it transfers to bigger cities. It also explained why the gain is small, which is a result in itself.
- *Why gamma = 1?* A day always ends, and we care about total minutes, not about soon versus late.

## 5.4 Your slides in the END-SEM presentation (`docs/presentation/End_Sem_Presentation.pptx`)
Full script for every slide: `docs/presentation/END_SEM_SPEAKER_SCRIPT.md`.

### Slide 10: Learning When to Re-plan (1:00)
Attempt one: normal Q-learning on 600 practice days. It failed: it lost about 1 minute a day. The reason is noise. Two different days differ by 20 to 30 minutes because of the city and the jams, but one decision changes a day by about 1 minute. It is like judging a medicine by comparing two different patients. Attempt two: replay practice. We play the same day twice, once re-planning at a decision and once keeping the plan, with everything else the same. The difference is exactly what that decision was worth. Like testing on the same patient. Over 702 decisions, re-planning made no difference 639 times, helped 43 times and hurt 20 times. The agent learned to keep the plan mainly when a jam has just started, because a new jam may clear soon.

- Isn't replay cheating, since the future is known? (A: only during practice. In the final test the agent sees only the present: stops left, promise and jam age.)
- Why did attempt 1 fail? (A: the effect of one decision, about 1 minute, was hidden by the 20-30 minute difference between days.)

### Slide 11: Final Test on 30 Unseen Days (0:45)
This is the final exam: 30 days the agent never saw, at 15 stops and also at 25 stops, although it practised only on 15. The learned rule drives 100.28 minutes, against 100.29 for 'try all, keep the best'. At 25 stops: 152.45 against 152.34. So it matches the best simple rule. But it re-plans only about 3 times a day instead of almost 5: about 40 percent less computing. The rule from attempt one and a hand-written rule both drive more. Honest conclusion: the learned rule does not save more driving time. It saves the same time with less work, and it works on bigger cities without retraining.

- So RL did not beat the simple rule? (A: correct. It equals it with fewer re-plans. The replay showed why: 91 percent of decisions make no difference, so there is little left to gain.)

### Slide 13: Why We Did Not Use Deep RL (0:55)
At mid-sem we planned Deep RL, a neural network in place of the table. Our results removed the reason. First, as a route planner, RL would compete with ACO, which is already within 0.26 percent of the best on small cities. Second, as a decision layer, our 27-situation table already works at any city size; it moved from 15 to 25 stops without retraining. Third, and most important, the replay measured how much there is to gain: 91 percent of decisions make no difference, and the table already matches the best rule. A bigger model has almost nothing left to find. Deep RL would also need a GPU, many training runs to test it fairly, and it is hard to explain. So this was a decision based on measurements, not a guess.

- Then is Deep RL useless for routing? (A: no. With 100 or more stops, or many vehicles, a trained network could plan faster than ACO. That is in our future work.)
