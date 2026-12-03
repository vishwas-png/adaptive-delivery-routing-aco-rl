# Design decisions (and why)

Short records of *why* we chose what we chose. Professors often ask "why this and not that?", and these are the answers.

### D1. Treat the problem as a TSP on a road network; Dijkstra is only a building block
- **Real-world picture:** Google Maps answers "fastest way from my house to one shop". A delivery rider with 15 parcels has a different question: in what order should the 15 doors be visited? Each single trip between two doors is a Google Maps question (Dijkstra). The order is the hard question (TSP).
- **Decision:** Dijkstra builds the travel-time matrix between every pair of locations. NN, 2-opt, ACO and Q-learning then decide the order.
- **Rejected:** "Dijkstra/A* as the baseline". They solve a different problem.

### D2. Synthetic, seeded city instead of a real dataset
- **Why:** there is no public dataset with live traffic changes *and* mid-route new orders that we could use in 3 days. A simulator lets us control events and repeat every experiment exactly with a seed.
- **Cost:** results are simulated and not validated on real maps. We say this openly.

### D3. Baseline = Nearest-Neighbour + 2-opt, with the exact optimum as a reference
- **Why:** NN is what a human would do ("go to the closest next"). 2-opt is the standard quick improvement. Held-Karp gives the true best answer for small cases, so we can report "% above optimum" instead of only "better than X".

### D4. ACO = Ant System with an elitist deposit
- **Why:** it is the classic, well-documented form (Dorigo et al.), simple enough to explain line by line. The pheromone matrix is a natural "memory" that can be carried over when the city changes.
- **Settings:** 20 ants, 100 iterations, α = 1, β = 3, ρ = 0.3, elitist weight 2. These are common textbook values. They were not tuned heavily.

### D5. Tabular Q-learning, not DQN, for mid-sem
- **Why:** with 10 or fewer stops the whole Q-table fits in memory (11,264 states), trains in seconds, and every number can be checked by hand. DQN would add a neural network, more hyper-parameters and days of debugging, with no benefit at this size.
- **Limit:** the number of states doubles with every stop, so tabular Q-learning is shown only on small cities. We measured this (Experiment 2).
- **Learning rate 0.5 and γ = 1:** see ERRORS P1. γ = 1 is fine because every episode ends after exactly N + 1 steps, and we care about total time, not "time soon".

### D6. Exactly two dynamic events: traffic spike and new order
- **Why:** they are the two most common real-world disruptions in last-mile delivery. One changes *costs* and the other changes *what must be visited*, so together they test both kinds of adaptation. Road closures, time windows and multiple vans were left out to keep the scope achievable.

### D7. Re-plan from the van's current stop; compare 6 strategies
- A ladder from "do nothing" to "fully adaptive": no re-plan, then roads-only re-route, then NN + 2-opt, then ACO cold (30 and 100 iterations), then ACO warm (30 iterations).
- **Simplification:** events are noticed only when the van is at a stop, not halfway along a road.

### D8. Warm start with a partial pheromone reset (0.5)
- See ERRORS P5. Keeps useful memory from the morning without getting stuck on the old order. The idea comes from Guntsch & Middendorf (2001).

### D9. Honest reporting rules
- Every number comes from a script in `experiments/` and is saved to `results/*.csv`.
- 10 seeds per setting, reported as mean ± std, with wins/ties/losses where differences are small.
- All results are labelled **simulated**; RL and dynamic comparisons are labelled **preliminary**.
