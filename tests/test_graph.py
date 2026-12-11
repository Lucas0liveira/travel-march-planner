import pytest

from app.geo import great_circle_km
from app.graph import build_graph, load_graph, load_roads

SMALL = {
    "towns": [
        {"id": "a", "name": "A", "lat": 0.0, "lon": 0.0},
        {"id": "b", "name": "B", "lat": 0.0, "lon": 1.0},
        {"id": "c", "name": "C", "lat": 1.0, "lon": 1.0},
    ],
    "junctions": [{"id": "j", "name": "J", "lat": 0.5, "lon": 0.5}],
    "roads": [
        {"id": "r1", "name": "Road 1", "waypoints": ["a", "b", "c"]},
        {"id": "r2", "name": "Road 2", "waypoints": ["a", "j", "c"]},
    ],
}


def test_great_circle_one_degree_of_equator():
    # 1 degree of longitude on the equator is about 111.2 km
    assert great_circle_km(0, 0, 0, 1) == pytest.approx(111.195, abs=0.01)


def test_great_circle_known_distance_rome_paris():
    # Rome-Paris is about 1106 km as the crow flies
    assert great_circle_km(41.893, 12.483, 48.853, 2.349) == pytest.approx(1106, abs=5)


def test_build_small_graph_nodes_and_edges():
    g = build_graph(SMALL)
    assert set(g.nodes) == {"a", "b", "c", "j"}
    assert g.nodes["j"].kind == "junction"
    assert g.nodes["a"].kind == "town"
    assert g.edge_count() == 4
    ab = [e for e in g.adj["a"] if e.to == "b"][0]
    assert ab.km == pytest.approx(111.195, abs=0.01)
    assert ab.road_id == "r1"
    # edges are undirected
    assert any(e.to == "a" for e in g.adj["b"])


def test_unknown_waypoint_is_rejected():
    bad = {"towns": SMALL["towns"], "roads": [{"id": "x", "name": "X", "waypoints": ["a", "zzz"]}]}
    with pytest.raises(KeyError):
        build_graph(bad)


def test_duplicate_node_is_rejected():
    bad = {"towns": SMALL["towns"] + [SMALL["towns"][0]], "roads": []}
    with pytest.raises(ValueError):
        build_graph(bad)


def test_real_data_loads():
    data = load_roads()
    g = load_graph()
    assert len(data["roads"]) >= 45
    assert len(data["towns"]) >= 75
    for road in data["roads"]:
        assert road["note"] and road["source"]
    assert g.edge_count() > len(data["roads"])
