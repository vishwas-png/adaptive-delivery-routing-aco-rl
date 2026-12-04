"""
All figures used in the report, slides and demo. Every function saves a PNG and returns its path.
Figures are drawn from real runs of our code; nothing is hand-made.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save to files, no GUI windows needed (works the same on macOS/Windows/Linux)
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

FIGURES = Path(__file__).resolve().parent.parent / "results" / "figures"

# Palette (validated categorical order) + neutral inks
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948")
SURFACE, INK, INK_2, GRID, ROAD = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#cfcdc6"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
    "text.color": INK, "axes.titleweight": "bold", "axes.titlesize": 12, "font.size": 10,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def _save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


# ----------------------------------------------------------------- city & routes
def _draw_city(ax, city, highlight_traffic=False):
    pos = nx.get_node_attributes(city.graph, "pos")
    edge_colors, widths = [], []
    for u, v in city.graph.edges:
        jammed = highlight_traffic and city.graph.edges[u, v]["traffic"] > 2.0
        edge_colors.append(RED if jammed else ROAD)
        widths.append(3.0 if jammed else 1.0)
    nx.draw_networkx_edges(city.graph, pos, ax=ax, edge_color=edge_colors, width=widths)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.set_xticks([]), ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    return pos


def _draw_route(ax, city, route, pos, color, width=2.2, style="-", label=None, zorder=3):
    first = True
    for a, b in zip(route[:-1], route[1:]):
        path = city.paths[a][b]
        xs = [pos[v][0] for v in path]
        ys = [pos[v][1] for v in path]
        ax.plot(xs, ys, style, color=color, linewidth=width, solid_capstyle="round",
                label=label if first else None, zorder=zorder)
        first = False


def _draw_locations(ax, city, pos, new_index=None):
    for idx, node in enumerate(city.locations):
        x, y = pos[node]
        if idx == 0:
            ax.scatter(x, y, s=220, marker="s", color=INK, zorder=5)
            ax.annotate("Depot", (x, y), xytext=(8, 8), textcoords="offset points", fontweight="bold")
        elif idx == new_index:
            ax.scatter(x, y, s=180, marker="*", color=YELLOW, edgecolor=INK, linewidth=0.8, zorder=5)
            ax.annotate(f"{idx} (NEW)", (x, y), xytext=(6, 6), textcoords="offset points", fontweight="bold")
        else:
            ax.scatter(x, y, s=90, color=SURFACE, edgecolor=INK, linewidth=1.4, zorder=5)
            ax.annotate(str(idx), (x, y), xytext=(6, 6), textcoords="offset points", color=INK_2)


def plot_city(city, name="01_city.png", title="Synthetic city: roads, depot and delivery stops"):
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    pos = _draw_city(ax, city)
    _draw_locations(ax, city, pos)
    ax.set_title(title)
    return _save(fig, name)


def plot_route(city, route, cost, name, title):
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    pos = _draw_city(ax, city)
    _draw_route(ax, city, route, pos, BLUE)
    _draw_locations(ax, city, pos)
    ax.set_title(f"{title}\nTotal travel time: {cost:.1f} min")
    return _save(fig, name)


def plot_routes_side_by_side(city, routes, name, title):
    """routes: list of (label, route, cost)."""
    fig, axes = plt.subplots(1, len(routes), figsize=(5.2 * len(routes), 5.6))
    for ax, (label, route, cost) in zip(np.atleast_1d(axes), routes):
        pos = _draw_city(ax, city)
        _draw_route(ax, city, route, pos, BLUE)
        _draw_locations(ax, city, pos)
        ax.set_title(f"{label}\n{cost:.1f} min", fontsize=11)
    fig.suptitle(title, fontweight="bold")
    return _save(fig, name)


def plot_dynamic_before_after(scenario, strategy, name="dynamic_before_after.png"):
    """Left: morning plan. Right: after the events, driven part + adapted plan + jam."""
    city = scenario["city"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 6.2))

    # The city object now contains the events, so for the left panel draw the
    # morning route on the same roads but without traffic highlighting / new stop.
    pos = _draw_city(left, city)
    _draw_route(left, city, scenario["morning_route"], pos, BLUE)
    _draw_locations(left, city, pos)
    left.set_title(f"Morning plan (ACO)\n{scenario['morning_cost']:.1f} min before any event")

    pos = _draw_city(right, city, highlight_traffic=True)
    result = scenario["results"][strategy]
    old_rest = scenario["morning_route"][len(scenario["driven"]) - 1:]
    _draw_route(right, city, old_rest, pos, BLUE, width=1.2, style="--", label="Old plan (not taken)", zorder=3)
    _draw_route(right, city, result["remaining_plan"], pos, ORANGE, label=f"Adapted plan ({strategy})", zorder=4)
    _draw_route(right, city, scenario["driven"], pos, INK_2, width=3.0, label="Already driven", zorder=4.5)
    _draw_locations(right, city, pos, new_index=scenario["new_index"])
    van = pos[city.locations[scenario["driven"][-1]]]
    right.scatter(*van, s=260, marker="v", color=ORANGE, edgecolor=INK, zorder=6)
    right.annotate("Van here\nwhen events hit", van, xytext=(10, -28), textcoords="offset points", fontsize=9)
    right.plot([], [], color=RED, linewidth=3, label="Traffic jam (x3 slower)")
    right.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9)
    no_replan = scenario["results"]["no_replan"]["total_cost"]
    right.set_title(f"After traffic spike + new order\n{strategy}: {result['total_cost']:.1f} min  "
                    f"(no re-plan: {no_replan:.1f} min)")
    return _save(fig, name)


# ------------------------------------------------------------------- ACO / RL
def plot_aco_convergence(colony, reference_costs, name="aco_convergence.png"):
    """reference_costs: dict label -> cost, drawn as flat lines (e.g. NN, NN+2opt, optimum)."""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    iters = np.arange(1, len(colony.best_cost_history) + 1)
    ax.plot(iters, colony.mean_cost_history, color=AQUA, linewidth=1.5, label="Average ant this iteration")
    ax.plot(iters, colony.best_cost_history, color=BLUE, linewidth=2.2, label="Best route found so far")
    colors = [ORANGE, YELLOW, INK_2]
    for (label, cost), color in zip(reference_costs.items(), colors):
        ax.axhline(cost, color=color, linewidth=1.2, linestyle="--")
        ax.annotate(f"{label} ({cost:.1f})", (iters[-1], cost), xytext=(-4, 4), textcoords="offset points",
                    ha="right", fontsize=9, color=INK_2)
    ax.set_xlabel("ACO iteration")
    ax.set_ylabel("Route travel time (min)")
    ax.set_title("ACO convergence")
    ax.legend(loc="upper right")
    return _save(fig, name)


def plot_pheromone_evolution(colony, name="aco_pheromone_evolution.png"):
    snaps = sorted(colony.pheromone_snapshots.items())
    fig, axes = plt.subplots(1, len(snaps), figsize=(3.6 * len(snaps), 3.6))
    for ax, (iteration, matrix) in zip(np.atleast_1d(axes), snaps):
        normalised = matrix / matrix.max()
        ax.imshow(normalised, cmap="Blues", vmin=0, vmax=1)
        ax.set_title(f"Iteration {iteration + 1}", fontsize=10)
        ax.set_xlabel("to location")
        ax.set_ylabel("from location")
        ax.grid(False)
    fig.suptitle("Pheromone matrix (darker = stronger trail): the colony 'agrees' on fewer legs over time",
                 fontweight="bold", fontsize=11)
    return _save(fig, name)


def plot_rl_training(router, optimal_cost, name="rl_training_curve.png", window=200):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    costs = np.array(router.episode_costs)
    smooth = np.convolve(costs, np.ones(window) / window, mode="valid")
    ax.plot(np.arange(len(smooth)) + window, smooth, color=AQUA, linewidth=1.5,
            label=f"Training episode cost ({window}-episode average, includes exploration)")
    ep, greedy = zip(*router.greedy_costs)
    ax.plot(ep, greedy, color=BLUE, linewidth=2.2, label="Greedy route from current Q-table")
    ax.axhline(optimal_cost, color=INK_2, linestyle="--", linewidth=1.2)
    ax.annotate(f"True optimum ({optimal_cost:.1f})", (len(costs), optimal_cost), xytext=(-4, 5),
                textcoords="offset points", ha="right", fontsize=9, color=INK_2)
    ax.set_xlabel("Training episode")
    ax.set_ylabel("Route travel time (min)")
    ax.set_title("Q-learning training (reward = minus travel time)")
    ax.legend(loc="upper right", fontsize=9)
    return _save(fig, name)


def plot_state_explosion(sizes, name="rl_state_explosion.png"):
    from rl.q_learning import state_space_size
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    counts = [state_space_size(n) for n in sizes]
    ax.bar(sizes, counts, color=BLUE, width=0.7)
    ax.set_yscale("log")
    ax.set_xlabel("Number of delivery stops")
    ax.set_ylabel("Number of states (log scale)")
    ax.set_title("Why a Q-table does not scale: states = (stops + 1) x 2^stops")
    for n, c in zip(sizes, counts):
        if n in (8, 10, 15, 20):
            ax.annotate(f"{c:,}", (n, c), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=8)
    return _save(fig, name)


# ---------------------------------------------------------------- comparisons
def plot_bar_comparison(labels, means, stds, ylabel, title, name, reference=None):
    fig, ax = plt.subplots(figsize=(max(6.5, 1.35 * len(labels)), 4.5))
    x = np.arange(len(labels))
    has_spread = any(sd > 0 for sd in stds)
    ax.bar(x, means, yerr=stds if has_spread else None, color=BLUE, width=0.6, capsize=4,
           error_kw={"ecolor": INK_2, "elinewidth": 1})
    ax.grid(axis="x", visible=False)
    for xi, m in zip(x, means):
        # value printed inside the bar foot so the error bar never covers it
        ax.annotate(f"{m:.1f}", (xi, 0), xytext=(0, 5), textcoords="offset points", ha="center",
                    fontsize=9, color=INK if m <= 0.5 else SURFACE, fontweight="bold")
    if reference is not None:
        ax.axhline(reference, color=INK_2, linestyle="--", linewidth=1.2)
        ax.annotate(f"Optimum ({reference:.1f})", (x[-1] + 0.3, reference), xytext=(0, 4),
                    textcoords="offset points", ha="right", fontsize=9, color=INK_2)
    ax.set_xticks(x, labels, rotation=15)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_ylim(bottom=0)  # bars always start at zero, otherwise small differences look huge
    return _save(fig, name)


# ------------------------------------------------------- end-sem (after mid-sem)
NOT_PROVEN = "#9a9893"     # neutral grey: "could be luck"


def plot_saving_bars(panels, xlabel, title, name, highlight=None):
    """
    Small multiples of horizontal bars with 95% CI whiskers.
    panels: list of (panel_title, [(label, mean, ci_low, ci_high), ...]).
    highlight: label drawn in orange (named in the title, so colour is never the only cue).
    """
    fig, axes = plt.subplots(1, len(panels), figsize=(6.2 * len(panels), 0.62 * len(panels[0][1]) + 1.6),
                             sharex=True)
    for ax, (panel_title, rows) in zip(np.atleast_1d(axes), panels):
        labels = [r[0] for r in rows]
        y = np.arange(len(rows))[::-1]
        for yi, (label, mean, lo, hi) in zip(y, rows):
            color = ORANGE if label == highlight else BLUE
            ax.barh(yi, mean, color=color, height=0.55)
            ax.plot([lo, hi], [yi, yi], color=INK_2, linewidth=1.2)
            ax.annotate(f"{mean:+.1f}", (max(hi, 0), yi), xytext=(5, 0), textcoords="offset points",
                        va="center", fontsize=9, color=INK)
        ax.axvline(0, color=INK_2, linewidth=1)
        ax.set_yticks(y, labels)
        ax.grid(axis="y", visible=False)
        ax.set_title(panel_title, fontsize=11)
        ax.set_xlabel(xlabel)
    fig.suptitle(title, fontweight="bold")
    fig.tight_layout()
    return _save(fig, name)


def plot_replay_outcomes(counts, name="13_replay_decisions.png"):
    """counts: dict label -> number of decisions (e.g. no difference / helped / hurt)."""
    total = sum(counts.values())
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    labels = list(counts)
    y = np.arange(len(labels))[::-1]
    colors = [NOT_PROVEN, BLUE, ORANGE]
    for yi, label, color in zip(y, labels, colors):
        n = counts[label]
        ax.barh(yi, n, color=color, height=0.55)
        ax.annotate(f"{n}  ({100 * n / total:.0f}%)", (n, yi), xytext=(5, 0), textcoords="offset points",
                    va="center", fontsize=10, color=INK)
    ax.set_yticks(y, labels)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, total * 1.18)
    ax.set_xlabel("Number of decisions")
    ax.set_title(f"Replay practice: what re-planning did at each of {total} decisions\n"
                 "(same day replayed with and without re-planning, 150 practice days)", fontsize=11)
    return _save(fig, name)


def plot_grouped_bars(categories, series, ylabel, title, ax):
    """series: dict name -> list of values (one per category). Draws on the given axis."""
    x = np.arange(len(categories))
    width = 0.8 / len(series)
    for k, ((label, values), color) in enumerate(zip(series.items(), [BLUE, ORANGE, AQUA])):
        xs = x - 0.4 + width * (k + 0.5)
        ax.bar(xs, values, width=width - 0.03, color=color, label=label)
        for xi, v in zip(xs, values):
            below = v < -1e-9                      # label at the bar's end, outside the bar
            ax.annotate(f"{v:.1f}", (xi, v), xytext=(0, -11 if below else 3), textcoords="offset points",
                        ha="center", fontsize=8, color=INK)
    ax.axhline(0, color=INK_2, linewidth=1)
    ax.set_xticks(x, categories, rotation=0, fontsize=9)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=len(series), fontsize=9)


def plot_replan_exam(categories, minutes, replans, name="14_replan_exam.png"):
    """Two separate charts side by side (never two y-scales on one chart)."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 4.6))
    plot_grouped_bars(categories, minutes, "Minutes compared with 'try all, keep the best'",
                      "Driving time (0 = as good as try-all; below 0 = worse)", left)
    plot_grouped_bars(categories, replans, "Re-plans per day", "Computing effort: re-plans per day", right)
    fig.suptitle("Exam on 30 unseen days: deciding WHEN to re-plan", fontweight="bold")
    fig.tight_layout()
    return _save(fig, name)


