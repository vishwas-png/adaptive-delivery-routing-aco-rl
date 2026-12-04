"""
ANIMATED MAP: one uncertain day, three ways of deciding WHEN to re-plan, side by side.
Simulating takes 10-30 s, then the window plays the day in about 2 minutes (about 1 with --speed 2).

    python visualize_day.py                 # seed 12, opens a live window
    python visualize_day.py --seed 8        # another day
    python visualize_day.py --save          # also save results/figures/day_animation_seed12.gif (several minutes)
    python visualize_day.py --snapshot 30,60,999   # still pictures at those minutes (999 = end of day)
    python visualize_day.py --speed 2       # play twice as fast

What you see (all data SIMULATED):
  * Three copies of the SAME day (same city, same jams, same new orders):
      left   = never re-plan,   middle = try all methods at every change, keep the fastest,
      right  = the rule learned by replay practice (keep or re-plan, from 27 situations).
  * The van (triangle) drives in real time. Solid blue = roads already driven,
    dashed = the van's current plan for the rest of the day.
  * Red zones = traffic jams. They appear at their start minute and disappear when they clear.
    The van does NOT know when a jam will clear.
  * Yellow stars = new orders (appear when the order comes in). Grey dots = delivered houses.
  * At every stop where something changed, the banner shows the decision:
    the situation the agent saw, and KEEP or RE-PLAN (and which method "try all" picked).
  * Top-right of each map: minutes driven so far and number of re-plans. Lower is better.
"""
import argparse
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.collections import LineCollection

from rl.replan_agent import describe_state, load_learned_rule, state_of
from simulation.day import DeliveryDay, fixed_policy

ROOT = Path(__file__).resolve().parent
BLUE, RED, YELLOW, INK, INK_2, ROAD, SURFACE, GREEN = (
    "#2a78d6", "#e34948", "#eda100", "#0b0b0b", "#52514e", "#cfcdc6", "#fcfcfb", "#008300")
METHOD = {"keep": "kept the same order", "nn_2opt": "picked 2-opt",
          "aco_warm": "picked warm ACO", "aco_cold": "picked fresh ACO"}
CHANGE = {"jam_start": "jam started", "jam_end": "jam cleared", "order": "new order"}


def simulate(seed, stops):
    """Run the same day with three policies, recording every leg and decision."""
    print(f"Simulating day {seed} ({stops} stops) three times... (about 10-30 s)")
    day = DeliveryDay(seed=seed, n_stops=stops)
    learned = load_learned_rule(ROOT / "results" / "replan_rollout_table.csv")
    runs = []
    for name, policy in (("Never re-plan", fixed_policy("keep")),
                         ("Try all, keep the best", fixed_policy("best_of_all")),
                         ("Learned rule (replay practice)", learned)):
        seen = []

        def watched(state, policy=policy, seen=seen):
            seen.append(" · ".join(describe_state(state_of(state))).replace("_", " "))
            return policy(state)

        trace = []
        result = day.run(watched, trace=trace)
        decisions = [e for e in trace if e["kind"] == "decision"]
        for d, situation in zip(decisions, seen):
            d["situation"] = situation
        runs.append({"name": name, "trace": trace, "legs": [e for e in trace if e["kind"] == "leg"],
                     "decisions": decisions, "total": result["total_drive_min"],
                     "replans": sum(not d["action"].startswith("keep") for d in decisions)})
        print(f"  {name:<32}{result['total_drive_min']:7.1f} min, {runs[-1]['replans']} re-plans")
    return day, runs


def van_at(run, t, pos):
    """Where is the van at minute t, how many minutes has it driven, and which stops are done?"""
    done, driven, where = set(), 0.0, pos[run["legs"][0]["road"][0]]
    for leg in run["legs"]:
        if t >= leg["t1"]:
            done.add(leg["to_node"])
            driven = leg["driven0"] + (leg["t1"] - leg["t0"])
            where = pos[leg["road"][-1]]
            continue
        if t >= leg["t0"]:
            gone = t - leg["t0"]
            driven = leg["driven0"] + gone
            for (u, v), m in zip(zip(leg["road"][:-1], leg["road"][1:]), leg["seg"]):
                if gone <= m or m == 0:
                    f = 0 if m == 0 else gone / m
                    where = (pos[u][0] + f * (pos[v][0] - pos[u][0]), pos[u][1] + f * (pos[v][1] - pos[u][1]))
                    break
                gone -= m
        break
    return where, driven, done


