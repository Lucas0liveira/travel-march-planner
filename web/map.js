// Map page: equirectangular projection on a canvas, pan/zoom, click two towns to route.
"use strict";

// Equirectangular projection with standard parallel 45°N: x = lon * cos(45°), y = -lat.
const K = Math.cos(45 * Math.PI / 180);
const project = (lon, lat) => [lon * K, -lat];

const canvas = document.getElementById("map");
const ctx = canvas.getContext("2d");
const info = document.getElementById("info");

// View transform: screen = world * scale + offset
const view = { scale: 16, ox: 0, oy: 0 };
const layers = { coast: null, rivers: null, roads: null };
let towns = [];       // {id, name, historical, x, y, kind}
let selected = [];    // up to two town ids
let route = null;     // API response

function linesToPath(geojson) {
  const p = new Path2D();
  for (const f of geojson.features) {
    const g = f.geometry;
    const lines = g.type === "LineString" ? [g.coordinates] : g.coordinates;
    for (const line of lines) {
      line.forEach(([lon, lat], i) => {
        const [x, y] = project(lon, lat);
        i === 0 ? p.moveTo(x, y) : p.lineTo(x, y);
      });
    }
  }
  return p;
}

function roadsToPath(data, byId) {
  const p = new Path2D();
  for (const r of data.roads) {
    r.waypoints.forEach((id, i) => {
      const n = byId[id];
      i === 0 ? p.moveTo(n.x, n.y) : p.lineTo(n.x, n.y);
    });
  }
  return p;
}

function resize() {
  canvas.width = canvas.clientWidth * devicePixelRatio;
  canvas.height = canvas.clientHeight * devicePixelRatio;
  draw();
}

function toScreen(x, y) {
  return [x * view.scale + view.ox, y * view.scale + view.oy];
}

function strokeWorld(path, color, px) {
  ctx.setTransform(view.scale * devicePixelRatio, 0, 0, view.scale * devicePixelRatio,
                   view.ox * devicePixelRatio, view.oy * devicePixelRatio);
  ctx.strokeStyle = color;
  ctx.lineWidth = px / view.scale;
  ctx.stroke(path);
}

function draw() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (layers.rivers) strokeWorld(layers.rivers, "#9cc3e6", 1);
  if (layers.coast) strokeWorld(layers.coast, "#555", 1);
  if (layers.roads) strokeWorld(layers.roads, "#b5651d", 1.5);

  if (route) {
    const p = new Path2D();
    route.path.forEach((s, i) => {
      const [x, y] = project(s.lon, s.lat);
      i === 0 ? p.moveTo(x, y) : p.lineTo(x, y);
    });
    strokeWorld(p, "#d00", 4);
  }

  ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
  ctx.font = "11px sans-serif";
  for (const t of towns) {
    const [sx, sy] = toScreen(t.x, t.y);
    const isSel = selected.includes(t.id);
    ctx.fillStyle = isSel ? "#d00" : (t.kind === "junction" ? "#888" : "#222");
    ctx.beginPath();
    ctx.arc(sx, sy, isSel ? 5 : (t.kind === "junction" ? 2 : 3), 0, 2 * Math.PI);
    ctx.fill();
    if (t.kind === "town" && (view.scale > 18 || isSel)) {
      ctx.fillText(t.name, sx + 5, sy - 4);
    }
  }
}

function townAt(sx, sy) {
  let best = null, bestD = 10;
  for (const t of towns) {
    if (t.kind !== "town") continue;
    const [x, y] = toScreen(t.x, t.y);
    const d = Math.hypot(x - sx, y - sy);
    if (d < bestD) { best = t; bestD = d; }
  }
  return best;
}

async function onTownClick(t) {
  if (selected.length >= 2) { selected = []; route = null; }
  selected.push(t.id);
  if (selected.length === 1) {
    info.innerHTML = `<p>Start: <b>${t.name}</b> (${t.historical}). Now click a destination.</p>`;
  } else {
    const res = await fetch(`/route?from=${selected[0]}&to=${selected[1]}`);
    const body = await res.json();
    if (!res.ok) {
      route = null;
      info.innerHTML = `<p>${body.detail}</p>`;
    } else {
      route = body;
      showRoute(body);
    }
  }
  draw();
}

function showRoute(r) {
  const steps = r.path.map(s =>
    `<li>${s.name}${s.via_road ? ` <span class="muted">via ${s.via_road}, ${s.leg_km} km</span>` : ""}</li>`
  ).join("");
  info.innerHTML = `
    <p><b>${r.path[0].name} → ${r.path[r.path.length - 1].name}</b></p>
    <p>Distance: ${r.distance_km} km<br>
       Walking: ~${r.walking_time.hours} h on the road, ~${r.walking_time.days} days
       <span class="muted">(${r.walking_time.assumptions})</span></p>
    <ol>${steps}</ol>
    <p class="muted">Click another town to start a new route.</p>`;
}

// Pan / zoom / click
let drag = null;
canvas.addEventListener("mousedown", e => {
  drag = { x: e.clientX, y: e.clientY, ox: view.ox, oy: view.oy, moved: false };
  canvas.style.cursor = "grabbing";
});
window.addEventListener("mousemove", e => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
  view.ox = drag.ox + dx;
  view.oy = drag.oy + dy;
  draw();
});
window.addEventListener("mouseup", e => {
  if (!drag) return;
  const wasClick = !drag.moved && e.target === canvas;
  drag = null;
  canvas.style.cursor = "grab";
  if (wasClick) {
    const t = townAt(e.offsetX, e.offsetY);
    if (t) onTownClick(t);
  }
});
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  const f = e.deltaY < 0 ? 1.2 : 1 / 1.2;
  const ns = Math.min(400, Math.max(3, view.scale * f));
  const k = ns / view.scale;
  view.ox = e.offsetX - (e.offsetX - view.ox) * k;
  view.oy = e.offsetY - (e.offsetY - view.oy) * k;
  view.scale = ns;
  draw();
}, { passive: false });
window.addEventListener("resize", resize);

async function init() {
  const [coast, rivers, roads] = await Promise.all(
    ["coastline.geojson", "rivers.geojson", "roads.json"].map(f => fetch(`/data/${f}`).then(r => r.json()))
  );
  const byId = {};
  for (const t of roads.towns) byId[t.id] = { ...t, kind: "town" };
  for (const j of roads.junctions) byId[j.id] = { ...j, historical: j.name, kind: "junction" };
  for (const n of Object.values(byId)) [n.x, n.y] = project(n.lon, n.lat);
  towns = Object.values(byId);
  layers.coast = linesToPath(coast);
  layers.rivers = linesToPath(rivers);
  layers.roads = roadsToPath(roads, byId);

  // Centre the view on Europe (about 10°E, 47°N)
  const [cx, cy] = project(10, 47);
  view.ox = canvas.clientWidth / 2 - cx * view.scale;
  view.oy = canvas.clientHeight / 2 - cy * view.scale;
  resize();
}

init();
