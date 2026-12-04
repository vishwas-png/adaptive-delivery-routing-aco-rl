# Project Flow Script: How We Built It, and Why (speak-aloud version)

**What this is:** a script to say out loud, in the order the project was actually built. It shows the guide that we understand *why* each step happened, not only *what* we built. Every number comes from our result files (`results/*.csv`).

**How to use it:**
- Read it aloud 2–3 times. Don't memorise it word for word; remember the **flow** (the arrows at the end of each part).
- Lines in *[square brackets]* are cues: what to show or point at.
- The **"If asked"** boxes are short answers to likely interruptions.
- Full version: about 20–25 minutes. For the 15-minute presentation, use the slides and `docs/presentation/END_SEM_SPEAKER_SCRIPT.md`; this file is for understanding and for the viva.

**The flow in one line:**
problem → simple methods → ACO → Q-learning as a route planner (dropped: too big) → re-planning after a jam → perfect-judge check → uncertain day → Q-learning for *when* to re-plan (dropped: noise) → replay practice (worked) → statistical proof → final system.

---

## Part 1: The problem (≈ 1.5 min)

> "Sir, our project is about a delivery van that must visit many houses and come back to the shop as fast as possible, while the roads change during the day.
>
> Let me show it with a small example. Imagine one street with the shop in the middle. House A is 1 minute to the right, B is 2 minutes to the left, C is 4 minutes to the right and D is 5 minutes to the left.
>
> If the rider goes Shop, A, B, C, D, Shop, he zig-zags across the shop again and again: 1 + 3 + 6 + 9 + 5 = 24 minutes. If he goes Shop, A, C, B, D, Shop, it takes 1 + 3 + 6 + 3 + 5 = 18 minutes. Same houses, 6 minutes saved, only by changing the order.
>
> With 4 houses there are only 24 possible orders, so a computer can try them all. With 15 houses there are about 1.3 trillion orders, so we need methods that find a very good order quickly without trying everything.
>
> The second difficulty is that the day changes. A traffic jam appears, or a new order comes in while the rider is already driving. So the real question is: what order to visit the houses, and when the roads change, should we change the plan?"

*[If asked: "Why not Google Maps?"]* → "Google Maps finds the fastest road from one point to another. It does not decide the order of 15 houses. We actually use the same idea, Dijkstra's algorithm, inside our system to get the travel time between every pair of houses."

**→ So first we needed a world to test in.**

---

## Part 2: The simulated city (Stages 1–2) (≈ 1 min)

> "We built a simulated city: a grid of crossings, with some roads removed so it isn't perfectly regular, and a random traffic level on every road. Dijkstra's algorithm gives the travel time between every pair of places, and that table is what all our planners use.
>
> We chose a simulator instead of real maps for two reasons. First, we can create jams and new orders whenever we want. Second, everything is controlled by a number called the **seed**. Same seed means same city, same houses, same jams at the same minute. So every method is tested on exactly the same situation, which makes comparisons fair, and anyone can repeat our results exactly."

**→ Next, we needed something to compare against.**

---

## Part 3: Simple methods and the exact answer (Stage 3) (≈ 1.5 min)

> "We built two simple methods. **Nearest-Neighbour** always goes to the closest house not yet visited. On our street it goes Shop, A, B, D, C, Shop = 20 minutes, 2 minutes worse than the best, because it is short-sighted. **2-opt** takes a route and reverses one section if that makes it shorter. It reverses 'A, B, D' into 'D, B, A' and reaches 18 minutes.
>
> We also built an **exact solver**, Held–Karp, which always finds the true best order but becomes too slow beyond about 15 stops. We used it only as a **measuring stick** on small cities, to know exactly how far each method is from the best."

**→ The simple methods leave room for improvement, so we built ACO.**

---

## Part 4: Ant Colony Optimization (Stage 4) (≈ 1.5 min)