def trail(run, t, pos):
    xs, ys = [], []
    for leg in run["legs"]:
        if t < leg["t0"]:
            break
        gone = t - leg["t0"]
        for (u, v), m in zip(zip(leg["road"][:-1], leg["road"][1:]), leg["seg"]):
            xs.append(pos[u][0]), ys.append(pos[u][1])
            if gone < m:
                f = gone / m
                xs.append(pos[u][0] + f * (pos[v][0] - pos[u][0]))
                ys.append(pos[u][1] + f * (pos[v][1] - pos[u][1]))
                return xs, ys
            gone -= m
        xs.append(pos[leg["road"][-1]][0]), ys.append(pos[leg["road"][-1]][1])
    return xs, ys


def current_plan(run, t):
    last = None
    for leg in run["legs"]:
        if leg["t0"] <= t:
            last = leg
    return last["plan_road"] if last and t < run["legs"][-1]["t1"] else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=12)
    ap.add_argument("--stops", type=int, default=15)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--save", action="store_true", help="also save a GIF in results/figures/")
    ap.add_argument("--no-window", action="store_true", help="do not open a window (use with --save)")
    ap.add_argument("--snapshot", default="", help="save still pictures at these minutes, e.g. 20,45,999")
    args = ap.parse_args()
    if args.no_window or args.snapshot:
        matplotlib.use("Agg")

    day, runs = simulate(args.seed, args.stops)
    city = day.base_city
    pos = nx.get_node_attributes(city.graph, "pos")
    edges = list(city.graph.edges)
    mids = np.array([((pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2) for u, v in edges])
    jam_cx = [pos[j.centre] for j in day.jams]

    # Timeline: one frame every 0.5 simulated minutes (more with --speed), plus a pause at every
    # decision so the banner can be read. Live window: the timer is stretched at those frames.
    # GIF: the frame is repeated (a GIF cannot change its speed mid-way).
    step = 0.5 * args.speed
    end = max(r["legs"][-1]["t1"] for r in runs) + 1
    times = list(np.arange(0, end, step))
    hold = sorted({round(d["time"], 2) for r in runs for d in r["decisions"]})
    live_frames = sorted(set(times) | set(hold)) + [end]
    gif_frames = []
    for t in live_frames:
        gif_frames += [t] * (25 if t in hold else 60 if t == end else 1)

    fig, axes = plt.subplots(1, 3, figsize=(17, 7.4))
    fig.patch.set_facecolor(SURFACE)
    clock = fig.text(0.5, 0.97, "", ha="center", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.935, "Same day, same jams, same orders. Red zones = jams (they clear at times the van does not "
             "know). Stars = new orders. Solid = driven, dashed = current plan.", ha="center", fontsize=10, color=INK_2)
    summary = fig.text(0.5, 0.02, "", ha="center", fontsize=12, fontweight="bold")
    panels = []
    for ax, run in zip(axes, runs):
        ax.set_aspect("equal"), ax.set_xticks([]), ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        roads = LineCollection([[pos[u], pos[v]] for u, v in edges], colors=ROAD, linewidths=1.0, zorder=1)
        ax.add_collection(roads)
        ax.autoscale_view()
        circles = [plt.Circle(c, j.radius, color=RED, alpha=0.0, zorder=0) for c, j in zip(jam_cx, day.jams)]
        for c in circles:
            ax.add_patch(c)
        stops = city.stops
        houses = ax.scatter([pos[v][0] for v in stops], [pos[v][1] for v in stops], s=80, facecolor=SURFACE,
                            edgecolor=INK, linewidth=1.3, zorder=5)
        stars = ax.scatter([pos[o.node][0] for o in day.orders], [pos[o.node][1] for o in day.orders], s=230,
                           marker="*", color=YELLOW, edgecolor=INK, linewidth=0.8, zorder=6, alpha=0)
        ax.scatter(*pos[city.depot], s=230, marker="s", color=INK, zorder=6)
        ax.annotate("Depot", pos[city.depot], xytext=(8, 8), textcoords="offset points", fontweight="bold")
        plan_line, = ax.plot([], [], "--", color=BLUE, alpha=0.55, linewidth=1.6, zorder=2)
        trail_line, = ax.plot([], [], "-", color=BLUE, linewidth=3.0, solid_capstyle="round", zorder=3)
        van, = ax.plot([], [], marker="^", markersize=15, color=BLUE, markeredgecolor=INK, zorder=8)
        ax.set_title(run["name"], fontsize=13, pad=26)
        score = ax.text(0.5, 1.015, "", transform=ax.transAxes, ha="center", fontsize=11, color=INK_2)
        banner = ax.text(0.5, -0.04, "", transform=ax.transAxes, ha="center", va="top", fontsize=10.5,
                         wrap=True, bbox=dict(boxstyle="round,pad=0.5", facecolor=SURFACE, edgecolor=ROAD))
        panels.append(dict(ax=ax, run=run, roads=roads, circles=circles, houses=houses, stars=stars,
                           plan=plan_line, trail=trail_line, van=van, score=score, banner=banner))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.17, wspace=0.04)

    def draw(t):
        active = [j.start <= t < j.start + j.duration for j in day.jams]
        hot = np.zeros(len(edges), bool)
        for on, (cx, cy), j in zip(active, jam_cx, day.jams):
            if on:
                hot |= np.hypot(mids[:, 0] - cx, mids[:, 1] - cy) <= j.radius
        clock.set_text(f"Minute {min(t, end - 1):5.1f} of the day   ·   jams on the road now: {sum(active)}")
        for p in panels:
            run = p["run"]
            for c, on in zip(p["circles"], active):
                c.set_alpha(0.13 if on else 0.0)
            p["roads"].set_colors([RED if h else ROAD for h in hot])
            p["roads"].set_linewidths([2.6 if h else 1.0 for h in hot])
            p["stars"].set_alpha(None)
            where, driven, done = van_at(run, t, pos)
            p["stars"].set_facecolors([(0, 0, 0, 0) if t < o.arrival else ("#9a9893" if o.node in done else YELLOW)
                                       for o in day.orders])
            p["stars"].set_edgecolors([INK if t >= o.arrival else (0, 0, 0, 0) for o in day.orders])
            p["houses"].set_facecolors(["#9a9893" if v in done else SURFACE for v in city.stops])
            xs, ys = trail(run, t, pos)
            p["trail"].set_data(xs, ys)
            road = current_plan(run, t)
            p["plan"].set_data([pos[v][0] for v in road], [pos[v][1] for v in road])
            p["van"].set_data([where[0]], [where[1]])
            finished = t >= run["legs"][-1]["t1"]
            replans = sum(not d["action"].startswith("keep") for d in run["decisions"] if d["time"] <= t)
            p["score"].set_text(f"driven {driven:5.1f} min · re-plans {replans}" + ("  ✔ done" if finished else ""))
            recent = [d for d in run["decisions"] if d["time"] <= t]
            if t >= end:
                never = runs[0]["total"]
                p["banner"].set_text(f"FINAL: {run['total']:.1f} min driven\n"
                                     f"{never - run['total']:+.1f} min vs never re-plan\n{run['replans']} re-plans")
                p["banner"].get_bbox_patch().set_edgecolor(INK)
                p["banner"].get_bbox_patch().set_linewidth(2.5)
                p["banner"].set_fontweight("bold")
            elif recent:
                p["banner"].set_fontweight("normal")
                d = recent[-1]
                what = ", ".join(CHANGE[c] for c in d["changes"])
                if d["action"].startswith("best_of_all"):
                    verdict = "RE-PLAN: try all → " + METHOD[d["action"].split(":")[1]]
                else:
                    verdict = "KEEP the plan"
                fresh = t - d["time"] < 6
                p["banner"].set_text(f"minute {d['time']:.1f}: {what}\nsituation: {d['situation']}\n→ {verdict}")
                p["banner"].get_bbox_patch().set_edgecolor(
                    (GREEN if verdict.startswith("KEEP") else BLUE) if fresh else ROAD)
                p["banner"].get_bbox_patch().set_linewidth(2.5 if fresh else 1)
            else:
                p["banner"].set_text("no changes yet: following the morning plan")
        summary.set_text("This is ONE day. Over 30 test days: try all saves about 2 min/day; the learned rule "
                         "matches it with about 40% fewer re-plans." if t >= end else "")
        return []

    if args.snapshot:
        for minute in [float(x) for x in args.snapshot.split(",")]:
            draw(min(minute, end))
            out = ROOT / "results" / "figures" / f"day_snapshot_seed{args.seed}_min{minute:g}.png"
            fig.savefig(out, dpi=110)
            print("Saved:", out)
        return

    if args.save:
        out = ROOT / "results" / "figures" / f"day_animation_seed{args.seed}.gif"
        out.parent.mkdir(parents=True, exist_ok=True)
        print("Saving GIF (takes several minutes)...")
        FuncAnimation(fig, draw, frames=gif_frames, repeat=False).save(out, writer=PillowWriter(fps=22), dpi=70)
        print("Saved:", out)
    if not args.no_window:
        holdset = set(hold)

        def live(t):
            draw(t)
            anim.event_source.interval = 2500 if t in holdset else (10000 if t >= end else 60)
            return []

        print("Opening the animation window (close it to finish)...")
        anim = FuncAnimation(fig, live, frames=live_frames, interval=60, repeat=False)
        plt.show()


if __name__ == "__main__":
    main()
