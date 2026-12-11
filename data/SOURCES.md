# Data sources

## Natural Earth (public domain)

The following files are derived from Natural Earth 1:10m vector data,
version 5.x, downloaded from the `nvkelso/natural-earth-vector` repository
(the GeoJSON mirror of https://www.naturalearthdata.com/):

| File | Natural Earth layer |
|------|---------------------|
| `coastline.geojson` | `ne_10m_coastline` |
| `rivers.geojson` | `ne_10m_rivers_lake_centerlines` |
| `populated_places.geojson` | `ne_10m_populated_places_simple` |

**Licence:** Natural Earth data is in the public domain. "No permission is
needed to use Natural Earth. Crediting the authors is unnecessary." See
https://www.naturalearthdata.com/about/terms-of-use/ . Credit is given here
anyway: *Made with Natural Earth.*

**Processing:** features were clipped to the bounding box
longitude -25..45, latitude 27..72 (Europe and the Mediterranean). Lines
leaving the box are cut at the last vertex inside it. Coordinates were
rounded to 3 decimal places and only a few attributes were kept
(`featurecla`; `name` for rivers; `name`, `adm0name`, `pop_max` for places).

## Historical roads (`roads.json`)

Hand-written for this project. Each road carries its own `source` line
pointing to the ancient itinerary, atlas or reference work it was taken from.
Routes are heavily simplified to a few waypoints and town positions are
approximate (modern town centres). Treat it as demonstration data.
