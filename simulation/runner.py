"""
Dynamic delivery simulation: plan -> drive -> something changes -> adapt -> finish.

One scenario:
  1. Build a city and plan the full route with ACO (the "morning plan").
  2. The van drives the first `event_after` stops of that plan.
  3. Two events happen at once: a traffic spike on the road ahead + a new order.
  4. From the van's CURRENT stop, each strategy decides how to finish the round.
  5. Total time = time already driven + time of the remaining (adapted) route,
     measured under the NEW traffic conditions.

Strategies compared (from "does nothing" to "fully adaptive"):
  no_replan          keep the old stop order AND the old roads; new order squeezed in cheaply
  reroute_roads_only keep the old stop order, but re-run Dijkstra for each leg (like Google Maps)
  nn_2opt            re-plan the remaining order with nearest-neighbour + 2-opt
  aco_cold_30        re-plan with ACO from scratch, 30 iterations
  aco_warm_30        re-plan with ACO, 30 iterations, starting from the morning pheromone
  aco_cold_100       re-plan with ACO from scratch, 100 iterations (bigger compute budget)
  best_of_all        run ALL the strategies above, then keep the plan with the lowest time
                     (added after mid-sem). In this one-event scenario the traffic does not
                     change again after the events, so every plan's time is known exactly
                     at re-plan time, and best_of_all always matches the best strategy.

Simplification (stated honestly): events are only noticed when the van is AT a stop,
not in the middle of a road.
"""

import time

import numpy as np

from aco.ant_colony import AntColony
from baseline.exact import held_karp
from baseline.two_opt import nearest_neighbor_2opt
from environment.city import City
from simulation.events import NewOrder, TrafficSpike
from utils.metrics import is_valid_route, route_cost

STRATEGIES = ["no_replan", "reroute_roads_only", "nn_2opt", "aco_cold_30", "aco_warm_30", "aco_cold_100",
              "best_of_all"]


def cheapest_insertion(order, new_stop, cost_matrix):
    """Insert new_stop where it adds the least extra time, without reordering anything else."""
    best_position, best_extra = None, np.inf
    for k in range(len(order) - 1):
        a, b = order[k], order[k + 1]
        extra = cost_matrix[a, new_stop] + cost_matrix[new_stop, b] - cost_matrix[a, b]
        if extra < best_extra:
            best_position, best_extra = k + 1, extra
    return order[:best_position] + [new_stop] + order[best_position:]


def warm_start_pheromone(pheromone, new_size, reset_strength=0.5):
    """
    Reuse the morning pheromone, but partially reset it towards the average.
    reset_strength = 0   -> keep the morning trails exactly (full memory)
    reset_strength = 1   -> forget everything (same as a cold start)
    A partial reset is needed because the morning trails strongly favour the OLD order,
    which may now be bad (measured problem, see docs/ERRORS_AND_PROBLEMS.md).
    The new order adds a row/column, which gets the average value (no prior knowledge).
    """
    average = pheromone.mean()
    blended = (1 - reset_strength) * pheromone + reset_strength * average
    padded = np.full((new_size, new_size), average)
    n = len(pheromone)
    padded[:n, :n] = blended
    return padded