> "ACO copies how real ants find short paths. Ants leave a smell called pheromone. Short paths are walked more often, so they collect more smell, so more ants follow them.
>
> In our program, 20 virtual ants each build a complete route, preferring houses that are close and roads that have more pheromone. Short routes leave more pheromone, and old pheromone slowly evaporates. After 100 rounds the pheromone is concentrated on the roads of good routes.
>
> We chose ACO for two reasons. It gave the best routes in our tests. And the pheromone is a **memory**: when the day changes, we can reuse it instead of starting from zero. That is called a warm start.
>
> Final result over 50 cities with 20 stops: Nearest-Neighbour takes 109.07 minutes on average, Nearest-Neighbour plus 2-opt 99.09, and ACO 96.61. So ACO is 12.5 minutes faster than Nearest-Neighbour and 2.5 minutes faster than 2-opt, and both differences are statistically proven. On small 8-stop cities ACO is only 0.26% above the true best."

**→ Our title also has Reinforcement Learning, so next we tried RL as a route planner.**

---

## Part 5: Q-learning as a route planner, and why we stopped using it for routes (Stage 5) (≈ 3 min)

### Why we used Q-learning in the first place

> "Reinforcement learning means an agent learns from experience which action is good in which situation, guided by a reward. We chose **Q-learning** because:
> 1. It is the most basic and well-understood RL method (Watkins, 1992), so a good first step.
> 2. It needs no model of the problem: it learns only by trying routes and seeing the travel time.
> 3. For small problems it is **guaranteed** to find the best answer if trained long enough, so we could check it against the exact solver.
> 4. It is the natural starting point for combining RL with ACO, because the Ant-Q idea from 1995 links the two.
>
> How we set it up: the **situation** (state) is 'where the van is now, plus which houses are already done'. The **action** is 'which house next'. The **reward** is minus the travel time of that leg. The agent keeps a table, the Q-table, with a score for every situation–action pair, and improves the scores by driving many practice rounds on the same city."

### What happened

> "On 8-stop cities, Q-learning found the true best route in all 50 cities. So it works.
>
> But we found three serious problems:
> 1. **The table explodes.** Its number of rows is (stops + 1) × 2^stops. That's 2,304 rows at 8 stops, 53,248 at 12 stops, and 22 million at 20 stops. Every extra house doubles the table.
> 2. **Training grows just as fast.** 8 stops needed about 10,000 practice rounds, 10 stops needed 40,000, and at 20 stops it is not practical at all.
> 3. **It must be retrained for every new city**, because the table is about *these particular* houses. ACO needs no training: it plans any new city directly, and faster (about 0.15 seconds against 1.3 seconds for Q-learning on 8 stops).
>
> So even at its best, Q-learning could only **equal** ACO on small cities, and it cannot be used at realistic sizes. That is why we **stopped using Q-learning to plan routes**. We kept it as a measured result: it shows exactly where tabular RL breaks down."

*[If asked: "Then why not Deep RL to fix the table size?"]* → "At mid-sem that was our plan. Our later results removed the need for it; I'll explain that at the end."

**→ Then we added the changing world.**

---

## Part 6: Re-planning after a jam (Stage 5) (≈ 1.5 min)

> "Now the van starts driving. After a few deliveries, a traffic jam appears on the road ahead and a new order comes in. The van can react in several ways, which we call **strategies**: keep the plan, take side roads around the jam, re-plan with 2-opt, re-plan with fresh ACO, or re-plan with warm ACO using the morning's pheromone.
>
> Final result over 50 cities: every re-planning strategy saved time compared with keeping the old plan, 2.5 to 4.4 minutes per round, and this is proven.
>
> At mid-sem, with only 10 cities, warm ACO looked better than fresh ACO. With 50 cities its extra gain is only 0.3 to 1 minute, and the statistical test says that could be luck. So we **corrected** that claim in the final report."

