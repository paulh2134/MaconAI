import { $, day, el, load, number, problem } from "./common.js";

const [DAY, HOUR, LAT, LNG, SEVERITY, MANNER, ROAD, CROSS, KILLED] = [0, 1, 2, 3, 4, 5, 6, 7, 8];
const LEVEL = { all: -1, injury: 1, serious: 3, fatal: 4 };
const HARM = { "-1": "Injuries unknown", 0: "No injuries", 1: "Possible injury", 2: "Minor injury", 3: "Serious injury", 4: "Fatal" };
const CELL = 54, CLOSEST = 18;
let data, shown = [], map, layer;

const toDay = (iso) => Math.round((Date.parse(iso) - Date.parse(data.start)) / 864e5);
const toIso = (n) => new Date(Date.parse(data.start) + n * 864e5).toISOString().slice(0, 10);

function setPeriod(value) {
  if (value === "custom") return;
  $("from").value = value === "all" ? data.first.slice(0, 4) + "-01-01" : `${value}-01-01`;
  $("to").value = value === "all" ? data.last : `${value}-12-31`;
}

function update() {
  let from = $("from").value || "2021-01-01", to = $("to").value || data.last;
  if (from > to) [from, to] = [to, from];
  const a = toDay(from), b = toDay(to), least = LEVEL[$("severity").value];
  shown = data.rows.filter((r) => r[DAY] >= a && r[DAY] <= b && (least < 0 || r[SEVERITY] >= least));
  const days = b - a + 1, rate = shown.length / days;
  $("n-all").textContent = number(shown.length);
  $("n-label").textContent = shown.length === 1 ? "crash" : "crashes";
  $("n-dead").textContent = number(shown.reduce((sum, r) => sum + r[KILLED], 0));
  $("n-day").textContent = (rate >= 1 ? rate : rate * 30.4).toFixed(1);
  $("n-rate").textContent = rate >= 1 ? "a day on average" : "a month on average";
  chart(from, to);
  places();
  dots();
}

function chart(from, to) {
  const months = (to.slice(0, 4) - from.slice(0, 4)) * 12 + (to.slice(5, 7) - from.slice(5, 7)) + 1;
  const size = months > 24 ? 4 : 7, counts = new Map();
  for (let y = +from.slice(0, 4), m = +from.slice(5, 7); ;) {
    const key = size === 4 ? String(y) : `${y}-${String(m).padStart(2, "0")}`;
    if (key > to.slice(0, size)) break;
    counts.set(key, 0);
    if (size === 4 || ++m > 12) { y++; m = 1; }
  }
  const cache = {};
  for (const r of shown) { const k = (cache[r[DAY]] ??= toIso(r[DAY]).slice(0, size)); counts.set(k, counts.get(k) + 1); }
  const most = Math.max(1, ...counts.values()), many = counts.size > 12;
  const name = (k) => (size === 4 ? k : day(k + "-15", { month: "long", year: "numeric" }));
  const short = (k, i) => (size === 4 ? k : many && i % 3 ? "" : day(k + "-15", { month: "short" }) + (many ? ` ’${k.slice(2, 4)}` : ""));
  $("chart-title").textContent = `Crashes by ${size === 4 ? "year" : "month"}`;
  $("chart").replaceChildren(
    el("div", { class: `plot${many ? " many" : ""}`, role: "group", "aria-labelledby": "chart-title" }, [...counts].map(([k, n]) =>
      el("div", { class: "col", tabindex: 0, role: "img", "aria-label": `${name(k)}: ${number(n)} crashes`, title: name(k) }, el("b", {}, number(n)), el("i", { style: `height:${(n / most) * 88}%` })))),
    el("div", { class: "axis", "aria-hidden": "true" }, [...counts.keys()].map((k, i) => el("span", {}, short(k, i)))));
  $("chart-table").tBodies[0].replaceChildren(...[...counts].map(([k, n]) => el("tr", {}, el("td", {}, name(k)), el("td", { class: "num" }, number(n)))));
}

