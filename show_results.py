"""
FINAL RESULTS ON ONE SCREEN (about 2 seconds; reads the saved result files, re-runs nothing).

    python show_results.py

Every number comes from results/*.csv, produced by the experiments in experiments/.
"Proven" = p < 0.05 after Holm correction (paired Wilcoxon signed-rank test, docs/STATS.md).
To see one simulated day step by step instead, run:  python demo.py --seed 12
"""
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parent / "results"
STATS = pd.read_csv(R / "stats_tests.csv")


def header(text):
    print("\n" + "=" * 78 + f"\n{text}\n" + "=" * 78)


def proven(experiment, setting, a, b):
    row = STATS[(STATS.experiment == experiment) & (STATS.setting == setting) & (STATS.A == a) & (STATS.B == b)]
    if row.empty:
        return ""
    r = row.iloc[0]
    word = "PROVEN" if r.p_holm < 0.05 else "could be luck"
    return f"{a} vs {b}: {r.mean_saved:+.2f} min, {word} (p_Holm = {r.p_holm:.3f})"


def static():
    header("1. PLANNING THE ROUTE (nothing changes), 50 simulated cities")
    s = pd.read_csv(R / "static_raw_50.csv")
    small = s[s.setting == "small_8_stops"]
    print("8 stops (the true best route is known):")
    print(f"  {'method':<14}{'avg minutes':>12}{'% above best':>14}{'found the best':>17}")
    for m, g in small.groupby("method", sort=False):
        found = (g.gap_to_optimum_pct.abs() < 1e-6).sum()
        print(f"  {m:<14}{g.cost_min.mean():>12.2f}{g.gap_to_optimum_pct.mean():>13.2f}%{found:>12d} / 50")
    print("\n20 stops:")
    for m, g in s[s.setting == "medium_20_stops"].groupby("method", sort=False):
        print(f"  {m:<14}{g.cost_min.mean():>12.2f} min")
    print("\n  " + proven("static", "medium_20_stops", "ACO", "NN"))
    print("  " + proven("static", "medium_20_stops", "ACO", "NN + 2-opt"))


def one_event():
    header("2. RE-PLANNING AFTER ONE JAM + NEW ORDER, 50 simulated cities")
    d = pd.read_csv(R / "dynamic_raw_50.csv")
    print(f"  {'strategy':<20}{'15 stops':>10}{'saved':>8}{'25 stops':>11}{'saved':>8}")
    w = {st: g.groupby("strategy").total_min.mean() for st, g in d.groupby("setting")}
    for strat in ["no_replan", "reroute_roads_only", "nn_2opt", "aco_cold_30", "aco_warm_30", "best_of_all"]:
        a, b = w["15_stops"], w["25_stops"]
        print(f"  {strat:<20}{a[strat]:>10.2f}{a['no_replan'] - a[strat]:>8.2f}{b[strat]:>11.2f}{b['no_replan'] - b[strat]:>8.2f}")
    print("\n  " + proven("dynamic", "15_stops", "aco_warm_30", "no_replan"))
    print("  " + proven("dynamic", "15_stops", "aco_warm_30", "aco_cold_30") + "   <- warm start NOT proven")

    o = pd.read_csv(R / "oracle_raw.csv")
    print("\n  Perfect-judge check (50 more scenarios with varied jams):")
    for st, g in o.groupby("setting"):
        wide = g.pivot_table(index="seed", columns="strategy", values="total_min")
        judge = wide.min(axis=1).mean()   # best strategy per scenario, picked afterwards
        print(f"    {st}: always warm ACO {wide.aco_warm_30.mean():.2f} | perfect judge {judge:.2f}"
              f" | try all, keep the best {judge:.2f} (the jam never changes, so it can calculate the best)")


def uncertain_day():
    header("3. THE UNCERTAIN DAY (jams clear at unknown times), 30 test days")
    s = pd.read_csv(R / "day_summary.csv")
    print(f"  {'policy':<18}{'15 stops':>10}{'days worse':>12}{'25 stops':>11}{'days worse':>12}")
    for pol, g in s.groupby("policy", sort=False):
        a, b = g[g.setting == "15_stops"].iloc[0], g[g.setting == "25_stops"].iloc[0]
        print(f"  {pol:<18}{a.drive_mean + 1e-9:>10.2f}{int(a.worse_than_never):>9d}/30{b.drive_mean + 1e-9:>11.2f}{int(b.worse_than_never):>9d}/30")
    print("  ('days worse' = days on which it drove more than never re-planning)")
    print("\n  " + proven("day", "15_stops", "best_of_all", "never_replan"))


def when_to_replan():
    header("4. LEARNING WHEN TO RE-PLAN, 30 unseen test days (practice: 150 other days, 15 stops only)")
    rl = pd.read_csv(R / "replan_rl_test.csv")
    ro = pd.read_csv(R / "replan_rollout_test.csv")
    both = pd.concat([rl[["setting", "policy", "drive_min", "replans"]],
                      ro[ro.policy == "replay_rule"][["setting", "policy", "drive_min", "replans"]]])
    names = {"never_replan": "never re-plan", "best_of_all": "try all, every change",
             "rule_big_promise": "hand-written rule", "rl_agent": "RL 1: Q-learning",
             "replay_rule": "RL 2: replay rule"}
    m = both.groupby(["policy", "setting"]).mean()
    print(f"  {'policy':<24}{'15 stops':>10}{'re-plans/day':>14}{'25 stops':>11}{'re-plans/day':>14}")
    for pol, name in names.items():
        a, b = m.loc[(pol, "15_stops")], m.loc[(pol, "25_stops")]
        print(f"  {name:<24}{a.drive_min:>10.2f}{a.replans:>14.2f}{b.drive_min:>11.2f}{b.replans:>14.2f}")
    t = pd.read_csv(R / "replan_rollout_samples.csv")
    col = "advantage_min" if "advantage_min" in t.columns else [c for c in t.columns if "adv" in c][0]
    same = (t[col].abs() <= 1e-6).sum()
    print(f"\n  Replay practice: {len(t)} decisions; re-planning made no difference in {same} "
          f"({same / len(t):.0%}), helped in {(t[col] > 1e-6).sum()}, hurt in {(t[col] < -1e-6).sum()}.")
    print("  " + proven("replan_rollout", "15_stops", "replay_rule", "best_of_all") + "   <- equal, with fewer re-plans")


if __name__ == "__main__":
    print("FINAL RESULTS (all data SIMULATED). Minutes = total driving time; lower is better.")
    static()
    one_event()
    uncertain_day()
    when_to_replan()
    print("\nFigures: results/figures/12_day_strategies.png ... 15_statistical_tests.png. "
          "Full tests: docs/STATS.md")