**→ The mid-sem plan was: let RL choose which strategy to use. Before building that, we checked whether it was worth it.**

---

## Part 7: The perfect-judge check (start of Stage 6) (≈ 2 min)

> "Before spending weeks on an RL strategy-picker, we asked: if someone always picked the best strategy for every city, how much would we gain? We call this imaginary someone the **perfect judge**. It works like choosing your fantasy cricket captain after the match, when you can already see every player's score.
>
> To compute it, we ran all strategies on each city, measured each one's total time, and took the smallest for every city. There's no special formula, just the minimum, then the average over 50 cities.
>
> Result at 15 stops: always using warm ACO gives 105.75 minutes, and the perfect judge gives 104.80. So choosing well is worth about 1 minute (1.7 minutes at 25 stops).
>
> But then we noticed something important. In this setup, once the jam appears it **never changes** until the round ends. So at the moment of re-planning we already know the exact travel times we will drive through. We can simply **calculate** every strategy's plan and keep the fastest. We called this 'try all, keep the best', and it scored 104.80, **exactly** the perfect judge.
>
> So an RL agent choosing the strategy could at best tie with a simple calculation. There was nothing to learn, because there was no uncertainty."

*[If asked: "Doesn't trying all strategies take a lot of time?"]* → "About 0.6 seconds per re-plan at 15 stops and 1 second at 25. It happens while the van is stopped at a house, and it saves minutes of driving."

**→ So we needed a situation where the right answer is not known in advance. In real life, that's a jam that clears at an unknown time.**

---

## Part 8: The uncertain day (Stage 6) (≈ 2.5 min)

### The dilemma

> "In real life a jam does not last forever, and nobody tells the driver when it will clear. Suppose the rider is at A and there is a jam on the road to C. If he re-plans and does B and D first, but the jam clears in 5 minutes, the detour was for nothing. If he keeps the plan and the jam lasts an hour, he loses a lot of time. Re-planning becomes a **bet**. That is a real decision, and a real place where learning could help."

### What a "day" is

> "So we built a second simulator. A **day** is one complete simulated working round:
> - one city with 15 or 25 houses and a morning plan made by ACO,
> - 1 to 3 traffic jams starting at random minutes, each making roads 2, 3 or 5 times slower, and each **clearing after a hidden time**,
> - 1 to 3 new orders arriving at random minutes.
>
> For example, one of our days has a strong jam at minute 6.9 that secretly clears at minute 38.3, new orders at minutes 14.3 and 21.2, and two more jams later.
>
> The van learns what has changed only when it reaches a house. If something changed, it must decide. We call that moment a **decision**; a typical day has about 4 to 5. A rule that says what to do at every decision is called a **policy**."

### Result with simple policies (30 days)

> "With one fixed method, for example always re-planning with warm ACO, the average was about the same as never re-planning, and it lost on 8 to 15 of the 30 days: it detoured around jams that cleared soon after. It's a gamble. 'Try all, keep the best at every change' was the only reliable policy. It saved about 2 minutes a day (proven) and lost on only 1 or 2 days of 30.
>
> But even 'try all' is not perfect. Picking the best policy for each day afterwards would gain another 1 to 2 minutes. That gap is the room for RL."

**→ So RL got a new job: at each decision, should we re-plan now, or keep the plan?**

---

## Part 9: Practice days and test days (≈ 1.5 min)

> "Before I explain the learning, let me explain how we trained and tested it, because it matters for everything that follows.
>
> A **practice day** (also called a training day) is one simulated day, with its own city, its own jams and its own orders, on which the agent is **allowed to learn**: it makes choices, sees how many minutes they cost, and updates its rule. We used **150 practice days**, seeds 1000 to 1149, all with 15 houses. We used 15 houses because each day is slow to simulate (ACO runs many times per day) and 150 days fit our laptop's time and memory.
>
> **Test days** are 30 completely different days, seeds 200 to 229, which the agent **never saw during practice**. We test at 15 houses and also at 25 houses, to see whether the rule works on bigger cities it never practised on.
>
> We keep them separate for the same reason an exam uses new questions. If you test a student on the practice paper they memorised, they look brilliant without understanding anything. Unseen days show whether the agent learned a real rule or just memorised its practice days."

