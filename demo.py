"""
LIVE DEMO for the mid-sem evaluation (about 20-40 seconds).

    python demo.py            # default city (seed 0)
    python demo.py --seed 3   # a different random city

What it shows, step by step:
  1. The city: roads, depot, delivery stops (all SIMULATED)
  2. Morning plan: Nearest-Neighbour vs NN + 2-opt vs ACO
  3. The van starts driving...
  4. EVENTS: a traffic jam on the road ahead + a new order
  5. The system re-plans from the van's current stop with every strategy
  6. Metrics table + figures saved in results/figures/demo_*.png
"""

import argparse

from baseline.nearest_neighbor import nearest_neighbor
from baseline.two_opt import two_opt
from environment.city import City
from simulation.runner import run_scenario
from utils.metrics import route_cost
from visualization import plots


def pause(step):
    print("\n" + "=" * 70 + f"\n{step}\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--stops", type=int, default=15)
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
    print("\nNote: all data is simulated; see docs/RESULTS.md for the 10-seed averages.")


if __name__ == "__main__":
    main()
