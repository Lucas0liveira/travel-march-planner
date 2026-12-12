# Historical Travel & March Planner

A route planner for travelers and armies across history: given a start, a
destination, an era and a way of travelling, find the route and how long it
would take, taking into account transport modes, seasons and supply.

This repository is the **starter**: real European geography, a hand-written
file of historical roads, a road graph, a plain Python Dijkstra, and a map page
where you click two towns and see the shortest route between them.

## Run it

Requirements: Python 3.10+ and `make`.

```sh
make install   # pip install -r requirements.txt (FastAPI, uvicorn, pytest, httpx)
make run       # serves the map at http://127.0.0.1:8000
make test      # runs the test suite
```

If your Python command is not `python` (for example `python3` or `py`), pass
it to make: `make test PYTHON=python3`.

Everything works offline: all data files are committed in `data/`.

## What works now

- **Geography** (`data/`): Natural Earth 1:10m coastline, rivers and populated
  places, clipped to Europe and the Mediterranean (public domain; see
  [`data/SOURCES.md`](data/SOURCES.md)). Populated places are not used by the
  page yet.
- **Historical roads** (`data/roads.json`): 50 hand-written Roman roads and
  medieval routes (Via Appia, Via Egnatia, Via Francigena, Camino Francés, Via
  Regia, Hellweg…) between 95 towns and 5 junctions (mountain passes). Each road
  has a short note and a source line. Routes are simplified to a few
  waypoints; it is demonstration data.
- **Graph builder** (`app/graph.py`): towns and junctions become nodes;
  each pair of consecutive waypoints on a road becomes an undirected edge
  weighted by its great-circle length in km.
- **Routing** (`app/dijkstra.py`): a plain Python Dijkstra.
- **API** (`app/main.py`): `GET /route?from=<town id>&to=<town id>` returns
  the path (each step with the road used and the leg length), the total
  distance, and a rough walking time (5 km/h, 30 km per day). Unknown towns
  and unconnected towns return 404.
- **Map page** (`web/`): plain JavaScript on a canvas, equirectangular
  projection (standard parallel 45°N), drag to pan, scroll to zoom. Shows
  coast, rivers, roads and towns. Click a town, then another: the route is
  drawn in red and listed in the side panel.
- **Tests** (`tests/`): graph building, Dijkstra on a hand-made graph with
  known answers, and the API on real towns.

Known limits: sea crossings are not modelled, so Britain is a separate network
from the continent (London → Rome returns "no road"), and the Bosporus is
treated as part of the road from Constantinople to Nicomedia.

## Project layout

```
core/    the future C routing core (empty for now)
app/     Python: graph builder, Dijkstra, FastAPI app
web/     the map page (HTML + plain JavaScript)
data/    Natural Earth extracts and roads.json
tests/   pytest tests
```

## Roadmap

1. **Routing core in C**: move graph storage and shortest-path search into
   `core/`, called from Python.
2. **Contraction hierarchies**: preprocessing for fast queries on large
   road networks.
3. **Map page**: better rendering, labels, road and town details on hover.
4. **Transport modes**: foot, horse, cart, river boat, sea ship, each with its
   own speeds and allowed edges (including sea crossings).
5. **Eras**: roads and towns valid only for given date ranges; route as of a
   chosen year.
6. **Time and seasons**: snow on passes, flooded rivers, sailing seasons.
7. **Itineraries**: multi-stop journeys with daily stages and stopping
   places.
8. **Fastest / cheapest / safest**: alternative cost functions and routes.
9. **Armies and supply**: marching speed by army size, foraging, supply
   lines and depots.
10. **Isochrone maps**: how far you can get in N days from a town.

## Licence

MIT, see [LICENSE](LICENSE). Natural Earth data is public domain.