---

## Part 10: Q-learning for "when to re-plan", and why we dropped it (Stage 6, attempt 1) (≈ 4 min)

### Why we chose Q-learning again

> "For this new job we first used Q-learning again. That was a reasonable choice:
> 1. It was the method we already had working and understood.
> 2. The new problem is **small**. Instead of 'which house next' with 22 million situations, the agent only needs 3 simple facts: how many stops are left (few, some or many), how much a quick re-plan would save right now (none, small or big), and how long ago the newest jam started (no jam, new, old). That gives only **27 situations**, the same for any city size. A table with 27 rows and 2 columns, keep and re-plan, is exactly what tabular Q-learning handles well.
> 3. It is the standard RL method, so it was the fair first thing to try."

### How it was set up

> "The agent practised on the 150 practice days, playing each day 4 times, 600 plays and 2,808 decisions in total. At first it chose randomly most of the time to explore; by the end it mostly followed its own table. After each decision, its reward was minus the minutes driven until the next decision, scaled by the size of the day."

### What happened

> "It failed. On the 30 test days it drove 101.14 minutes, against 100.29 for 'try all', about **1 minute worse per day** (153.30 against 152.34 at 25 stops). And it did **not improve with practice**. In the first round of practice it saved 0.62 minutes per day compared with never re-planning, and in the last round only 0.41."

### Why it failed: noise

> "The reason is **noise**. Let me explain what that means here.
>
> The agent has to discover a small effect: re-planning at one decision changes the day by **about 1 minute**, often less. But the minutes it actually sees depend mostly on **other things**: how big the city is, where the houses are, how strong the jams are, how many orders come in. Our practice days ranged from about 76 to 143 minutes. A typical day differs from the average day by about 14 minutes, and the test days by about 18 minutes.
>
> Here is an example. On practice day X the agent re-planned in some situation and the rest of the day took 95 minutes. On day Y it kept the plan in the same situation and the rest of the day took 120 minutes. The agent's conclusion: 're-planning is 25 minutes better!' But day Y was simply a harder day. The difference came from the day, not from the decision.
>
> It's like testing a medicine by giving it to one patient and not to another. The two patients differ in age, weight and health, and those differences are far bigger than the medicine's effect, so you learn nothing about the medicine."

### How the noise damaged the result

> "This affected the learning in three concrete ways.
>
> **First, the scores wobbled more than the effect.** Q-learning updates each score by a small step, learning rate 0.1. Roughly speaking, each score is an average of the last 10 to 20 experiences in that situation. Averaging about 15 results that each vary by 14 minutes still leaves about 3 to 4 minutes of wobble, roughly 3 times bigger than the 1-minute effect we wanted to see. So whether 'keep' or 're-plan' had the higher score was mostly luck.
>
> **Second, many situations had too few examples.** 2,808 decisions spread over 27 situations sounds like a lot, but they are very uneven. Some situations had 300 to 500 visits, while 5 situations had fewer than 10 and 2 were never seen. For example, in 'few stops left, small promise, no jam' the decision was based on 1 re-plan and 3 keeps.
>
> **Third, the table learned wrong answers.** In the situation 'some stops left, small promise, new jam', Q-learning learned 're-plan'. Later, when we measured it exactly with replay, re-planning there **hurt 6 times out of 12**, costing 2.18 minutes on average. In many rows, the scores for keep and re-plan differed by less than 1 point while the noise was much larger.
>
> So the problem was not a bug, and not the wrong settings. With this amount of noise, Q-learning would need far more practice days than our laptop could simulate. By a rough estimate, well over a thousand examples **per situation** (about 1,500), against the roughly 100 we had on average. That is why we dropped Q-learning for this job."

