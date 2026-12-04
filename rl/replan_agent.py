"""
Stage 6 (after mid-sem): an RL agent that decides WHEN to re-plan during an uncertain day.
Owner: Member C (RL), built on Member D's day simulator and Member B's ACO.

The idea in one sentence
------------------------
Every time something changes on the road, the agent chooses between
    "keep"     keep the current stop order, and
    "replan"   try every re-planning method and keep the fastest plan (best_of_all),
and it learns from practice days which choice saves more driving time in which situation.

Why only two choices?
  The best re-planning METHOD is already picked well by "try all, keep the best".
  What that method cannot know is whether a jam will last. The question we want the agent
  to learn is therefore "re-plan now, or wait?". Fewer choices also means fewer things to
  learn, which matters because each practice day takes seconds (ACO is slow in Python).

What the agent sees (the "state") - three simple, cheap facts, 27 situations in total:
  1. stops_left : few / some / many            (share of today's stops still to visit)
  2. promise    : none / small / big           (how much faster a QUICK re-plan with
                                                 nearest-neighbour + 2-opt would be under
                                                 the current traffic: <=0%, 0-2%, >2%)
  3. jam_age    : no jam / new jam / old jam   (age of the newest active jam, measured
                                                 as a share of the morning plan's length)
  The mid-sem Q-table needed one row per (position, set of visited stops): 22 million rows
  at 20 stops. This one has 27 rows at ANY number of stops, so a plain table is enough.

How it learns: tabular Q-learning (the same rule as rl/q_learning.py, Watkins 1989).
  reward = - minutes driven between this decision and the next one (or the end of the day),
           divided by the morning plan's length x 100 (so big and small cities count equally).
  Q(s,a) <- Q(s,a) + lr * (reward + max_a' Q(s',a') - Q(s,a))       (no discount: gamma = 1)
"""

import numpy as np

from baseline.two_opt import nearest_neighbor_2opt
from utils.metrics import route_cost

AGENT_ACTIONS = ["keep", "replan"]
TO_DAY_ACTION = {"keep": "keep", "replan": "best_of_all"}   # how the simulator calls them

STOPS_LEFT = ["few", "some", "many"]
PROMISE = ["none", "small", "big"]
JAM_AGE = ["no_jam", "new", "old"]
N_STATES = len(STOPS_LEFT) * len(PROMISE) * len(JAM_AGE)


def describe_state(s):
    """Turn a state number back into words, for printing the learned table."""
    stops, rest = divmod(s, len(PROMISE) * len(JAM_AGE))
    promise, age = divmod(rest, len(JAM_AGE))
    return STOPS_LEFT[stops], PROMISE[promise], JAM_AGE[age]


def state_of(day_state, new_jam_share=0.1, big_promise=0.02):
    """Compute the agent's state number (0..26) from what the van can see right now."""
    left_share = day_state.stops_left / max(day_state.n_stops_total, 1)
    stops = 0 if left_share <= 1 / 3 else (1 if left_share <= 2 / 3 else 2)

    plan, m = day_state.plan, day_state.cost_matrix
    keep_cost = route_cost(plan, m)
    if len(plan) > 3 and keep_cost > 0:
        quick = nearest_neighbor_2opt(m, plan[0], plan[1:-1], 0)
        gain = (keep_cost - route_cost(quick, m)) / keep_cost
    else:
        gain = 0.0
    promise = 0 if gain <= 1e-9 else (1 if gain <= big_promise else 2)

    if not day_state.active_jams:
        age = 0
    else:
        newest = min(a for _, a in day_state.active_jams)
        age = 1 if newest <= new_jam_share * day_state.extra["morning_cost"] else 2

    return (stops * len(PROMISE) + promise) * len(JAM_AGE) + age


class ReplanAgent:
    def __init__(self, learning_rate=0.1, seed=0):
        self.q = np.zeros((N_STATES, len(AGENT_ACTIONS)))
        self.visits = np.zeros((N_STATES, len(AGENT_ACTIONS)), dtype=int)
        self.learning_rate = learning_rate
        self.rng = np.random.default_rng(seed)

    def choose(self, state, epsilon=0.0, rng=None):
        rng = rng or self.rng
        if rng.random() < epsilon:
            return int(rng.integers(len(AGENT_ACTIONS)))
        row = self.q[state]
        best = np.flatnonzero(row == row.max())
        return int(rng.choice(best))          # break ties at random

    def learn(self, episode):
        """episode = list of (state, action, reward, next_state or None at the end of the day)."""
        for s, a, r, s_next in episode:
            target = r + (0.0 if s_next is None else self.q[s_next].max())
            self.q[s, a] += self.learning_rate * (target - self.q[s, a])
            self.visits[s, a] += 1

    def policy(self, epsilon=0.0, rng=None, record=None):
        """A policy function for DeliveryDay.run(). If record is a list, decisions are appended to it."""
        def act(day_state):
            s = state_of(day_state)
            a = self.choose(s, epsilon, rng)
            if record is not None:
                record.append((s, a, day_state.driven_so_far))
            return TO_DAY_ACTION[AGENT_ACTIONS[a]]
        return act


def episode_from_record(record, total_drive, morning_cost):
    """Turn the decisions of one day into Q-learning steps with rewards."""
    episode = []
    for k, (s, a, driven_at) in enumerate(record):
        if k + 1 < len(record):
            next_s, next_driven = record[k + 1][0], record[k + 1][2]
        else:
            next_s, next_driven = None, total_drive
        reward = -(next_driven - driven_at) / morning_cost * 100.0
        episode.append((s, a, reward, next_s))
    return episode


def load_learned_rule(table_csv):
    """
    The rule learned by replay practice (experiments/run_replan_rollout.py), as a policy for
    DeliveryDay.run(): re-plan (best_of_all) only in the situations where it helped on average.
    """
    import pandas as pd
    table = pd.read_csv(table_csv)
    replan_states = set(table.loc[table.learned_choice == "replan", "state"].astype(int))

    def act(day_state):
        return "best_of_all" if state_of(day_state) in replan_states else "keep"
    return act
