"""
Ant Colony Optimization (Ant System with an elitist "best-so-far" deposit).

Plain-language version:
  - Many ants each build a complete delivery route.
  - At every step an ant picks the next stop at random, but NOT uniformly:
        chance(i -> j)  is proportional to  pheromone[i, j]^alpha * (1 / cost[i, j])^beta
    pheromone = "how often did good routes use this leg"   (learned memory)
    1 / cost  = "how close is j right now"                (greedy common sense)
  - After all ants finish: all pheromone evaporates a bit (factor rho),
    then every ant adds pheromone on the legs it used, more for shorter routes.
    The best route found so far gets an extra (elitist) deposit.
  - Repeat. Good legs get reinforced, bad legs fade away.

The pheromone matrix is kept after solve(), so it can be passed back in as
`initial_pheromone` when the city changes (the "warm start" used for dynamic re-planning).
"""

import numpy as np

from utils.metrics import default_to_visit, route_cost


class AntColony:
    def __init__(self, n_ants=20, n_iterations=100, alpha=1.0, beta=3.0, rho=0.3,
                 elitist_weight=2.0, seed=0):
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha                # importance of pheromone (learned memory)
        self.beta = beta                  # importance of closeness (greedy heuristic)
        self.rho = rho                    # evaporation rate, 0.3 = 30% fades each iteration
        self.elitist_weight = elitist_weight
        self.rng = np.random.default_rng(seed)

        # Filled in by solve(); used for plots and warm starts.
        self.pheromone = None
        self.best_cost_history = []       # best cost found so far, per iteration
        self.mean_cost_history = []       # average ant cost, per iteration
        self.pheromone_snapshots = {}     # iteration -> copy of pheromone matrix

    def solve(self, cost_matrix, start=0, to_visit=None, end=0,
              initial_pheromone=None, snapshot_iterations=()):
        if to_visit is None:
            to_visit = default_to_visit(cost_matrix, start, end)
        to_visit = list(to_visit)
        n = len(cost_matrix)

        # Heuristic "closeness" = 1 / cost. The small epsilon avoids dividing by zero.
        closeness = 1.0 / (cost_matrix + 1e-9)

        # Starting pheromone: either carried over (warm start) or uniform (cold start).
        # A standard choice for the uniform value is 1 / (n * rough_route_cost).
        rough_cost = cost_matrix[start].mean() * (len(to_visit) + 1)
        tau0 = 1.0 / (n * rough_cost)
        if initial_pheromone is not None:
            pheromone = initial_pheromone.copy()
        else:
            pheromone = np.full((n, n), tau0)

        best_route, best_cost = None, np.inf
        self.best_cost_history, self.mean_cost_history = [], []
        self.pheromone_snapshots = {}

        for iteration in range(self.n_iterations):
            routes = [self._build_route(pheromone, closeness, start, to_visit, end)
                      for _ in range(self.n_ants)]
            costs = [route_cost(r, cost_matrix) for r in routes]

            for r, c in zip(routes, costs):
                if c < best_cost:
                    best_route, best_cost = r, c

            # 1) Evaporation: forget a fraction of old information.
            pheromone *= (1.0 - self.rho)
            # 2) Deposit: each ant adds 1/cost on every leg it used (short route = more pheromone).
            for r, c in zip(routes, costs):
                self._deposit(pheromone, r, 1.0 / c)
            # 3) Elitist deposit: extra reinforcement for the best route found so far.
            self._deposit(pheromone, best_route, self.elitist_weight / best_cost)
            # Never let a leg drop to exactly zero, otherwise it can never be chosen again.
            np.maximum(pheromone, tau0 * 1e-3, out=pheromone)

            self.best_cost_history.append(best_cost)
            self.mean_cost_history.append(float(np.mean(costs)))
            if iteration in snapshot_iterations:
                self.pheromone_snapshots[iteration] = pheromone.copy()

        self.pheromone = pheromone
        return best_route

    def _build_route(self, pheromone, closeness, start, to_visit, end):
        route = [start]
        remaining = list(to_visit)
        current = start
        while remaining:
            candidates = np.array(remaining)
            attractiveness = (pheromone[current, candidates] ** self.alpha) * \
                             (closeness[current, candidates] ** self.beta)
            probabilities = attractiveness / attractiveness.sum()
            pick = self.rng.choice(len(candidates), p=probabilities)
            current = int(candidates[pick])
            route.append(current)
            remaining.remove(current)
        route.append(end)
        return route

    @staticmethod
    def _deposit(pheromone, route, amount):
        for k in range(len(route) - 1):
            i, j = route[k], route[k + 1]
            pheromone[i, j] += amount
            pheromone[j, i] += amount     # roads are two-way, keep the matrix symmetric


def aco_solve(cost_matrix, start=0, to_visit=None, end=0, seed=0, **params):
    """Convenience wrapper with the same signature as the baseline solvers."""
    return AntColony(seed=seed, **params).solve(cost_matrix, start, to_visit, end)
