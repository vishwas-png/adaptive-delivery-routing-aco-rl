"""
A full delivery DAY with an unknown future (added after mid-sem, Stage 7 / Stage 6 groundwork).

Why this file exists
--------------------
In runner.py there is ONE moment where things change, and after that the traffic stays
fixed. So at re-plan time the van already knows exactly how long every plan will take,
and "try every strategy, keep the fastest" (best_of_all) is always the best choice.
There is nothing left for a learning agent (RL) to learn.

Real days are not like that. Here:
  * several jams appear at random times during the day,
  * every jam CLEARS after a random time that the van does NOT know in advance,
  * several new orders arrive at random times.

Now re-planning is a bet. If the van re-orders its stops to avoid a jam and the jam clears
five minutes later, the new order may be worse than the old one. Whether to re-plan, and how,
is a real decision with an uncertain result, which is exactly what RL is designed for.

How one day works
-----------------
  1. Build the city and make the morning plan with ACO (same for every policy).
  2. Draw the day's events from the seed (same events for every policy, so the comparison is fair).
  3. The van drives stop by stop. Each time it reaches a stop, it notices every event that has
     happened since its last stop (a jam started, a jam cleared, a new order arrived).
  4. New orders are always slotted into the current plan at the cheapest place (a new
     customer can never be ignored).
  5. If anything changed, the POLICY chooses one action:
        keep      keep the current stop order
        nn_2opt   re-order the remaining stops with nearest-neighbour + 2-opt
        aco_warm  re-order with ACO (30 iterations), starting from ACO's memory (pheromone)
        aco_cold  re-order with ACO (30 iterations), starting from scratch
  6. The van always takes the fastest roads for its next leg under the CURRENT traffic
     (like Google Maps). Policies only decide the ORDER of the stops.
  7. Score = total minutes spent driving (waiting at the depot for a late order is not counted).

Simplifications (stated honestly)
---------------------------------
  * Events are noticed only when the van is at a stop.
  * A leg's travel time uses the traffic at the moment the van starts that leg.
  * One van, no capacity limits, no time windows.
"""

import copy
import time
from dataclasses import dataclass, field

import numpy as np

from aco.ant_colony import AntColony
from baseline.two_opt import nearest_neighbor_2opt
from environment.city import City
from simulation.runner import cheapest_insertion, warm_start_pheromone
from utils.metrics import is_valid_route, route_cost

ACTIONS = ["keep", "nn_2opt", "aco_warm", "aco_cold"]


@dataclass
class Jam:
    start: float          # minute of the day the jam starts
    duration: float       # how long it lasts (the van does NOT know this)
    centre: int           # graph node at the centre
    radius: float         # km
    factor: float         # 3.0 = roads in the area become 3x slower


@dataclass
class Order:
    arrival: float        # minute of the day the order comes in
    node: int             # graph node of the new customer


@dataclass
class DayState:
    """What a policy is allowed to see when it makes a decision (no peeking at the future)."""
    time: float                       # current minute of the day
    position: int                     # current location index (0 = depot)
    plan: list                        # current plan: position ... -> depot
    cost_matrix: np.ndarray           # travel times under the CURRENT traffic
    active_jams: list                 # list of (Jam, minutes since it started); durations hidden
    changes: list                     # what was noticed at this stop, e.g. ["jam_start", "order"]
    n_stops_total: int                # stops in today's round (morning stops + orders so far)
    driven_so_far: float              # minutes driven so far
    extra: dict = field(default_factory=dict)   # room for later (e.g. RL features)

    @property
    def stops_left(self):
        return len(self.plan) - 2     # plan = [position, ..., depot]