*[If asked: "Why not just train longer?"]* → "Each practice day runs ACO several times, so it takes seconds. To reach thousands of examples in every situation we'd need tens of thousands of days. The smarter fix was to remove the noise instead of fighting it with more data."

**→ So we changed how the agent learns: compare the same day with itself.**

---

## Part 11: Replay practice, the method that worked (Stage 6, attempt 2) (≈ 3 min)

### The idea

> "Our simulator is controlled by the seed, so we can play **exactly the same day twice**: the same city, the same jams at the same minutes, the same orders. That removes the noise completely.
>
> For each practice day:
> 1. Play the day with 're-plan' at every decision and note the total minutes. Say it is 100.0.
> 2. Replay the same day, but at decision number 2 choose 'keep' instead. Everything else stays identical. Say it gives 101.5.
> 3. The difference, 1.5 minutes, is **exactly** what re-planning at decision 2 was worth. Nothing else changed, so there is no noise.
> 4. Do this for every decision of every day, and record each result under the situation it happened in.
>
> This is testing the same patient twice: once with the medicine and once without. The method is called **rollout**, from Bertsekas, 1997."

*[If asked: "Isn't it cheating to replay the future?"]* → "Only during practice, inside the simulator, like a pilot in a flight simulator. On test days the agent sees only the 3 facts about the present."

*[If asked: "Is this still RL?"]* → "Yes. It learns a policy (situation → action) from experience, with states, actions and minutes as the reward. It's a simulation-based RL method called rollout, or policy improvement; Bertsekas covers it in his book *Reinforcement Learning and Optimal Control*. It's not textbook Q-learning; we tried that first and it failed because of noise."

### What the replay showed

> "Across 150 practice days there were 702 decisions. Re-planning made **no difference at all in 639 of them, 91%**. It helped in 43 and hurt in 20. Most of the time 'try all' simply chooses the order the van already has.
>
> The learned rule is a table: for each situation, if re-planning helped on average in practice, re-plan; otherwise keep. It re-plans in 17 of the 24 situations seen in practice and keeps in 7. Five of those 7 have a **newly started** jam. In plain words: *if a jam has just started, don't rush to change the route, because it may clear soon.* That matches common sense. Some of those situations had only 5 to 12 examples, so we call this pattern indicative, not certain."

### Result on the 30 test days

> "On the unseen test days, the learned rule drove **100.28 minutes**, against **100.29** for 'try all', at 15 stops. At 25 stops, a size it never practised on, it drove 152.45 against 152.34. The differences are not significant: they are equal.
>
> But it re-planned only about **3 times a day instead of almost 5**, so about **40% less computing** for the same driving time. A simple hand-written rule, 're-plan only if the promise is big', re-plans only 0.6 times a day and loses about 0.2 to 0.4 minutes, which is also not significant.
>
> To be honest: the learned rule did not make the routes shorter than 'try all'. It achieves the same result with less work, and the replay explains why there was little to gain: 91% of decisions don't change anything."

**→ The 8-day mistake earlier, and our mid-sem claims based on 10 cities, showed we needed proper proof for every claim.**

---

## Part 12: Proving everything with statistics (Stage 7) (≈ 2 min)