def plot_stats_forest(rows, name="15_statistical_tests.png"):
    """
    rows: list of (label, mean_saved, ci_low, ci_high, proven: bool).
    Blue filled dot = proven (p < 0.05 after Holm); grey hollow dot = could be luck.
    """
    fig, ax = plt.subplots(figsize=(9.5, 0.5 * len(rows) + 1.6))
    y = np.arange(len(rows))[::-1]
    for yi, (label, mean, lo, hi, proven) in zip(y, rows):
        color = BLUE if proven else NOT_PROVEN
        ax.plot([lo, hi], [yi, yi], color=color, linewidth=2)
        ax.scatter(mean, yi, s=70, color=color if proven else SURFACE, edgecolor=color, linewidth=2, zorder=3)
        ax.annotate(f"{mean:+.1f}  {'proven' if proven else 'could be luck'}", (hi, yi), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.axvline(0, color=INK_2, linewidth=1, linestyle="--")
    ax.set_yticks(y, [r[0] for r in rows])
    ax.grid(axis="y", visible=False)
    ax.set_xlim(min(r[2] for r in rows) - 1, max(r[3] for r in rows) + 6)
    ax.set_xlabel("Minutes saved by the first method (dot = average, line = 95% range)")
    ax.set_title("Which claims are real? Wilcoxon test with Holm correction, same cities for both methods",
                 fontsize=11)
    ax.scatter([], [], s=70, color=BLUE, label="Proven (p < 0.05)")
    ax.scatter([], [], s=70, color=SURFACE, edgecolor=NOT_PROVEN, linewidth=2, label="Could be luck")
    ax.legend(loc="lower right", fontsize=9)
    fig.text(0.01, -0.02, "Note: each 95% range is for one comparison on its own. The verdict uses the stricter Holm "
             "correction for running many tests at once,\nso a range that just misses 0 can still be 'could be luck' "
             "(e.g. warm vs cold ACO at 25 customers).", fontsize=8.5, color=INK_2, ha="left", va="top")
    return _save(fig, name)
