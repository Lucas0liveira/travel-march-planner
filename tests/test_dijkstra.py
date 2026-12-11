import pytest

from app.dijkstra import shortest_path
from app.graph import Graph, Node


def make_graph():
    """Hand-made graph with known shortest paths.

        A --4-- B --1-- D
        |      /        |
        1    2          5
        |  /            |
        C ------8------ E      F (isolated)
    """
    g = Graph()
    for n in "ABCDEF":
        g.add_node(Node(n, n, 0.0, 0.0, "town"))
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 1)
    g.add_edge("C", "B", 2)
    g.add_edge("B", "D", 1)
    g.add_edge("D", "E", 5)
    g.add_edge("C", "E", 8)
    return g


def test_takes_detour_when_shorter():
    r = shortest_path(make_graph(), "A", "B")
    assert r.nodes == ["A", "C", "B"]
    assert r.km == 3


def test_longer_path():
    r = shortest_path(make_graph(), "A", "E")
    assert r.nodes == ["A", "C", "E"] or r.nodes == ["A", "C", "B", "D", "E"]
    assert r.km == 9


def test_unique_path_and_edges():
    r = shortest_path(make_graph(), "A", "D")
    assert r.nodes == ["A", "C", "B", "D"]
    assert r.km == 4
    assert [e.km for e in r.edges] == [1, 2, 1]


def test_same_node():
    r = shortest_path(make_graph(), "D", "D")
    assert r.nodes == ["D"] and r.km == 0 and r.edges == []


def test_unreachable_returns_none():
    assert shortest_path(make_graph(), "A", "F") is None


def test_unknown_node_raises():
    with pytest.raises(KeyError):
        shortest_path(make_graph(), "A", "Z")


def test_symmetric():
    g = make_graph()
    assert shortest_path(g, "E", "A").km == shortest_path(g, "A", "E").km
