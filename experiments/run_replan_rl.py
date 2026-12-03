"""
Experiment 5 (Stage 6, after mid-sem): train the "when to re-plan" RL agent, then test it.

Practice (training): 15-stop days with seeds 1000..1000+N_TRAIN-1, each played EPOCHS times.
Exam (testing):      the SAME 30 days per size as experiments/run_day.py (seeds 200-229),
                     which the agent never saw in practice. Tested at 15 AND 25 stops
                     (25 stops was never practised: this checks whether the learning carries over).

Compared on each test day (same day for everybody, so the comparison is fair):
  never_replan     never change the stop order
  best_of_all      re-plan with every method at every change, keep the fastest   <- score to beat
  rule_big_promise hand-written rule: re-plan only if a quick re-plan promises > 2% saving
  rl_agent         the trained agent

Speed-ups (they do not change any result):
  * every day is built once and saved in .cache/days/ (building = the slow morning ACO plan);
  * 4 days are played at the same time on 4 CPU cores, then the agent learns from all of them.

Run:    python -m experiments.run_replan_rl          (about 15-25 min on a 4-core laptop)
Output: results/replan_rl_training.csv, results/replan_q_table.csv, results/replan_rl_test.csv
"""
import os
import pickle
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from rl.replan_agent import (AGENT_ACTIONS, ReplanAgent, describe_state, episode_from_record,
                             state_of)
from simulation.day import DeliveryDay, fixed_policy

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
CACHE = ROOT / ".cache" / "days"
SIZES = {15: 8, 25: 10}                     # stops -> grid size
N_TRAIN, EPOCHS, BATCH = 150, 4, 8
TRAIN_SEEDS = range(1000, 1000 + N_TRAIN)
TEST_SEEDS = range(200, 230)


def get_day(seed, n_stops):
    """Load a day from the cache, or build it and save it."""
    path = CACHE / f"day_{n_stops}_{seed}.pkl"
    if path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)
    day = DeliveryDay(seed=seed, n_stops=n_stops, grid_size=SIZES[n_stops])
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    with open(tmp, "wb") as f:
        pickle.dump(day, f)
    os.replace(tmp, path)
    return day


def practice_one_day(task):
    """Worker: play one practice day with the current Q-table (exploring with chance epsilon)."""
    seed, q, epsilon, rng_seed = task
    day = get_day(seed, 15)
    agent = ReplanAgent()
    agent.q = q
    record = []
    result = day.run(agent.policy(epsilon, np.random.default_rng(rng_seed), record))
    never = day.run(fixed_policy("keep"))["total_drive_min"]      # cheap, for the learning curve
    return seed, episode_from_record(record, result["total_drive_min"], day.morning_cost), \
        result["total_drive_min"], never


def rule_big_promise(day_state):
    """Hand-written rule using the same information as the agent: re-plan only if promise is big."""
    s = state_of(day_state)
    return "best_of_all" if describe_state(s)[1] == "big" else "keep"


def test_one_day(task):
    """Worker: play one exam day with every policy."""
    seed, n_stops, q = task
    day = get_day(seed, n_stops)
    agent = ReplanAgent()
    agent.q = q
    policies = {"never_replan": fixed_policy("keep"), "best_of_all": fixed_policy("best_of_all"),
                "rule_big_promise": rule_big_promise, "rl_agent": agent.policy(0.0)}
    rows = []
    for name, p in policies.items():
        r = day.run(p)
        actions = [e["action"].split(":")[0] for e in r["log"]]
        rows.append({"setting": f"{n_stops}_stops", "seed": seed, "policy": name,
                     "drive_min": r["total_drive_min"], "decisions": r["decisions"],
                     "replans": sum(a != "keep" for a in actions), "replan_s": r["replan_seconds"]})
    return rows


