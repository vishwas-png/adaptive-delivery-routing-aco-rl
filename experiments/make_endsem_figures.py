"""
Stage 8: figures for the end-sem report and slides, drawn from saved results (no new simulation).

Run:    python -m experiments.make_endsem_figures
Needs:  results/day_raw.csv, results/replan_rl_test.csv, results/replan_rollout_test.csv,
        results/replan_rollout_samples.csv, results/stats_tests.csv (python -m experiments.run_stats)
Output: results/figures/12_day_strategies.png ... 15_statistical_tests.png, and *_50.png versions
        of the mid-sem bar charts (figures 05, 06, 09, 10) with 50 cities
"""
from pathlib import Path

import pandas as pd

from utils.stats import paired_compare
from visualization import plots

RESULTS = Path(__file__).resolve().parent.parent / "results"

DAY_NAMES = {"always_nn_2opt": "Always 2-opt", "always_aco_cold": "Always cold ACO",
             "always_aco_warm": "Always warm ACO", "best_of_all": "Try all, keep the best"}


def day_figure():
    raw = pd.read_csv(RESULTS / "day_raw.csv")
    panels = []
    for setting, title in (("15_stops", "15 customers, 30 days"), ("25_stops", "25 customers, 30 days")):
        wide = raw[raw.setting == setting].pivot_table(index="seed", columns="policy", values="drive_min")
        rows = []
        for key, label in DAY_NAMES.items():
            r = paired_compare(wide[key], wide["never_replan"])
            rows.append((label, r["mean_saved"], r["ci_low"], r["ci_high"]))
        panels.append((title, rows))
    return plots.plot_saving_bars(panels, "Minutes saved per day vs never re-planning (line = 95% range)",
                                  "Uncertain day: only 'try all, keep the best' saves time reliably",
                                  "12_day_strategies.png", highlight="Try all, keep the best")


def replay_figure():
    a = pd.read_csv(RESULTS / "replan_rollout_samples.csv").advantage_min
    counts = {"No difference": int((a.abs() <= 1e-6).sum()), "Re-planning helped": int((a > 1e-6).sum()),
              "Re-planning hurt": int((a < -1e-6).sum())}
    return plots.plot_replay_outcomes(counts)


def exam_figure():
    rl = pd.read_csv(RESULTS / "replan_rl_test.csv")
    ro = pd.read_csv(RESULTS / "replan_rollout_test.csv")
    test = pd.concat([rl, ro[ro.policy == "replay_rule"]])
    order = [("never_replan", "Never\nre-plan"), ("best_of_all", "Try all\n(every change)"),
             ("rule_big_promise", "Simple rule"), ("rl_agent", "RL attempt 1\n(whole days)"),
             ("replay_rule", "RL attempt 2\n(replay)")]
    minutes, replans = {}, {}
    for setting, label in (("15_stops", "15 customers"), ("25_stops", "25 customers")):
        part = test[test.setting == setting]
        drive = part.pivot_table(index="seed", columns="policy", values="drive_min")
        minutes[label] = [float((drive["best_of_all"] - drive[k]).mean()) for k, _ in order]
        replans[label] = [float(part[part.policy == k].replans.mean()) for k, _ in order]
    return plots.plot_replan_exam([n for _, n in order], minutes, replans)


def stats_figure():
    t = pd.read_csv(RESULTS / "stats_tests.csv")
    pick = [
        ("static", "medium_20_stops", "ACO", "NN", "ACO vs nearest-neighbour (20)"),
        ("static", "medium_20_stops", "ACO", "NN + 2-opt", "ACO vs NN + 2-opt (20)"),
        ("static", "small_8_stops", "ACO", "NN", "ACO vs nearest-neighbour (8)"),
        ("static", "small_8_stops", "ACO", "NN + 2-opt", "ACO vs NN + 2-opt (8)"),
        ("dynamic", "15_stops", "aco_warm_30", "no_replan", "Re-plan (warm ACO) vs not (15)"),
        ("dynamic", "25_stops", "aco_warm_30", "no_replan", "Re-plan (warm ACO) vs not (25)"),
        ("dynamic", "15_stops", "aco_warm_30", "aco_cold_30", "Warm ACO vs cold ACO (15)"),
        ("dynamic", "25_stops", "aco_warm_30", "aco_cold_30", "Warm ACO vs cold ACO (25)"),
        ("day", "15_stops", "best_of_all", "never_replan", "Try all vs never, uncertain day (15)"),
        ("day", "25_stops", "best_of_all", "never_replan", "Try all vs never, uncertain day (25)"),
        ("replan_rollout", "15_stops", "replay_rule", "best_of_all", "Replay rule vs try all (15)"),
        ("replan_rollout", "25_stops", "replay_rule", "best_of_all", "Replay rule vs try all (25)"),
    ]
    rows = []
    for exp, setting, a, b, label in pick:
        r = t[(t.experiment == exp) & (t.setting == setting) & (t.A == a) & (t.B == b)].iloc[0]
        rows.append((label, r.mean_saved, r.ci_low, r.ci_high, bool(r.p_holm < 0.05)))
    return plots.plot_stats_forest(rows)


def main():
    for f in (day_figure, replay_figure, exam_figure, stats_figure):
        print("Figure:", f())
    for path in fifty_city_figures():
        print("Figure:", path)


if __name__ == "__main__":
    main()


def fifty_city_figures():
    """The mid-sem bar charts (figures 05, 06, 09, 10) redrawn with 50 cities instead of 10."""
    out = []
    st = pd.read_csv(RESULTS / "static_summary_50.csv")
    part = st[st.setting == "small_8_stops"]
    out.append(plots.plot_bar_comparison(list(part.method), list(part.gap_mean_pct), [0] * len(part),
                                         "Average % above optimum (lower is better)",
                                         "Static routing, 8 stops, 50 cities: distance from the true optimum",
                                         "05_static_gap_small_50.png"))
    part = st[st.setting == "medium_20_stops"]
    out.append(plots.plot_bar_comparison(list(part.method), list(part.cost_mean), list(part.cost_std),
                                         "Route travel time (min), mean ± std",
                                         "Static routing, 20 stops, 50 cities", "06_static_cost_medium_50.png"))
    dy = pd.read_csv(RESULTS / "dynamic_summary_50.csv")
    dy = dy[dy.strategy != "best_of_all"]
    for setting, fname in (("15_stops", "09_dynamic_saved_15_50.png"), ("25_stops", "10_dynamic_saved_25_50.png")):
        part = dy[dy.setting == setting]
        out.append(plots.plot_bar_comparison(list(part.strategy), list(part.saved_mean), list(part.saved_std),
                                             "Minutes saved vs no re-plan (mean ± std)",
                                             f"One-event scenario, {setting.replace('_', ' ')}, 50 cities: time saved",
                                             fname))
    return out