> "Two things convinced us we needed statistics. With only 8 days, our first test said 're-planning hurts'; with 30 days the opposite was true. And with the mid-sem 10 cities, only one of our claims passed a proper test. So we repeated everything with 50 cities, and 30 days for the uncertain day.
>
> For every comparison we used the **Wilcoxon signed-rank test**. It compares two methods city by city, notes who won and by how much, and asks: if the two methods were really equal, how likely is a result this one-sided? That chance is the **p-value**. Below 5% we call it proven. We chose Wilcoxon instead of the usual t-test because our differences have outliers and many exact ties, and Demšar's 2006 paper recommends it for comparing algorithms.
>
> We made 45 comparisons, and among 45 tests a couple can look significant just by luck, like flipping many coins and finding one that landed heads five times in a row. So we applied the **Holm correction**, which makes the bar stricter when there are many tests.
>
> **Proven:** ACO beats the simple methods; re-planning after a jam beats keeping the plan; 'try all' beats never re-planning on uncertain days.
> **Not proven:** warm ACO versus fresh ACO, which corrects our mid-sem claim, and the learned rule versus 'try all', which are equal."

---

## Part 13: Why we did not need Deep RL (≈ 1.5 min)

> "At mid-sem we planned Deep RL to overcome the 22-million-row table. Our results removed the reason, for three measured reasons:
> 1. **As a route planner**, RL would compete with ACO, which is already within 0.26% of the best on small cities and proven better than the simple methods. Deep RL could at most tie it here, after hours of GPU training.
> 2. **As a decision maker**, we no longer have a big table: 27 situations work for any city size, and the rule moved from 15 to 25 stops without retraining.
> 3. **The replay measured how much is left to gain:** 91% of decisions make no difference, and our small table already matches the best simple policy. A bigger model can only find gains that exist.
>
> Deep RL would also need a GPU, many training runs to be tested fairly, and it is hard to explain. So it was a decision based on measurement, not on difficulty. It does become useful for much larger problems, like 100+ stops or many vans, which is our future work."

---

## Part 14: Final system and results (Stage 8) (≈ 1.5 min)

> "Our final system works like this. ACO makes the morning plan. The van drives. At each house where something changed, the learned rule looks at three facts and decides: keep the plan, or re-plan by trying all methods and keeping the fastest.
>
> The main results:
> - **ACO gives the best routes:** 12.5 minutes faster than Nearest-Neighbour at 20 stops, proven over 50 cities.
> - **Re-planning after a jam saves 2.5 to 4.4 minutes per round**, proven.
> - **When jams clear unpredictably**, re-planning with one fixed method is a gamble, and trying all methods is the reliable choice.
> - **RL works best as the decision maker about when to re-plan**, not as the route planner. Learned by replay, it matches the best policy with about 40% fewer re-plans.
>
> The main lesson for us: **measure before building, and test before claiming.** The perfect-judge check saved us from building a useless strategy-picker; replay saved the RL part; and statistics corrected two of our early claims.
>
> Our limitations: the city is simulated, there is one van with no capacity or time windows, and the van reacts only at houses. Future work: real maps, several vans with time windows, reacting in the middle of a road, and Deep RL for very large problems.
>
> Thank you, sir. We can also show the live demo."

---

## Quick self-check before the viva

You know the project if you can answer these without notes:

1. Why does the order of houses matter? (24 vs 18 minutes on the street example)
2. Why a simulator and seeds? (create events on demand; same seed = fair, repeatable)
3. Why did we use Q-learning at first? (basic, model-free, provably optimal on small cases, checkable against the exact solver)
4. Why did we stop using it for **routes**? (table of 22 million rows at 20 stops; training explodes; retrain per city; at best equals ACO)
5. What is the perfect judge, and why did "try all" equal it? (best per city, picked afterwards; the jam never changes, so plans can simply be calculated)
6. What is a practice day, and what is a test day? (150 days the agent learns on vs 30 unseen days for the exam)
7. Why did Q-learning fail for **when** to re-plan? (noise: days differ by about 14–18 min, the effect is about 1 min; scores wobble by about 3–4 min; uneven, sparse situations; learned wrong answers)
8. What does replay do differently? (same day twice, one decision changed → exact value, no noise)
9. Final result? (100.28 vs 100.29 min with about 40% fewer re-plans; works at 25 stops)
10. Why no Deep RL? (ACO is already near the best; 27 rows is enough; 91% of decisions don't matter)
