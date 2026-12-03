"""
Experiment 6 (Stage 6, second attempt): learn WHEN to re-plan by "replay practice".

Why a second attempt?
  The first agent (experiments/run_replan_rl.py) learned from whole days. But two days differ
  by 20-30 minutes just because of the city and the jams, while keep-vs-replan changes a day
  by about 1 minute. The agent could not hear that 1-minute signal through the noise, and on
  the exam it lost to "try all, keep the best" (best_of_all).

Replay practice (in the literature: a "rollout", one step of policy iteration, Bertsekas):
  1. Play a practice day with best_of_all (re-plan at every change).
  2. For EACH decision k of that day, replay the SAME day, but at decision k choose "keep"
     instead (everything before and after stays the same: best_of_all).
  3. advantage_k = drive(keep at k) - drive(best_of_all).  > 0 means re-planning at k helped.
  Because both versions are the same day, the city and jams cancel out: no noise from them.
  The simulator is fully repeatable, so the replay is exact.
  4. For each of the 27 situations, average the advantage. Learned rule:
     re-plan in a situation only if re-planning helped there on average.

Run:    python -m experiments.run_replan_rollout [n_workers]   (about 20-30 min with 4 workers)
        Each practice day's result is saved in .cache/rollout/ as soon as it is done, so if the
        run is stopped, running it again continues where it stopped. Fewer workers = less memory.
Output: results/replan_rollout_samples.csv, results/replan_rollout_table.csv,
        results/replan_rollout_test.csv
"""
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

from experiments.run_replan_rl import CACHE, RESULTS, SIZES, TEST_SEEDS, TRAIN_SEEDS, get_day, rule_big_promise
from rl.replan_agent import N_STATES, describe_state, state_of
from simulation.day import fixed_policy


def scripted(forced_at=None, record=None):
    """best_of_all at every decision, except "keep" at decision number forced_at."""
    count = [0]

    def act(day_state):
        k = count[0]
        count[0] += 1
        if record is not None:
            s = state_of(day_state)
            record.append({"decision": k, "state": s, "stops_left_n": day_state.stops_left,
                           "n_active_jams": len(day_state.active_jams),
                           "changes": "+".join(day_state.changes)})
        return "keep" if k == forced_at else "best_of_all"
    return act


ROLLOUT_CACHE = CACHE.parent / "rollout"


def replay_one_day(seed):
    """Worker: one practice day -> one row per decision, with its measured advantage."""
    done_file = ROLLOUT_CACHE / f"day_{seed}.csv"
    if done_file.exists():
        return pd.read_csv(done_file).to_dict("records")
    day = get_day(seed, 15)
    record = []
    base = day.run(scripted(record=record))["total_drive_min"]
    rows = []
    for rec in record:
        keep = day.run(scripted(forced_at=rec["decision"]))["total_drive_min"]
        rows.append(dict(rec, seed=seed, drive_all_replan=base, drive_keep_here=keep,
                         advantage_min=keep - base))
    ROLLOUT_CACHE.mkdir(parents=True, exist_ok=True)
    tmp = done_file.with_suffix(f".{os.getpid()}.tmp")
    pd.DataFrame(rows, columns=["decision", "state", "stops_left_n", "n_active_jams", "changes", "seed",
                                "drive_all_replan", "drive_keep_here", "advantage_min"]).to_csv(tmp, index=False)
    os.replace(tmp, done_file)
    return rows


def table_policy(replan_states):
    def act(day_state):
        return "best_of_all" if state_of(day_state) in replan_states else "keep"
    return act


def test_one_day(task):
    seed, n_stops, replan_states = task
    day = get_day(seed, n_stops)
    policies = {"never_replan": fixed_policy("keep"), "best_of_all": fixed_policy("best_of_all"),
                "rule_big_promise": rule_big_promise, "replay_rule": table_policy(replan_states)}
    rows = []
    for name, p in policies.items():
        r = day.run(p)
        rows.append({"setting": f"{n_stops}_stops", "seed": seed, "policy": name,
                     "drive_min": r["total_drive_min"],
                     "replans": sum(not e["action"].startswith("keep") for e in r["log"])})
    return rows


def main(n_workers=os.cpu_count()):
    t0 = time.time()
    with Pool(n_workers) as pool:
        samples = pd.DataFrame([r for rows in pool.imap_unordered(replay_one_day, list(TRAIN_SEEDS)) for r in rows])
        print(f"Replay practice done: {len(samples)} decisions from {len(TRAIN_SEEDS)} days, "
              f"{time.time() - t0:.0f}s", flush=True)
        samples.to_csv(RESULTS / "replan_rollout_samples.csv", index=False)

        a = samples.advantage_min
        print(f"Re-planning helped in {int((a > 1e-6).sum())}, made no difference in "
              f"{int((a.abs() <= 1e-6).sum())}, hurt in {int((a < -1e-6).sum())} decisions. "
              f"Mean advantage {a.mean():+.3f} min per decision.")

        g = samples.groupby("state").advantage_min
        table = pd.DataFrame({"n": g.size(), "mean_adv": g.mean(), "helped": g.apply(lambda x: (x > 1e-6).sum()),
                              "hurt": g.apply(lambda x: (x < -1e-6).sum())}).reindex(range(N_STATES))
        for i, col in enumerate(["stops_left", "promise", "jam_age"]):
            table.insert(i, col, [describe_state(s)[i] for s in table.index])
        # Re-plan unless it hurt on average. Situations never seen: re-plan (the safe default).
        table["learned_choice"] = np.where(table.mean_adv.fillna(1) >= 0, "replan", "keep")
        table.to_csv(RESULTS / "replan_rollout_table.csv", index_label="state")
        print(table[table.n.notna()].round(3).to_string())

        replan_states = set(table.index[table.learned_choice == "replan"])
        tasks = [(s, n, replan_states) for n in SIZES for s in TEST_SEEDS]
        test = pd.DataFrame([r for rows in pool.map(test_one_day, tasks) for r in rows])
    test.to_csv(RESULTS / "replan_rollout_test.csv", index=False)

    w = test.pivot_table(index=["setting", "seed"], columns="policy", values="drive_min")
    for setting, gg in w.groupby(level=0):
        print(f"\n=== Exam, {setting}, {len(gg)} unseen days ===")
        for p in ["never_replan", "best_of_all", "rule_big_promise", "replay_rule"]:
            d = gg["best_of_all"] - gg[p]
            print(f"  {p:17s} {gg[p].mean():7.2f} min   vs best_of_all: {d.mean():+5.2f} min "
                  f"(better {int((d > 1e-6).sum())}, tie {int((d.abs() <= 1e-6).sum())}, "
                  f"worse {int((d < -1e-6).sum())})")
    print("\nAverage re-plans per day:", test.groupby(["setting", "policy"]).replans.mean().round(2).to_dict())
    print(f"Total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count())
