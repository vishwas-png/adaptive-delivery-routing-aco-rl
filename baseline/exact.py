"""
Exact optimum by dynamic programming (Held-Karp algorithm).
Only feasible for small problems (roughly <= 12 stops): time grows as n^2 * 2^n.
We use it purely as a REFERENCE to measure how far each heuristic is from the true best route
("optimality gap"). It is not part of the proposed system.
"""

from utils.metrics import default_to_visit


def held_karp(cost_matrix, start=0, to_visit=None, end=0):
    if to_visit is None:
        to_visit = default_to_visit(cost_matrix, start, end)
    stops = list(to_visit)
    m = len(stops)
    if m == 0:
        return [start, end]

    # best[(mask, k)] = (cost, previous_k): cheapest way to start at `start`,
    # visit exactly the stops in `mask`, and currently stand at stops[k].
    best = {}
    for k in range(m):
        best[(1 << k, k)] = (cost_matrix[start, stops[k]], -1)

    for mask in range(1, 1 << m):
        for k in range(m):
            if not (mask >> k) & 1 or (mask, k) not in best:
                continue
            cost_here = best[(mask, k)][0]
            for nxt in range(m):
                if (mask >> nxt) & 1:
                    continue
                new_mask = mask | (1 << nxt)
                new_cost = cost_here + cost_matrix[stops[k], stops[nxt]]
                if (new_mask, nxt) not in best or new_cost < best[(new_mask, nxt)][0]:
                    best[(new_mask, nxt)] = (new_cost, k)

    full = (1 << m) - 1
    last = min(range(m), key=lambda k: best[(full, k)][0] + cost_matrix[stops[k], end])

    # Walk backwards through the stored "previous" pointers to rebuild the route.
    order = []
    mask, k = full, last
    while k != -1:
        order.append(stops[k])
        prev = best[(mask, k)][1]
        mask ^= (1 << k)
        k = prev
    return [start] + order[::-1] + [end]
