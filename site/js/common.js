// Small helpers shared by every page. Outside text is only ever added as text, never as HTML.
export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (value === null || value === undefined || value === false) continue;
    if (name === "class") node.className = value;
    else if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}
export const $ = (id) => document.getElementById(id);
export const number = (n) => n.toLocaleString("en-US");
export const link = (href, text, props = {}) => el("a", { href: /^https?:\/\//.test(href) || !href.includes(":") ? href : "#", ...props }, text);

export async function load(name) {
  const response = await fetch(`data/${name}.json`, { cache: "no-cache" });
  if (!response.ok) throw new Error(`${name}: ${response.status}`);
  return response.json();
}
// Ask the outlets now; if that is slow or fails, use the headlines saved with the site.
export async function loadNews() {
  try {
    const response = await fetch("api/news", { signal: AbortSignal.timeout(9000) });
    if (response.ok) return await response.json();
  } catch { /* fall through to the saved copy */ }
  return load("news");
}
export function problem(place, what) {
  place.replaceChildren(el("p", { class: "empty" }, `${what} couldn't be loaded. Check your connection and reload the page.`));
}
export function day(iso, options = { month: "long", day: "numeric", year: "numeric" }) {
  return new Date(iso + "T12:00:00Z").toLocaleDateString("en-US", { ...options, timeZone: "UTC" });
}
export function clock(hhmm) {
  const [h, m] = hhmm.split(":").map(Number);
  return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
}
export function ago(iso) {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(iso)) / 60000));
  if (minutes < 60) return minutes < 2 ? "just now" : `${minutes} minutes ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return hours === 1 ? "1 hour ago" : `${hours} hours ago`;
  return new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "America/New_York" });
}
export const matches = (text, query) => query.toLowerCase().split(/\s+/).filter(Boolean).every((word) => text.toLowerCase().includes(word));

$("date").textContent = new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric", timeZone: "America/New_York" });

// Hand-written dates: stop announcing what is over, and mark deadlines that have passed.
const today = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
for (const notice of document.querySelectorAll("[data-until]")) notice.hidden = notice.dataset.until < today;
for (const row of document.querySelectorAll("[data-day]")) {
  if (row.dataset.day < today) { row.classList.add("past"); row.lastElementChild.append(" (passed)"); }
}
