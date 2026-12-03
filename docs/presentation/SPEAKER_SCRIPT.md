# Mid-Sem Presentation: Speaker Script (split by what each member learned)

**Rule behind the split:** every slide is presented by the member who studied that topic in their learning file (`docs/learning/`). The slide order is exactly the NSUT sequence. The guidelines require that **all members present** and that **any member may be asked about any slide**, so everyone still reads Part 1 and Part 3A of their file.

The same text is in each slide's **speaker notes** in the .pptx (View → Notes). Source file: `speaker_notes.json`.

## Who presents what

| Slide | Presenter | Time | Why this member |
|---|---|---|---|
| 1 Title | A | 0:30 | Part 1.6 (who built what) |
| 2 Introduction | A | 1:00 | Part 1.1-1.3; A-3; Part 3A D1 |
| 3 Objectives | A | 0:45 | Part 1.9 (stage table) |
| 4 Technical Background I: Problem Model | A | 1:00 | A1-A6; Part 3B A-1 to A-7 |
| 5 Technical Background II: ACO and Q-learning | B + C | 0:30 + 0:30 | B: B2-B4; C: C2-C4 |
| 6 Literature Survey I: Routing and ACO | B | 1:00 | B7 (warm start origin); Part 3B B-2, B-6 |
| 7 Literature Survey II: Dynamic Routing and RL | C | 1:00 | C1, C6; Part 3A D5 |
| 8 Proposed Methodology / Work Flow | D | 1:00 | D3, D5, D9; Part 3A D7 |
| 9 Work Completed I: Simulator, Baselines and ACO | B | 1:00 | B5, B6; Part 3B B-7, B-9 (A's baseline numbers: A9) |
| 10 Work Completed II: Q-learning (Preliminary) | C | 1:00 | C7; Part 3B C-5, C-6, C-7 |
| 11 Work Completed III: Re-planning (Preliminary) | D | 1:10 | D2-D6; Part 3B D-4, D-7, D-8 |
| 12 Progress Against Original Plan | C | 0:45 | Part 1.9; Part 3A D2, D5 |
| 13 Work to be Completed by End Semester | B | 0:45 | B6 (pheromone reuse); Part 1.9 |
| 14 Conclusion / Current Status | D | 0:45 | D6; Part 3A problem timeline |
| 15 References | D | 0:20 | Report references |

**Time per member:** A 3:15 (slides 1–4) · B 3:15 (slides 5-top, 6, 9, 13) · C 3:15 (slides 5-bottom, 7, 10, 12) · D 3:15 (slides 8, 11, 14, 15) · **total about 13 min** (2 min buffer inside the 15-minute limit).

> **Slide 5 is shared:** B explains the ACO box (top), then hands over mid-slide to C for the Q-learning box (bottom).


## Member A: Environment & Baselines

### Slide 1: Title (0:30)
**Say:** Good morning. We are presenting our B.Tech project, Adaptive Route Planning for Dynamic Delivery Systems using Ant Colony Optimization and Reinforcement Learning, under the guidance of [Supervisor]. Each member introduces themselves in one line: name and the part they built (A: city and baselines, B: ACO, C: Q-learning, D: dynamic re-planning and experiments).

**Revise in your learning file:** Part 1.6 (who built what)

### Slide 2: Introduction (1:00)
**Say:** Think of a delivery rider with 15 parcels. He must visit every house and come back, as fast as possible. Two things make this hard. First, the order: 15 stops have about 1.3 trillion possible orders. Second, the day changes: a traffic jam appears or a new order comes in while he is already driving. Google Maps answers the fastest way from A to B. Our problem is different: which order to visit many stops, and how to re-plan when things change. Saving minutes on every round saves fuel and cost for delivery fleets.

**Revise in your learning file:** Part 1.1-1.3; A-3; Part 3A D1

**Likely questions:**
- Why not just use Dijkstra / Google Maps? (A: it solves A-to-B, not the order; we use it inside to build the travel-time table)

### Slide 3: Objectives (0:45)
**Say:** We had five objectives, and each one is a stage we have completed: a seeded road-network simulator, baselines, Ant Colony Optimization, a Q-learning prototype, and re-planning after traffic spikes and new orders. Deliverables are tested code, comparisons over 10 simulated cities, figures, a live demo and the report.

**Revise in your learning file:** Part 1.9 (stage table)

**Likely questions:**
- Is your data real? (No: a synthetic seeded city, so every method faces identical events; real maps are future work)

### Slide 4: Technical Background I: Problem Model (1:00)
**Say:** Our city is a graph: intersections are nodes, roads are edges. Each road's travel time is length times a traffic factor divided by 30 km/h. Dijkstra computes the fastest time between every pair of stops and gives us a table; every planner only reads this table. The goal is the minimum total route time C(pi). Our baselines are Nearest-Neighbour, always go to the closest house, and 2-opt, which untangles crossing legs. For small cities Held-Karp gives the exact best route, which we use only as a ruler.

**Handover:** Now [B] will explain how Ant Colony Optimization works.

**Revise in your learning file:** A1-A6; Part 3B A-1 to A-7

**Likely questions:**
- Why travel time instead of distance? (A-3: jams change time, not distance)
- Why is TSP hard? (n! orders; 20 stops about 2.4 x 10^18)


## Member B: ACO

### Slide 5: Technical Background II: ACO and Q-learning (0:30 + 0:30)
**Say:** [B, top half] In ACO, 20 virtual ants each build a full route. An ant picks the next stop with probability proportional to pheromone to the power alpha times closeness to the power beta. Pheromone is the memory of legs used by good routes; evaporation rho slowly forgets old choices. [C, bottom half] In Q-learning the driver learns from experience. The state is where he is plus which stops are done, the action is the next stop, and the reward is minus the travel time. After each move the Q-value is nudged towards reward plus the best value of the next state, using the rule shown.

**Handover:** [B -> C, mid-slide] Now [C] will explain the Q-learning part. [C at the end] Now [B] will present the literature on routing and ACO.

**Revise in your learning file:** B: B2-B4; C: C2-C4

**Likely questions:**
- B: What is pheromone in your project? (a number per leg i->j, high if good routes used it)
- C: Why negative reward? (RL maximises reward; maximising minus time minimises time)

### Slide 6: Literature Survey I: Routing and ACO (1:00)
**Say:** Dantzig and Ramser defined the vehicle routing problem in 1959. Croes introduced 2-opt, which we use as a baseline. Dorigo's Ant System and Ant Colony System are the basis of our ACO. Guntsch and Middendorf showed that partially resetting pheromone helps ACO adapt after a change; that is exactly the idea we use for our warm start. The common gap: these works are mostly static or not compared side by side under the same events.

**Handover:** Now [C] will cover dynamic routing and reinforcement learning.

**Revise in your learning file:** B7 (warm start origin); Part 3B B-2, B-6

**Likely questions:**
- Why the simple Ant System and not MAX-MIN? (B-2: enough at this stage, explainable; the pheromone floor gives part of MMAS's protection)

### Slide 9: Work Completed I: Simulator, Baselines and ACO (1:00)
**Say:** The simulator, baselines, exact reference and ACO are complete, with 8 automated tests. On 8-stop cities, Nearest-Neighbour is 9.43 percent above the best possible route, 2-opt brings it to 1.65, and ACO to only 0.07 percent; ACO plus 2-opt and Q-learning hit the optimum every time. On 20 stops, ACO is 12.6 percent faster than Nearest-Neighbour, 95.9 versus 109.7 minutes. To be honest, ACO wins on average, not on every city: 6 wins, 2 ties, 2 losses against 2-opt.

**Handover:** Now [C] will present the Q-learning results.

**Revise in your learning file:** B5, B6; Part 3B B-7, B-9 (A's baseline numbers: A9)

**Likely questions:**
- How do you know ACO converged? (B5: best curve flat from about iteration 13)
- Why does ACO sometimes lose to 2-opt? (stochastic, limited iterations; ACO + 2-opt fixes it)

### Slide 13: Work to be Completed by End Semester (0:45)
**Say:** Stage 6, in October: the hybrid, where learned values guide ACO's pheromone, in the spirit of Ant-Q. Stage 7: scaling the learning part with DQN, more cities and a statistical test. Stage 8, by mid-November: the final integrated system, demo and report. The expected result is a hybrid planner compared against the baselines and ACO, with statistically tested results.

**Handover:** [D] will conclude.

**Revise in your learning file:** B6 (pheromone reuse); Part 1.9

**Likely questions:**
- How will RL and ACO be combined? (learned values initialise or bias pheromone, Ant-Q style; to be designed in stage 6)


## Member C: Q-learning (RL)

### Slide 5: Technical Background II: ACO and Q-learning (0:30 + 0:30)
**Say:** [B, top half] In ACO, 20 virtual ants each build a full route. An ant picks the next stop with probability proportional to pheromone to the power alpha times closeness to the power beta. Pheromone is the memory of legs used by good routes; evaporation rho slowly forgets old choices. [C, bottom half] In Q-learning the driver learns from experience. The state is where he is plus which stops are done, the action is the next stop, and the reward is minus the travel time. After each move the Q-value is nudged towards reward plus the best value of the next state, using the rule shown.

**Handover:** [B -> C, mid-slide] Now [C] will explain the Q-learning part. [C at the end] Now [B] will present the literature on routing and ACO.

**Revise in your learning file:** B: B2-B4; C: C2-C4

**Likely questions:**
- B: What is pheromone in your project? (a number per leg i->j, high if good routes used it)
- C: Why negative reward? (RL maximises reward; maximising minus time minimises time)

### Slide 7: Literature Survey II: Dynamic Routing and RL (1:00)
**Say:** Pillac and colleagues reviewed dynamic routing: new orders and changing travel times are the two main dynamics, which are our two events. Watkins introduced Q-learning, but the table only works for small problems. Ant-Q by Gambardella and Dorigo combined ACO with Q-learning ideas, and it inspires our end-semester hybrid. Deep RL by Nazari and Kool works on large instances but needs heavy training and GPUs. The gap: no simple, reproducible side-by-side of heuristics, ACO and RL under the same dynamic events. Ours is an implementation study; we do not claim a new algorithm.

**Handover:** Now [D] will show how the whole system fits together.

**Revise in your learning file:** C1, C6; Part 3A D5

**Likely questions:**
- Why not DQN or PPO now? (C-1: a table is exact and enough for 10 stops or fewer; we measured when it breaks)

### Slide 10: Work Completed II: Q-learning (Preliminary) (1:00)
**Say:** Our Q-learning driver learns the exact best route on all 10 eight-stop cities. The chart shows one city: the greedy route jumps around for about 6,000 practice rounds, then snaps to the optimum of 65.7 minutes. This jump comes from starting the table at zero, which makes untried moves look attractive. At 10 stops it needs about 40,000 rounds, and at 20 stops the table would have 22 million states, so a table cannot scale; that is why DQN comes later. One problem we fixed: the textbook learning rate 0.1 gave routes up to 85 percent worse; 0.5 works because our city is deterministic.

**Handover:** Now [D] will show dynamic re-planning.

**Revise in your learning file:** C7; Part 3B C-5, C-6, C-7

**Likely questions:**
- Why learning rate 0.5? (C-5)
- Why does the curve jump? (C-7: optimistic initialisation)
- Why is RL not used in the dynamic test? (C-8: needs retraining after every change)

### Slide 12: Progress Against Original Plan (0:45)
**Say:** Stages 1 to 5 of our 8-stage plan are complete; stages 6 to 8 are for the end semester. Three deviations: we used a synthetic city instead of real maps so every method faces the same events; we used tabular Q-learning instead of deep RL because it is exact and sufficient at this size; and the ACO plus RL hybrid moved to the second half.

**Handover:** Now [B] will present the work remaining for the end semester.

**Revise in your learning file:** Part 1.9; Part 3A D2, D5

**Likely questions:**
- Why a synthetic city? (Part 3A D2)


## Member D: Dynamic re-planning & Integration

### Slide 8: Proposed Methodology / Work Flow (1:00)
**Say:** Top row: the input city goes to Dijkstra, which builds the travel-time table; a planner (NN, 2-opt, ACO or Q-learning) chooses the order; the van starts driving. Then a traffic jam and a new order arrive. The table is recomputed, and we re-plan from the van's current stop using six strategies, from doing nothing to warm-started ACO. The output is routes, metrics and figures. Every experiment runs on 10 seeded cities, and we report the mean, the spread and city-by-city wins.

**Handover:** [B] will now show the static routing results.

**Revise in your learning file:** D3, D5, D9; Part 3A D7

**Likely questions:**
- Why 10 cities and win/tie/loss counts? (Part 3A D7: one city can be lucky; paired comparison)

### Slide 11: Work Completed III: Re-planning (Preliminary) (1:10)
**Say:** Left is the morning ACO plan. After 5 deliveries, a traffic jam appears on the road ahead (red) and a new order arrives (star). We re-plan from the van's current stop. On this city, ignoring the change costs 100.3 minutes; re-planning gives 97.2, which equals the true optimum. Over 10 cities with 15 stops, every strategy saves 4.0 to 5.6 minutes on average. Warm-started ACO has the best average and was worse than doing nothing in only 1 of 10 cities. Because the spread is large, we call this preliminary.

**Handover:** Now [C] will show our progress against the original plan.

**Revise in your learning file:** D2-D6; Part 3B D-4, D-7, D-8

**Likely questions:**
- Why is the jam on the road, not at a stop? (D-4)
- Can re-planning be worse than doing nothing? (D-7: yes, 3-4 of 10 cities for from-scratch methods at 25 stops)

### Slide 14: Conclusion / Current Status (0:45)
**Say:** To conclude: ACO is within 0.07 percent of the optimum on small cities, Q-learning finds optimal orders on 8 stops, and re-planning saves 4 to 5.6 minutes on average in dynamic scenarios. Stages 1 to 5 of 8 are complete. The main challenges were tuning Q-learning, designing a meaningful traffic jam, and ACO getting stuck on old pheromone; all were identified and fixed. All data is simulated, and the dynamic results are preliminary.

**Revise in your learning file:** D6; Part 3A problem timeline

**Likely questions:**
- What is your contribution? (an implementation and integration study with a reproducible comparison; no new algorithm claimed)

### Slide 15: References (0:20)
**Say:** These are our key references, numbered as in the report; the full list of 25 IEEE references is in the report. Thank you. We are happy to take questions, and we can run the live demo.

**Revise in your learning file:** Report references


## Before presenting
1. Fill in the names in `build_slides.js` (team placeholders), then run `node build_slides.js`, or edit slide 1 directly in PowerPoint.
2. Rehearse once in order with a timer, including every handover line.
3. Keep `Mid_Sem_Presentation.pdf` on a pen drive as a backup. The live demo steps are in `docs/DEMO_SCRIPT.md`.
