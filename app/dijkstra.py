"""Plain Dijkstra shortest path over app.graph.Graph."""
from __future__ import annotations

import heapq
from dataclasses import dataclass

from app.graph import Edge, Graph


@dataclass
class PathResult:
    nodes: list[str]   # node ids from source to target
    edges: list[Edge]  # edge taken into each node after the first
    km: float


def shortest_path(g: Graph, source: str, target: str) -> PathResult | None:
    """Return the shortest path from source to target, or None if unreachable.

    Raises KeyError if either node is not in the graph.
    """
    for n in (source, target):
        if n not in g.nodes:
            raise KeyError(f"unknown node id: {n}")

    dist: dict[str, float] = {source: 0.0}
    prev: dict[str, tuple[str, Edge]] = {}
    done: set[str] = set()
    heap: list[tuple[float, str]] = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        if u == target:
            break
        for e in g.adj[u]:
            nd = d + e.km
            if nd < dist.get(e.to, float("inf")):
                dist[e.to] = nd
                prev[e.to] = (u, e)
                heapq.heappush(heap, (nd, e.to))

    if target not in done:
        return None

    nodes, edges = [target], []
    while nodes[-1] != source:
        p, e = prev[nodes[-1]]
        edges.append(e)
        nodes.append(p)
    nodes.reverse()
    edges.reverse()
    return PathResult(nodes, edges, dist[target])
