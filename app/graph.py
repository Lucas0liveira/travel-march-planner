"""Build a road graph from data/roads.json.

Nodes are towns and junctions (mountain passes, forks). Each pair of
consecutive waypoints on a road becomes an undirected edge whose weight is the
great-circle length between them in kilometres.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from app.geo import great_circle_km

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ROADS_FILE = DATA_DIR / "roads.json"


@dataclass
class Node:
    id: str
    name: str
    lat: float
    lon: float
    kind: str  # "town" or "junction"


@dataclass
class Edge:
    to: str
    km: float
    road_id: str
    road_name: str


@dataclass
class Graph:
    nodes: dict[str, Node] = field(default_factory=dict)
    adj: dict[str, list[Edge]] = field(default_factory=dict)

    def add_node(self, node: Node) -> None:
        if node.id in self.nodes:
            raise ValueError(f"duplicate node id: {node.id}")
        self.nodes[node.id] = node
        self.adj[node.id] = []

    def add_edge(self, a: str, b: str, km: float, road_id: str = "", road_name: str = "") -> None:
        """Add an undirected edge. Unknown node ids raise KeyError."""
        for n in (a, b):
            if n not in self.nodes:
                raise KeyError(f"unknown node id: {n}")
        if a == b:
            return
        self.adj[a].append(Edge(b, km, road_id, road_name))
        self.adj[b].append(Edge(a, km, road_id, road_name))

    def edge_count(self) -> int:
        return sum(len(v) for v in self.adj.values()) // 2


def build_graph(data: dict) -> Graph:
    """Build a Graph from the parsed contents of roads.json."""
    g = Graph()
    for t in data.get("towns", []):
        g.add_node(Node(t["id"], t["name"], t["lat"], t["lon"], "town"))
    for j in data.get("junctions", []):
        g.add_node(Node(j["id"], j["name"], j["lat"], j["lon"], "junction"))
    for road in data.get("roads", []):
        wps = road["waypoints"]
        if len(wps) < 2:
            raise ValueError(f"road {road['id']} needs at least two waypoints")
        for a, b in zip(wps, wps[1:]):
            na, nb = g.nodes[a], g.nodes[b]
            km = great_circle_km(na.lat, na.lon, nb.lat, nb.lon)
            g.add_edge(a, b, km, road["id"], road["name"])
    return g


def load_roads(path: Path = ROADS_FILE) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_graph(path: Path = ROADS_FILE) -> Graph:
    return build_graph(load_roads(path))
