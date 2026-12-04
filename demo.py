"""
LIVE DEMO (mid-sem steps 1-6, end-sem steps 7-8; about 30-60 seconds on a laptop).

    python demo.py            # default city (seed 0)
    python demo.py --seed 3   # a different random city
    python demo.py --no-day   # only the mid-sem steps 1-6

What it shows, step by step:
  1. The city: roads, depot, delivery stops (all SIMULATED)
  2. Morning plan: Nearest-Neighbour vs NN + 2-opt vs ACO
  3. The van starts driving...
  4. EVENTS: a traffic jam on the road ahead + a new order
  5. The system re-plans from the van's current stop with every strategy
  6. Metrics table + figures saved in results/figures/demo_*.png
  7. (end-sem) A full UNCERTAIN day: several jams that clear at unknown times + new orders
  8. (end-sem) Never re-plan vs "try all, keep the best" vs the rule learned by replay practice
"""

from pathlib import Path

import argparse

from baseline.nearest_neighbor import nearest_neighbor
from baseline.two_opt import two_opt
from environment.city import City
from rl.replan_agent import load_learned_rule
from simulation.day import DeliveryDay, fixed_policy
from simulation.runner import run_scenario
from utils.metrics import route_cost
from visualization import plots


def pause(step):
    print("\n" + "=" * 70 + f"\n{step}\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--stops", type=int, default=15)
    parser.add_argument("--no-day", action="store_true", help="skip the end-sem uncertain-day steps")
    args = parser.parse_args()

    pause("STEP 1 - Build the simulated city")
    city = City(n_stops=args.stops, seed=args.seed)
    print(f"Road network: {city.graph.number_of_nodes()} intersections, {city.graph.number_of_edges()} roads")
    print(f"Depot at node {city.depot}, {len(city.stops)} delivery stops")
    print(f"Dijkstra built a {city.cost_matrix.shape[0]}x{city.cost_matrix.shape[1]} travel-time matrix (minutes)")
    print("Figure:", plots.plot_city(city, name="demo_1_city.png"))

    pause("STEP 2 - Morning plan (static, before anything changes)")
    scenario = run_scenario(args.seed, n_stops=args.stops)   # builds the same city + ACO morning plan
    m = City(n_stops=args.stops, seed=args.seed).cost_matrix
    nn = nearest_neighbor(m)
    nn2 = two_opt(nn, m)
    print(f"  Nearest-Neighbour : {route_cost(nn, m):6.1f} min")
    print(f"  NN + 2-opt        : {route_cost(nn2, m):6.1f} min")
    print(f"  ACO (20 ants x 100 iterations): {scenario['morning_cost']:6.1f} min   <- used as the morning plan")
    print("  Route:", " -> ".join("Depot" if i == 0 else str(i) for i in scenario["morning_route"]))

    pause("STEP 3 - The van starts driving")
    print("  Driven so far:", " -> ".join("Depot" if i == 0 else str(i) for i in scenario["driven"]))
    print(f"  Time spent so far: {scenario['driven_cost']:.1f} min")

    pause("STEP 4 - Something changes!")
    for event in scenario["events"]:
        print("  EVENT:", event)
    print("  The city recomputes all travel times (Dijkstra) -> the old plan may now be bad.")

    pause("STEP 5 - Adapt: re-plan from the van's current stop")
    no_replan = scenario["results"]["no_replan"]["total_cost"]
    print(f"  {'strategy':<20}{'total time':>12}{'saved':>10}{'re-plan time':>15}")
    for name, r in scenario["results"].items():
        print(f"  {name:<20}{r['total_cost']:>10.1f} m{no_replan - r['total_cost']:>8.1f} m"
              f"{r['replan_seconds'] * 1000:>12.0f} ms")
    if scenario["optimal_total"] is not None:
        print(f"  {'(true optimum, reference)':<20}{scenario['optimal_total']:>7.1f} m")

    pause("STEP 6 - Figures")
    print("Figure:", plots.plot_dynamic_before_after(scenario, "aco_warm_30", name="demo_2_before_after.png"))
    if not args.no_day:
        uncertain_day(args)
    print("\nNote: all data is simulated; averages over many cities are in docs/RESULTS.md and docs/STATS.md.")


def describe_event(kind):
    return {"jam_start": "a jam started", "jam_end": "a jam cleared", "order": "a new order arrived"}[kind]


def uncertain_day(args):
    pause("STEP 7 - (end-sem) A full uncertain day")
    day = DeliveryDay(seed=args.seed, n_stops=args.stops)
    print(f"  Morning plan (ACO): {day.morning_cost:.1f} min. Today's events (the van does NOT know them in advance):")
    events = [(j.start, f"traffic jam, roads x{j.factor:g} slower within {j.radius:g} km "
                        f"(clears at minute {j.start + j.duration:.1f})") for j in day.jams]
    events += [(o.arrival, "new order") for o in day.orders]
    for minute, text in sorted(events):
        print(f"    minute {minute:5.1f}: {text}")

    pause("STEP 8 - (end-sem) Same day, three ways of deciding WHEN to re-plan")
    rule_file = Path(__file__).resolve().parent / "results" / "replan_rollout_table.csv"
    policies = {"Never re-plan": fixed_policy("keep"), "Try all, keep the best": fixed_policy("best_of_all")}
    if rule_file.exists():
        policies["Learned rule (replay practice)"] = load_learned_rule(rule_file)
    never = None
    print(f"  {'policy':<32}{'driving':>9}{'saved':>8}{'re-plan checks':>16}")
    last = None
    for name, policy in policies.items():
        last = day.run(policy)
        never = last["total_drive_min"] if never is None else never
        replans = sum(not e["action"].startswith("keep") for e in last["log"])
        print(f"  {name:<32}{last['total_drive_min']:>7.1f} m{never - last['total_drive_min']:>6.1f} m{replans:>16d}")
    print(f"\n  What '{name}' decided at each stop where something changed:")
    for e in last["log"]:
        changes = ", ".join(describe_event(c) for c in e["changes"])
        action = "re-plan (try all)" if e["action"].startswith("best_of_all") else "keep the plan"
        print(f"    minute {e['time']:5.1f}: {changes:<45} -> {action}")
    print("\n  This is ONE day. Over 30 days, 'try all' saves about 2 min a day on average, and the learned rule"
          "\n  matches it with about 40% fewer re-plans (docs/RESULTS.md). Try another day: python demo.py --seed <number>")


if __name__ == "__main__":
    main()
