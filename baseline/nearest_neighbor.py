"""
Nearest-Neighbour heuristic: from where you are, always go to the closest unvisited stop.
Fast and simple, but greedy: it never looks ahead, so it often leaves an expensive last leg.
"""

from utils.metrics import default_to_visit


def nearest_neighbor(cost_matrix, start=0, to_visit=None, end=0):
    if to_visit is None:
        to_visit = default_to_visit(cost_matrix, start, end)

    route = [start]
    remaining = set(to_visit)
    current = start
    while remaining:
        # min over remaining stops; ties broken by the smaller index so results are deterministic
        next_stop = min(remaining, key=lambda s: (cost_matrix[current, s], s))
        route.append(next_stop)
        remaining.remove(next_stop)
        current = next_stop
    route.append(end)
    return route