def train(pool):
    agent = ReplanAgent(learning_rate=0.1, seed=0)
    rng = np.random.default_rng(0)
    total_runs = N_TRAIN * EPOCHS
    rows, done, t0 = [], 0, time.time()
    for epoch in range(EPOCHS):
        order = rng.permutation(list(TRAIN_SEEDS))
        for b in range(0, len(order), BATCH):
            batch = order[b:b + BATCH]
            # Exploration: start fully random, end at 5% random.
            epsilon = max(0.05, 1.0 - done / (0.75 * total_runs))
            tasks = [(int(s), agent.q.copy(), epsilon, int(rng.integers(1 << 31))) for s in batch]
            for seed, episode, drive, never in pool.map(practice_one_day, tasks):
                agent.learn(episode)
                rows.append({"run": done, "epoch": epoch, "seed": seed, "epsilon": epsilon,
                             "drive_min": drive, "saved_vs_never_min": never - drive})
                done += 1
        recent = pd.DataFrame(rows[-N_TRAIN:])
        print(f"epoch {epoch + 1}/{EPOCHS}: saved vs never re-plan {recent.saved_vs_never_min.mean():+.2f} min "
              f"(epsilon {epsilon:.2f}), {time.time() - t0:.0f}s", flush=True)
    return agent, pd.DataFrame(rows)


def main():
    RESULTS.mkdir(exist_ok=True)
    with Pool(os.cpu_count()) as pool:
        print("Building practice and exam days (cached after the first run)...", flush=True)
        t0 = time.time()
        pool.starmap(get_day, [(s, 15) for s in TRAIN_SEEDS] +
                     [(s, n) for n in SIZES for s in TEST_SEEDS])
        print(f"  done, {time.time() - t0:.0f}s", flush=True)

        agent, curve = train(pool)
        curve.to_csv(RESULTS / "replan_rl_training.csv", index=False)

        table = pd.DataFrame([{"state": s, "stops_left": describe_state(s)[0],
                               "promise": describe_state(s)[1], "jam_age": describe_state(s)[2],
                               **{f"q_{a}": agent.q[s, i] for i, a in enumerate(AGENT_ACTIONS)},
                               **{f"visits_{a}": agent.visits[s, i] for i, a in enumerate(AGENT_ACTIONS)},
                               "learned_choice": AGENT_ACTIONS[int(agent.q[s].argmax())]
                               if agent.visits[s].sum() else "(never seen)"}
                              for s in range(len(agent.q))])
        table.to_csv(RESULTS / "replan_q_table.csv", index=False)
        print("\nLearned choices (situations seen in practice):")
        print(table[table.learned_choice != "(never seen)"][
            ["stops_left", "promise", "jam_age", "learned_choice", "visits_keep", "visits_replan"]
        ].to_string(index=False))

        print("\nExam days...", flush=True)
        tasks = [(s, n, agent.q.copy()) for n in SIZES for s in TEST_SEEDS]
        test = pd.DataFrame([row for rows in pool.map(test_one_day, tasks) for row in rows])
    test.to_csv(RESULTS / "replan_rl_test.csv", index=False)
    summarise(test)


def summarise(test):
    w = test.pivot_table(index=["setting", "seed"], columns="policy", values="drive_min")
    for setting, g in w.groupby(level=0):
        print(f"\n=== Exam, {setting}, {len(g)} unseen days ===")
        for p in ["never_replan", "best_of_all", "rule_big_promise", "rl_agent"]:
            d = g["best_of_all"] - g[p]
            print(f"  {p:17s} {g[p].mean():7.2f} min   vs best_of_all: {d.mean():+5.2f} min "
                  f"(better {int((d > 1e-6).sum())}, tie {int((d.abs() <= 1e-6).sum())}, "
                  f"worse {int((d < -1e-6).sum())})")
    print("\nAverage re-plans per day:",
          test.groupby(["setting", "policy"]).replans.mean().round(2).to_dict())


if __name__ == "__main__":
    main()
