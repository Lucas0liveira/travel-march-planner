from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_route_rome_to_brindisi():
    r = client.get("/route", params={"from": "rome", "to": "brindisi"})
    assert r.status_code == 200
    body = r.json()
    ids = [p["id"] for p in body["path"]]
    assert ids[0] == "rome" and ids[-1] == "brindisi"
    # Rome-Brindisi is ~460 km as the crow flies; by road it must be longer, but not absurdly
    assert 460 < body["distance_km"] < 650
    assert body["walking_time"]["days"] > 10
    assert all("via_road" in p for p in body["path"][1:])
    legs = sum(p["leg_km"] for p in body["path"][1:])
    assert abs(legs - body["distance_km"]) < 1


def test_route_paris_to_santiago_crosses_the_pyrenees():
    r = client.get("/route", params={"from": "paris", "to": "santiago"})
    assert r.status_code == 200
    roads = {p.get("via_road") for p in r.json()["path"]}
    assert "Camino Francés" in roads


def test_unknown_town_is_404():
    r = client.get("/route", params={"from": "rome", "to": "atlantis"})
    assert r.status_code == 404


def test_disconnected_towns_is_404():
    # Britain is not connected to the continent: sea crossings are not modelled yet
    r = client.get("/route", params={"from": "london", "to": "rome"})
    assert r.status_code == 404
    assert "no road" in r.json()["detail"]


def test_missing_parameter_is_422():
    assert client.get("/route", params={"from": "rome"}).status_code == 422


def test_static_data_is_served():
    assert client.get("/data/roads.json").status_code == 200
