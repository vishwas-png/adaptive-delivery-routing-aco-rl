"""
Tabular Q-learning for choosing the order of delivery stops.

Reinforcement-learning view of our problem:
  - Agent       : the delivery driver deciding "which stop next?"
  - State       : (where am I now, which stops are already done)
                  "done" is stored as a bitmask: bit k = 1 means stop k is delivered.
  - Action      : the next stop to drive to (only undelivered stops are allowed)
  - Reward      : minus the travel time of that leg (so maximising reward = minimising time).
                  On the last delivery the reward also includes the drive back to the depot.
  - Episode     : one full delivery round, depot -> all stops -> depot.
  - Q[s, a]     : "how good (total future reward) is it to go to stop a when in state s"

Update rule after each step (the core of Q-learning):
    Q[s, a] <- Q[s, a] + lr * ( r + gamma * max_a' Q[s', a'] - Q[s, a] )

This is TABULAR: we keep one number per (state, action). The number of states is
(stops + 1) * 2^stops, which explodes quickly, so this only works for small problems
(about 10 stops). Scaling up (DQN) is planned for after mid-sem.
"""

import numpy as np

from utils.metrics import default_to_visit


def state_space_size(n_stops):
    """Number of (position, visited-set) states. Used to show why tabular RL does not scale."""
    return (n_stops + 1) * (2 ** n_stops)


class QLearningRouter:
    def __init__(self, n_episodes=20000, learning_rate=0.5, gamma=1.0,
                 epsilon_start=1.0, epsilon_end=0.01, seed=0):
        self.n_episodes = n_episodes
        # 0.5 (not the textbook 0.1): our city is deterministic, so big steps are safe and
        # 0.1 was measured to be too slow to converge (see docs/ERRORS_AND_PROBLEMS.md).
        # 0.5 (not the textbook 0.1): our city is deterministic, so big steps are safe;
        # 0.1 was measured to be far too slow (see docs/ERRORS_AND_PROBLEMS.md).
        self.learning_rate = learning_rate
        self.gamma = gamma                  # 1.0: every leg counts equally, episodes always end
        self.epsilon_start = epsilon_start  # 1.0 = fully random at the start (pure exploration)
        self.epsilon_end = epsilon_end      # 0.01 = almost always greedy at the end
        self.rng = np.random.default_rng(seed)

        self.q_table = None
        self.episode_costs = []             # travel time of each training episode (exploring)
        self.greedy_costs = []              # (episode, cost of the current greedy route)

    def train(self, cost_matrix, start=0, to_visit=None, end=0, eval_every=200):
        if to_visit is None:
            to_visit = default_to_visit(cost_matrix, start, end)
        self.cost_matrix = cost_matrix
        self.start, self.end = start, end
        self.stops = list(to_visit)
        m = len(self.stops)
        if m > 14:
            raise ValueError(f"{m} stops is too many for a Q-table ({state_space_size(m):,} states)")

        # Positions: 0 = start, 1..m = stops. Q has shape [position, visited_mask, action].
        self.position_nodes = [start] + self.stops
        # Rewards are scaled by the average leg cost so Q-values stay around -1..-m
        # (keeps the learning rate meaningful across differently sized cities).
        self.scale = float(np.mean(cost_matrix[cost_matrix > 0]))
        self.q_table = np.zeros((m + 1, 2 ** m, m))
        full_mask = (1 << m) - 1
        self.episode_costs, self.greedy_costs = [], []

        # Epsilon decays exponentially from epsilon_start to epsilon_end over training.
        decay = (self.epsilon_end / self.epsilon_start) ** (1.0 / max(1, self.n_episodes - 1))
        epsilon = self.epsilon_start

        for episode in range(self.n_episodes):
            position, mask, total_cost = 0, 0, 0.0
            while mask != full_mask:
                allowed = [a for a in range(m) if not (mask >> a) & 1]

                # Epsilon-greedy: explore with probability epsilon, otherwise exploit.
                if self.rng.random() < epsilon:
                    action = int(self.rng.choice(allowed))
                else:
                    action = self._best_action(position, mask, allowed)

                leg = self._leg_cost(position, action + 1)
                next_position, next_mask = action + 1, mask | (1 << action)
                done = next_mask == full_mask
                if done:
                    leg += cost_matrix[self.stops[action], end]   # drive back to the depot
                reward = -leg / self.scale

                # Target = reward now + (discounted) best value from the next state.
                if done:
                    target = reward
                else:
                    next_allowed = [a for a in range(m) if not (next_mask >> a) & 1]
                    target = reward + self.gamma * max(self.q_table[next_position, next_mask, a]
                                                       for a in next_allowed)
                old = self.q_table[position, mask, action]
                self.q_table[position, mask, action] = old + self.learning_rate * (target - old)

                total_cost += leg
                position, mask = next_position, next_mask

            self.episode_costs.append(total_cost)
            epsilon = max(self.epsilon_end, epsilon * decay)
            if episode % eval_every == 0 or episode == self.n_episodes - 1:
                from utils.metrics import route_cost
                self.greedy_costs.append((episode, route_cost(self.greedy_route(), cost_matrix)))
        return self.greedy_route()

    def greedy_route(self):
        """Follow the learned Q-table with no exploration: always take the highest Q-value."""
        m = len(self.stops)
        position, mask = 0, 0
        route = [self.start]
        while mask != (1 << m) - 1:
            allowed = [a for a in range(m) if not (mask >> a) & 1]
            action = self._best_action(position, mask, allowed)
            route.append(self.stops[action])
            position, mask = action + 1, mask | (1 << action)
        route.append(self.end)
        return route

    def _best_action(self, position, mask, allowed):
        values = self.q_table[position, mask, allowed]
        best = np.flatnonzero(values == values.max())
        return int(allowed[int(self.rng.choice(best))])  # random tie-break

    def _leg_cost(self, from_position, to_position):
        return self.cost_matrix[self.position_nodes[from_position], self.position_nodes[to_position]]


def q_learning_solve(cost_matrix, start=0, to_visit=None, end=0, seed=0, **params):
    return QLearningRouter(seed=seed, **params).train(cost_matrix, start, to_visit, end)
