"""FastAPI app: the /route endpoint plus static files for the map page."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from app.dijkstra import shortest_path
from app.graph import DATA_DIR, load_graph

WEB_DIR = DATA_DIR.parent / "web"

# Rough walking assumptions: 5 km/h on the road, about 30 km per day of travel.
WALK_KMH = 5.0
WALK_KM_PER_DAY = 30.0

app = FastAPI(title="Historical Travel & March Planner")
graph = load_graph()


@app.get("/route")
def route(from_: str = Query(..., alias="from"), to: str = Query(...)):
    for n in (from_, to):
        if n not in graph.nodes:
            raise HTTPException(status_code=404, detail=f"unknown town id: {n}")
    result = shortest_path(graph, from_, to)
    if result is None:
        raise HTTPException(status_code=404, detail=f"no road connects {from_} and {to}")

    path = []
    for i, nid in enumerate(result.nodes):
        n = graph.nodes[nid]
        step = {"id": n.id, "name": n.name, "kind": n.kind, "lat": n.lat, "lon": n.lon}
        if i > 0:
            e = result.edges[i - 1]
            step["via_road"] = e.road_name
            step["leg_km"] = round(e.km, 1)
        path.append(step)

    km = result.km
    return {
        "from": from_,
        "to": to,
        "path": path,
        "distance_km": round(km, 1),
        "walking_time": {
            "hours": round(km / WALK_KMH, 1),
            "days": round(km / WALK_KM_PER_DAY, 1),
            "assumptions": f"{WALK_KMH:g} km/h, {WALK_KM_PER_DAY:g} km per day",
        },
    }


app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
