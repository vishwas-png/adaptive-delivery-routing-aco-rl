"""
Sanity tests: they check that every algorithm produces valid routes and that the
numbers make sense against a brute-force answer. Run with:  python -m pytest -q
"""

import itertools

import numpy as np

from aco.ant_colony import AntColony
from baseline.exact import held_karp
from baseline.nearest_neighbor import nearest_neighbor
from baseline.two_opt import two_opt
from environment.city import City
from rl.q_learning import QLearningRouter
from simulation.runner import STRATEGIES, run_scenario
from utils.metrics import is_valid_route, route_cost


def brute_force_cost(matrix):
    n = len(matrix)
    return min(route_cost([0, *p, 0], matrix) for p in itertools.permutations(range(1, n)))


def test_route_cost_simple():
    m = np.array([[0, 1, 2], [1, 0, 3], [2, 3, 0]], dtype=float)
    assert route_cost([0, 1, 2, 0], m) == 1 + 3 + 2


def test_city_is_reproducible_and_symmetric():
    a, b = City(n_stops=6, seed=3), City(n_stops=6, seed=3)
    assert a.stops == b.stops
    assert np.allclose(a.cost_matrix, b.cost_matrix)
    assert np.allclose(a.cost_matrix, a.cost_matrix.T)


def test_all_solvers_return_valid_routes():
    m = City(n_stops=7, seed=1).cost_matrix
    stops = list(range(1, 8))
    routes = [nearest_neighbor(m), two_opt(nearest_neighbor(m), m), AntColony(n_iterations=20).solve(m),
              QLearningRouter(n_episodes=2000).train(m)]
    for r in routes:
        assert is_valid_route(r, 0, stops, 0)


def test_held_karp_matches_brute_force():
    for seed in range(3):
        m = City(n_stops=6, seed=seed).cost_matrix
        assert abs(route_cost(held_karp(m), m) - brute_force_cost(m)) < 1e-9


def test_two_opt_never_worse_than_input():
    for seed in range(5):
        m = City(n_stops=12, seed=seed).cost_matrix
        nn = nearest_neighbor(m)
        assert route_cost(two_opt(nn, m), m) <= route_cost(nn, m) + 1e-9


def test_aco_not_worse_than_nearest_neighbor():
    for seed in range(3):
        m = City(n_stops=10, seed=seed).cost_matrix
        assert route_cost(AntColony(seed=seed).solve(m), m) <= route_cost(nearest_neighbor(m), m) + 1e-9


def test_q_learning_finds_optimum_on_5_stops():
    m = City(n_stops=5, seed=0).cost_matrix
    learned = route_cost(QLearningRouter(n_episodes=3000, seed=0).train(m), m)
    assert abs(learned - brute_force_cost(m)) < 1e-9


def test_dynamic_runner_all_strategies_valid_and_adapting_helps():
    s = run_scenario(seed=0)
    assert set(s["results"]) == set(STRATEGIES)   # the runner asserts plan validity internally
    no_replan = s["results"]["no_replan"]["total_cost"]
    assert s["results"]["nn_2opt"]["total_cost"] <= no_replan + 1e-9
    assert s["optimal_total"] <= min(r["total_cost"] for r in s["results"].values()) + 1e-9


def test_best_of_all_matches_the_best_strategy():
    s = run_scenario(seed=1)
    others = [r["total_cost"] for k, r in s["results"].items() if k != "best_of_all"]
    assert abs(s["results"]["best_of_all"]["total_cost"] - min(others)) < 1e-9


def test_delivery_day_runs_every_policy_and_is_repeatable():
    from simulation.day import BASELINE_POLICIES, DeliveryDay
    day = DeliveryDay(seed=3, n_stops=8, n_jams=(2, 2), n_orders=(2, 2))
    results = {name: day.run(p) for name, p in BASELINE_POLICIES.items()}
    for r in results.values():
        assert r["total_drive_min"] > 0 and r["decisions"] >= 1   # the van is checked internally
    # Same day, same policy -> same answer (needed for a fair comparison).
    again = day.run(BASELINE_POLICIES["always_aco_warm"])
    assert again["total_drive_min"] == results["always_aco_warm"]["total_drive_min"]


def test_replan_agent_states_and_rewards_add_up():
    import numpy as np
    from rl.replan_agent import N_STATES, ReplanAgent, episode_from_record
    from simulation.day import DeliveryDay
    day = DeliveryDay(seed=5, n_stops=8, n_jams=(2, 2), n_orders=(1, 1))
    agent, record = ReplanAgent(), []
    result = day.run(agent.policy(epsilon=1.0, rng=np.random.default_rng(0), record=record))
    assert record and all(0 <= s < N_STATES for s, _, _ in record)
    episode = episode_from_record(record, result["total_drive_min"], day.morning_cost)
    # The rewards add up to all driving after the first decision (as % of the morning plan).
    expected = -(result["total_drive_min"] - record[0][2]) / day.morning_cost * 100
    assert abs(sum(r for _, _, r, _ in episode) - expected) < 1e-9
    agent.learn(episode)
    assert agent.visits.sum() == len(episode)


def test_stats_helpers_on_known_examples():
    import numpy as np
    from utils.stats import holm, paired_compare
    # Holm by hand: sorted p = 0.01, 0.02, 0.04 -> x3, x2, x1 = 0.03, 0.04, 0.04 (kept non-decreasing)
    assert np.allclose(holm([0.04, 0.01, 0.02]), [0.04, 0.03, 0.04])
    # Tiny rounding differences count as ties; A faster on 2 cities, slower on 1.
    r = paired_compare([10, 10 + 1e-12, 8, 7, 9], [10, 10, 10, 9, 8])
    assert (r["a_better"], r["tie"], r["a_worse"]) == (2, 2, 1)
    assert abs(r["mean_saved"] - (0 + 0 + 2 + 2 - 1) / 5) < 1e-9
    assert r["ci_low"] <= r["mean_saved"] <= r["ci_high"]
    # All ties -> nothing to test -> p = 1.
    assert paired_compare([1, 2, 3], [1, 2, 3])["p"] == 1.0
