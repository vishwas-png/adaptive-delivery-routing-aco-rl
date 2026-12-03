"""
2-opt local search: repeatedly take a route, pick two legs, and "uncross" them by
reversing the segment in between. Keep the change if the route gets cheaper.
Stops when no single 2-opt move improves the route (a local optimum).

The first and last positions (start and end) are never moved.
Assumes a symmetric cost matrix (i->j costs the same as j->i), which is true in our city.
"""

from utils.metrics import route_cost


def two_opt(route, cost_matrix):
    best = list(route)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                a, b = best[i - 1], best[i]      # leg a -> b
                c, d = best[j], best[j + 1]      # leg c -> d
                # After reversing best[i..j] the legs become a -> c and b -> d.
                change = (cost_matrix[a, c] + cost_matrix[b, d]) - (cost_matrix[a, b] + cost_matrix[c, d])
                if change < -1e-9:
                    best[i:j + 1] = reversed(best[i:j + 1])
                    improved = True
    return best


def nearest_neighbor_2opt(cost_matrix, start=0, to_visit=None, end=0):
    from baseline.nearest_neighbor import nearest_neighbor
    return two_opt(nearest_neighbor(cost_matrix, start, to_visit, end), cost_matrix)


if __name__ == "__main__":
    import numpy as np
    m = np.array([[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]], dtype=float)
    crossed = [0, 2, 1, 3, 0]
    fixed = two_opt(crossed, m)
    print("crossed", crossed, route_cost(crossed, m), "-> 2-opt", fixed, route_cost(fixed, m))