function places() {
  const counts = new Map();
  for (const r of shown) { const name = data.crosses[r[CROSS]]; if (name.includes(" and ")) counts.set(name, (counts.get(name) || 0) + 1); }
  const top = [...counts].sort((x, y) => y[1] - x[1]).slice(0, 8);
  $("places").replaceChildren(...(top.length ? top.map(([name, n]) => el("li", {}, name, el("strong", {}, number(n)))) : [el("li", {}, "No crashes match these filters.")]));
}

function popup(rows) {
  const recent = [...rows].sort((a, b) => b[DAY] - a[DAY] || b[HOUR] - a[HOUR]).slice(0, 6);
  const hour = (h) => (h < 0 ? "" : `, around ${h % 12 || 12} ${h < 12 ? "AM" : "PM"}`);
  return el("div", {}, el("strong", {}, data.crosses[rows[0][CROSS]] || data.roads[rows[0][ROAD]]),
    el("ul", { class: "popup" }, recent.map((r) => el("li", {}, day(toIso(r[DAY]), { month: "short", day: "numeric", year: "numeric" }) + hour(r[HOUR]), el("br"),
      `${HARM[r[SEVERITY]]}. ${{ "(None)": "Type not recorded" }[data.manners[r[MANNER]]] || data.manners[r[MANNER]]}`))),
    rows.length > recent.length && el("p", { class: "quiet" }, `${number(rows.length)} crashes here in this period; showing the latest ${recent.length}.`));
}

function dots() {
  if (!map) return;
  layer.clearLayers();
  const zoom = map.getZoom(), view = map.getBounds().pad(0.15), cells = new Map();
  const [s, n, w, e] = [view.getSouth() * 1e5, view.getNorth() * 1e5, view.getWest() * 1e5, view.getEast() * 1e5];
  for (const r of shown) {
    if (r[LAT] === null || r[LAT] < s || r[LAT] > n || r[LNG] < w || r[LNG] > e) continue;
    const p = map.project([r[LAT] / 1e5, r[LNG] / 1e5], zoom), key = `${Math.floor(p.x / CELL)},${Math.floor(p.y / CELL)}`;
    const cell = cells.get(key) || cells.set(key, { x: 0, y: 0, rows: [] }).get(key);
    cell.x += p.x; cell.y += p.y; cell.rows.push(r);
  }
  const most = Math.max(1, ...[...cells.values()].map((c) => c.rows.length));
  for (const { x, y, rows } of cells.values()) {
    const size = Math.round(22 + 26 * Math.sqrt(rows.length / most)), at = map.unproject([x / rows.length, y / rows.length], zoom);
    const label = `${number(rows.length)} ${rows.length === 1 ? "crash" : "crashes"}`;
    const marker = L.marker(at, { icon: L.divIcon({ className: "cell", iconSize: [size, size], html: number(rows.length) }), title: label, alt: label });
    marker.on("click", () => {
      if (rows.length === 1 || zoom >= CLOSEST) L.popup({ maxHeight: 240, maxWidth: Math.min(300, map.getSize().x - 90) }).setLatLng(at).setContent(popup(rows)).openOn(map);
      else map.setView(at, Math.min(zoom + 2, CLOSEST));
    });
    layer.addLayer(marker);
  }
}

function startMap() {
  if (!window.L) { $("map").replaceChildren(el("p", {}, "The map couldn't be loaded. The numbers on this page still work.")); return; }
  map = L.map("map", { minZoom: 10, maxZoom: CLOSEST, scrollWheelZoom: false, zoomControl: false }).setView([32.8407, -83.6624], innerWidth < 600 ? 11 : 12);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(map);
  L.control.zoom({ position: "bottomleft" }).addTo(map);
  layer = L.layerGroup().addTo(map);
  map.on("moveend", dots);
}

load("crashes").then((loaded) => {
  data = loaded;
  startMap();
  setPeriod($("period").value === "custom" ? "2025" : $("period").value);
  update();
  $("period").addEventListener("input", () => { setPeriod($("period").value); update(); });
  for (const id of ["from", "to"]) $(id).addEventListener("change", () => { $("period").value = "custom"; update(); });
  $("severity").addEventListener("input", update);
}).catch(() => problem($("map"), "Crash records"));