class DeliveryDay:
    """One random day. Build it once, then run() it with as many policies as you like."""

    def __init__(self, seed, n_stops=15, grid_size=8, n_jams=(1, 3), n_orders=(1, 3),
                 jam_factors=(2.0, 3.0, 5.0), jam_radii=(0.5, 1.0, 1.5),
                 jam_duration=(0.1, 0.6), event_window=(0.05, 0.6),
                 replan_iterations=30, reset_strength=0.5):
        self.seed = seed
        self.n_stops = n_stops
        self.replan_iterations = replan_iterations
        self.reset_strength = reset_strength

        self.base_city = City(n_stops=n_stops, grid_size=grid_size, seed=seed)
        colony = AntColony(n_iterations=100, seed=seed)
        self.morning_route = colony.solve(self.base_city.cost_matrix)
        self.morning_pheromone = colony.pheromone
        self.morning_cost = route_cost(self.morning_route, self.base_city.cost_matrix)

        # Draw the day's events. Times are fractions of the morning plan's length, so the
        # events land inside the working day whatever the city size.
        rng = np.random.default_rng(seed + 7000)
        day = self.morning_cost
        # Jams sit on roads the morning plan uses (otherwise most jams would not matter),
        # and not at a customer's door (a jam at the door cannot be avoided by anyone).
        on_route = set()
        for a, b in zip(self.morning_route[:-1], self.morning_route[1:]):
            on_route.update(self.base_city.paths[a][b])
        on_route = sorted(on_route - set(self.base_city.locations))
        self.jams = [Jam(start=float(rng.uniform(*event_window)) * day,
                         duration=float(rng.uniform(*jam_duration)) * day,
                         centre=int(rng.choice(on_route)),
                         radius=float(rng.choice(jam_radii)),
                         factor=float(rng.choice(jam_factors)))
                     for _ in range(int(rng.integers(n_jams[0], n_jams[1] + 1)))]
        free = [v for v in self.base_city.graph.nodes if v not in self.base_city.locations]
        nodes = rng.choice(free, size=int(rng.integers(n_orders[0], n_orders[1] + 1)), replace=False)
        self.orders = [Order(arrival=float(rng.uniform(*event_window)) * day, node=int(v)) for v in nodes]

    # ------------------------------------------------------------------ actions
    def _replan(self, action, state, pheromone, decision_no):
        """Return (new_plan, new_pheromone) for one action. Does not change the city."""
        m, pos, plan = state.cost_matrix, state.position, state.plan
        to_visit = plan[1:-1]
        if action == "keep" or len(to_visit) < 2:
            return plan, pheromone
        if action == "nn_2opt":
            return nearest_neighbor_2opt(m, pos, to_visit, 0), pheromone
        colony = AntColony(n_iterations=self.replan_iterations, seed=self.seed * 1000 + decision_no)
        if action == "aco_warm":
            start = warm_start_pheromone(pheromone, len(m), self.reset_strength)
            new_plan = colony.solve(m, pos, to_visit, 0, initial_pheromone=start)
        elif action == "aco_cold":
            new_plan = colony.solve(m, pos, to_visit, 0)
        else:
            raise ValueError(f"unknown action {action}")
        return new_plan, colony.pheromone      # ACO's memory is updated by every ACO run

    # --------------------------------------------------------------------- run
    def run(self, policy, trace=None):
        """
        Drive the whole day with `policy`, a function DayState -> action name
        (one of ACTIONS, or "best_of_all": try every action and keep the fastest plan
        under the current traffic). Returns a dict with the results.

        trace: optional list. If given, every leg driven and every decision is appended to it
        (roads, times, the plan at that moment) for the animation in visualize_day.py.
        Recording changes nothing in the simulation.
        """
        city = copy.deepcopy(self.base_city)
        pheromone = self.morning_pheromone
        plan = list(self.morning_route)
        position, clock, driven = 0, 0.0, 0.0

        # One time-ordered list of everything that will happen today.
        timeline = [(j.start, "jam_start", j) for j in self.jams] + \
                   [(j.start + j.duration, "jam_end", j) for j in self.jams] + \
                   [(o.arrival, "order", o) for o in self.orders]
        timeline.sort(key=lambda e: e[0])
        active = []                                   # jams currently on the roads
        decisions, replan_seconds, log = 0, 0.0, []

        while True:
            # 1) Notice everything that happened since the last stop.
            changes = []
            while timeline and timeline[0][0] <= clock:
                _, kind, obj = timeline.pop(0)
                if kind == "jam_start":
                    city.apply_traffic_spike(obj.centre, obj.radius, obj.factor)
                    active.append(obj)
                elif kind == "jam_end":
                    city.apply_traffic_spike(obj.centre, obj.radius, 1.0 / obj.factor)
                    active.remove(obj)
                else:
                    index = city.add_stop(obj.node)
                    plan = cheapest_insertion(plan, index, city.cost_matrix)
                changes.append(kind)

            # 2) If anything changed, let the policy decide.
            if changes:
                state = DayState(time=clock, position=position, plan=list(plan),
                                 cost_matrix=city.cost_matrix.copy(),
                                 active_jams=[(j, clock - j.start) for j in active],
                                 changes=changes, n_stops_total=len(city.locations) - 1,
                                 driven_so_far=driven,
                                 extra={"morning_cost": self.morning_cost})
                action = policy(state)
                t0 = time.perf_counter()
                if action == "best_of_all":
                    options = {a: self._replan(a, state, pheromone, decisions) for a in ACTIONS}
                    chosen = min(options, key=lambda a: route_cost(options[a][0], state.cost_matrix))
                    plan, pheromone = options[chosen]
                    action = f"best_of_all:{chosen}"
                else:
                    plan, pheromone = self._replan(action, state, pheromone, decisions)
                replan_seconds += time.perf_counter() - t0
                decisions += 1
                log.append({"time": clock, "changes": changes, "action": action,
                            "stops_left": len(plan) - 2})
                if trace is not None:
                    trace.append({"kind": "decision", "time": clock, "changes": list(changes),
                                  "action": action, "driven": driven,
                                  "plan_nodes": [city.locations[i] for i in plan]})
                assert is_valid_route(plan, position, plan[1:-1], 0)
                assert sorted(plan[1:-1]) == sorted(state.plan[1:-1]), "a stop was lost"

            # 3) Back at the depot with nothing left to deliver?
            if position == 0 and len(plan) <= 2 and clock > 0:
                if not any(kind == "order" for _, kind, _ in timeline):
                    break                              # day over
                clock = timeline[0][0]                 # wait at the depot (not counted)
                plan = [0, 0]
                continue

            # 4) Drive one leg on the fastest roads under the current traffic.
            nxt = plan[1]
            leg = float(city.cost_matrix[position, nxt])
            if trace is not None:
                road = city.paths[position][nxt]
                ahead = [v for a, b in zip(plan[:-1], plan[1:]) for v in city.paths[a][b]]
                trace.append({"kind": "leg", "t0": clock, "t1": clock + leg, "driven0": driven,
                              "road": list(road),
                              "seg": [city.edge_minutes(u, v) for u, v in zip(road[:-1], road[1:])],
                              "to_node": city.locations[nxt], "plan_road": ahead,
                              "plan_nodes": [city.locations[i] for i in plan]})
            clock += leg
            driven += leg
            position = nxt
            plan = plan[1:]
            if len(plan) == 1:                         # just arrived at the depot
                plan = [0, 0]

        return {"total_drive_min": driven, "finish_time": clock, "decisions": decisions,
                "replan_seconds": replan_seconds, "log": log,
                "n_jams": len(self.jams), "n_orders": len(self.orders)}


# ------------------------------------------------------------- simple policies
def fixed_policy(action):
    """Always answer with the same action whenever something changes."""
    return lambda state: action


BASELINE_POLICIES = {
    "never_replan": fixed_policy("keep"),
    "always_nn_2opt": fixed_policy("nn_2opt"),
    "always_aco_warm": fixed_policy("aco_warm"),
    "always_aco_cold": fixed_policy("aco_cold"),
    "best_of_all": fixed_policy("best_of_all"),
}
