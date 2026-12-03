"""
Synthetic city used by every algorithm in the project.

The city is a road network (a graph):
  - nodes  = road intersections
  - edges  = road segments, each with a length (km) and a traffic factor
             (1.0 = free flow, 3.0 = three times slower than free flow)

A delivery problem on this city = one depot + a list of delivery stops.
All algorithms (NN, 2-opt, ACO, Q-learning) work on a small "cost matrix"
between those locations, which we build here with Dijkstra.

Everything is SIMULATED and SEEDED, so every run is reproducible.
"""

import math

import networkx as nx
import numpy as np

# Free-flow speed used to convert km into minutes (city driving).
SPEED_KMPH = 30.0


class City:
    def __init__(self, n_stops=10, grid_size=8, seed=0, remove_fraction=0.15):
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.graph = self._build_road_network(grid_size, remove_fraction)

        # Pick the depot near the centre of the city, stops elsewhere at random.
        all_nodes = list(self.graph.nodes)
        centre = (grid_size - 1) / 2
        self.depot = min(all_nodes, key=lambda v: self._dist_to_point(v, centre, centre))
        candidates = [v for v in all_nodes if v != self.depot]
        chosen = self.rng.choice(len(candidates), size=n_stops, replace=False)
        self.stops = [candidates[i] for i in chosen]

        self.refresh()

    # ------------------------------------------------------------------ build
    def _build_road_network(self, grid_size, remove_fraction):
        grid = nx.grid_2d_graph(grid_size, grid_size)
        graph = nx.Graph()

        # Jitter intersection positions so the city does not look like perfect squares.
        for (i, j) in grid.nodes:
            node_id = i * grid_size + j
            x = i + self.rng.uniform(-0.25, 0.25)
            y = j + self.rng.uniform(-0.25, 0.25)
            graph.add_node(node_id, pos=(x, y))

        for (a, b) in grid.edges:
            u = a[0] * grid_size + a[1]
            v = b[0] * grid_size + b[1]
            graph.add_edge(u, v)

        # Remove some roads (one-off closures, rivers, parks) but keep the city connected.
        edges = list(graph.edges)
        self.rng.shuffle(edges)
        to_remove = int(remove_fraction * len(edges))
        removed = 0
        for (u, v) in edges:
            if removed >= to_remove:
                break
            graph.remove_edge(u, v)
            if nx.is_connected(graph):
                removed += 1
            else:
                graph.add_edge(u, v)

        # Road attributes: length from positions, mild everyday traffic variation.
        for (u, v) in graph.edges:
            (x1, y1), (x2, y2) = graph.nodes[u]["pos"], graph.nodes[v]["pos"]
            graph.edges[u, v]["length"] = math.hypot(x1 - x2, y1 - y2)
            graph.edges[u, v]["traffic"] = float(self.rng.uniform(1.0, 1.3))
        return graph

    def _dist_to_point(self, node, x, y):
        px, py = self.graph.nodes[node]["pos"]
        return math.hypot(px - x, py - y)

    # --------------------------------------------------------------- queries
    @property
    def locations(self):
        """Graph nodes of the problem. Index 0 is always the depot."""
        return [self.depot] + self.stops

    def edge_minutes(self, u, v):
        """Travel time of one road segment under current traffic."""
        edge = self.graph.edges[u, v]
        return edge["length"] * edge["traffic"] / SPEED_KMPH * 60.0

    def path_minutes(self, path):
        """Travel time of a road-level path (list of graph nodes) under current traffic."""
        return sum(self.edge_minutes(path[k], path[k + 1]) for k in range(len(path) - 1))

    def refresh(self):
        """
        Recompute the cost matrix between all locations using Dijkstra.
        Must be called again whenever traffic or the set of stops changes.

        cost_matrix[i][j] = fastest travel time (minutes) from location i to j
        paths[i][j]       = the actual roads (graph nodes) of that fastest path
        """
        weight = lambda u, v, data: data["length"] * data["traffic"] / SPEED_KMPH * 60.0
        locs = self.locations
        n = len(locs)
        self.cost_matrix = np.zeros((n, n))
        self.paths = [[None] * n for _ in range(n)]
        for i, source in enumerate(locs):
            lengths, paths = nx.single_source_dijkstra(self.graph, source, weight=weight)
            for j, target in enumerate(locs):
                self.cost_matrix[i, j] = lengths[target]
                self.paths[i][j] = paths[target]
        return self.cost_matrix

    # ---------------------------------------------------------------- events
    def apply_traffic_spike(self, centre_node, radius_km, factor):
        """Multiply traffic on every road whose midpoint is within radius of centre_node."""
        cx, cy = self.graph.nodes[centre_node]["pos"]
        affected = 0
        for (u, v) in self.graph.edges:
            (x1, y1), (x2, y2) = self.graph.nodes[u]["pos"], self.graph.nodes[v]["pos"]
            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            if math.hypot(mid_x - cx, mid_y - cy) <= radius_km:
                self.graph.edges[u, v]["traffic"] *= factor
                affected += 1
        self.refresh()
        return affected

    def add_stop(self, node):
        """A new delivery request appears. Returns its index in the cost matrix."""
        if node in self.locations:
            raise ValueError(f"node {node} is already a location")
        self.stops.append(node)
        self.refresh()
        return len(self.locations) - 1