def run_scenario(seed, n_stops=15, event_after=5, spike_factor=3.0, spike_radius=1.0,
                 strategies=STRATEGIES, grid_size=8, reset_strength=0.5):
    city = City(n_stops=n_stops, grid_size=grid_size, seed=seed)
    morning_matrix = city.cost_matrix.copy()

    # 1) Morning plan with ACO.
    morning_colony = AntColony(n_iterations=100, seed=seed)
    morning_route = morning_colony.solve(morning_matrix)

    # 2) Drive the first `event_after` stops.
    driven = morning_route[:event_after + 1]
    current = driven[-1]
    driven_cost = route_cost(driven, morning_matrix)
    old_remaining = morning_route[event_after:]          # current ... -> depot, old order
    old_roads = {(old_remaining[k], old_remaining[k + 1]): city.paths[old_remaining[k]][old_remaining[k + 1]]
                 for k in range(len(old_remaining) - 1)}

    # 3) Events: a jam on the road the van is about to take, and a new customer somewhere random.
    #    The jam sits in the middle of the next leg's roads (not at a customer's door,
    #    because a jam at the door cannot be avoided by any strategy).
    rng = np.random.default_rng(seed + 1000)
    next_leg_roads = city.paths[old_remaining[0]][old_remaining[1]]
    if len(next_leg_roads) < 3:
        next_leg_roads = city.paths[old_remaining[1]][old_remaining[2]]
    jam_centre = next_leg_roads[len(next_leg_roads) // 2]
    free_nodes = [v for v in city.graph.nodes if v not in city.locations]
    new_node = int(free_nodes[rng.integers(len(free_nodes))])
    event_log = [TrafficSpike(jam_centre, spike_radius, spike_factor).apply(city),
                 NewOrder(new_node).apply(city)]
    new_matrix = city.cost_matrix
    new_index = len(city.locations) - 1
    to_visit = old_remaining[1:-1] + [new_index]

    # 4) Each strategy finishes the round from `current`.
    results = {}
    for name in strategies:
        if name == "best_of_all":
            continue                                    # computed below, from the others
        t0 = time.perf_counter()
        if name in ("no_replan", "reroute_roads_only"):
            plan = cheapest_insertion(old_remaining, new_index, new_matrix)
        elif name == "nn_2opt":
            plan = nearest_neighbor_2opt(new_matrix, current, to_visit, 0)
        elif name == "aco_cold_30":
            plan = AntColony(n_iterations=30, seed=seed).solve(new_matrix, current, to_visit, 0)
        elif name == "aco_warm_30":
            warm = warm_start_pheromone(morning_colony.pheromone, len(new_matrix), reset_strength)
            plan = AntColony(n_iterations=30, seed=seed).solve(new_matrix, current, to_visit, 0,
                                                               initial_pheromone=warm)
        elif name == "aco_cold_100":
            plan = AntColony(n_iterations=100, seed=seed).solve(new_matrix, current, to_visit, 0)
        else:
            raise ValueError(name)
        runtime = time.perf_counter() - t0

        assert is_valid_route(plan, current, to_visit, 0), f"{name} produced an invalid route"
        if name == "no_replan":
            # Old legs are driven on the OLD roads, now evaluated with the new (jammed) traffic.
            remaining_cost = float(sum(city.path_minutes(old_roads[(a, b)]) if (a, b) in old_roads
                                 else new_matrix[a, b] for a, b in zip(plan[:-1], plan[1:])))
        else:
            remaining_cost = route_cost(plan, new_matrix)
        results[name] = {"remaining_plan": plan, "remaining_cost": remaining_cost,
                         "total_cost": driven_cost + remaining_cost, "replan_seconds": runtime}

    if "best_of_all" in strategies:
        # Needs every other strategy. Its re-plan time is the sum of all of theirs.
        others = {k: v for k, v in results.items()}
        missing = [k for k in STRATEGIES if k != "best_of_all" and k not in others]
        if missing:
            raise ValueError(f"best_of_all needs all other strategies, missing {missing}")
        winner = min(others, key=lambda k: others[k]["remaining_cost"])
        results["best_of_all"] = dict(others[winner], picked=winner,
                                      replan_seconds=sum(v["replan_seconds"] for v in others.values()))

    # Reference only (not a strategy): the true best remaining route, when small enough to compute.
    optimal_total = None
    if len(to_visit) <= 12:
        optimal_total = driven_cost + route_cost(held_karp(new_matrix, current, to_visit, 0), new_matrix)

    return {"city": city, "optimal_total": optimal_total, "morning_route": morning_route, "morning_cost": route_cost(morning_route, morning_matrix),
            "morning_colony": morning_colony, "driven": driven, "driven_cost": driven_cost,
            "events": event_log, "jam_centre": jam_centre, "new_index": new_index, "results": results}
