"""
Shared helpers used by every algorithm.

A "route" is a list of location indices into the cost matrix, e.g. [0, 3, 1, 2, 0]
means: depot -> stop 3 -> stop 1 -> stop 2 -> depot.
"""


def route_cost(route, cost_matrix):
    """Total travel time (minutes) of a route: sum of the matrix entries of consecutive pairs."""
    return float(sum(cost_matrix[route[k], route[k + 1]] for k in range(len(route) - 1)))


def is_valid_route(route, start, to_visit, end):
    """True if the route starts at start, ends at end and visits every stop in to_visit exactly once."""
    if route[0] != start or route[-1] != end:
        return False
    middle = route[1:-1]
    return sorted(middle) == sorted(to_visit)


def default_to_visit(cost_matrix, start, end):
    """If the caller does not say which stops to visit, visit every location except start and end."""
    n = len(cost_matrix)
    return [i for i in range(n) if i != start and i != end]
