"""
Dynamic events: things that change the world while the van is already on the road.

We implement exactly two, which are the most common in real last-mile delivery:
  1. TrafficSpike : roads in one area suddenly become slower (accident, rain, rally).
  2. NewOrder     : a customer places a new order that must be added to today's round.

Each event changes the City object, and the City recomputes its cost matrix (Dijkstra),
so every algorithm immediately "sees" the new travel times.
"""

from dataclasses import dataclass


@dataclass
class TrafficSpike:
    centre_node: int          # graph node at the centre of the jam
    radius_km: float = 1.5
    factor: float = 3.0       # 3.0 = roads in the area become 3x slower

    def apply(self, city):
        affected = city.apply_traffic_spike(self.centre_node, self.radius_km, self.factor)
        return f"Traffic spike x{self.factor} around node {self.centre_node} ({affected} roads slowed)"


@dataclass
class NewOrder:
    node: int                 # graph node of the new customer

    def apply(self, city):
        index = city.add_stop(self.node)
        return f"New order at node {self.node} (location index {index})"
