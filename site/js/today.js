import { $, ago, clock, day, el, link, load, matches, number, problem } from "./common.js";

const STEP = 15;
let groups = [], show = "macon", limit = STEP;

function story(group) {
  const [lead, ...others] = group.stories;
  const seen = new Set([lead.source]);
  const also = others.filter((s) => !seen.has(s.source) && seen.add(s.source));
  const summary = lead.summary || (others.find((s) => s.summary) || {}).summary;
  return el("li", {},
    el("h3", {}, link(lead.link, lead.title)),
    summary && el("p", {}, summary),
    el("p", { class: "quiet" }, el("strong", {}, lead.source), `, ${ago(lead.published)}`,
      also.length > 0 && [". Also covered by ", ...also.flatMap((s, i) => [i ? ", " : "", link(s.link, s.source, { "aria-label": `${s.source}: ${s.title}` })])]));
}

function draw() {
  const query = $("news-search").value;
  const chosen = groups.filter((g) =>
    (show === "all" || (show === "macon" ? g.area === "macon" : g.stories.some((s) => s.crime))) &&
    g.stories.some((s) => matches(`${s.title} ${s.summary}`, query)));
  $("news").replaceChildren(...chosen.slice(0, limit).map(story));
  if (!chosen.length) $("news").append(el("li", {}, show === "all" ? "No headlines match. Try a different word." : "No headlines match. Try a different word, or All Central Georgia."));
  $("more").hidden = chosen.length <= limit;
}

function choose(name) {
  show = name;
  limit = STEP;
  document.querySelectorAll("[data-show]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.show === name));
  draw();
}
document.querySelectorAll("[data-show]").forEach((b) => b.addEventListener("click", () => choose(b.dataset.show)));
$("news-search").addEventListener("input", () => { limit = STEP; draw(); });
$("more").addEventListener("click", () => {
  const first = $("news").children.length;
  limit += STEP;
  draw();
  $("news").children[first]?.querySelector("a")?.focus();
});

load("news").then((data) => {
  groups = data.groups;
  $("news-updated").textContent = `Updated ${ago(data.updated)}`;
  choose(location.hash === "#crime" ? "crime" : "macon");
}).catch(() => problem($("news"), "Headlines"));

load("meetings").then(({ meetings }) => {
  const today = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const next = meetings.filter((m) => m.date >= today).pop();
  if (next) {
    $("next").hidden = false;
    $("next").append(el("h2", {}, "Next commission meeting"),
      el("p", {}, el("strong", {}, `${day(next.date, { weekday: "long", month: "long", day: "numeric" })}, ${clock(next.time)}`)),
      el("p", {}, link(`meetings.html#${next.date}`, "See what's on the agenda")));
  }
  const last = meetings.find((m) => m.date < today && m.summary && m.summary.from !== "agenda");
  if (last) $("latest").append(
    el("h3", {}, last.summary.headline), el("p", { class: "quiet" }, `${day(last.date)}. AI summary`),
    el("ul", { class: "points" }, last.summary.points.slice(0, 3).map((p) => el("li", {}, p))),
    el("p", {}, link(`meetings.html#${last.date}`, "Read about this meeting")));
}).catch(() => problem($("latest"), "Meetings"));

load("contracts").then(({ contracts }) => {
  const newest = contracts.filter((c) => c.status === "approved" && c.type === "company").slice(0, 4);
  $("newest").replaceChildren(...newest.map((c) => el("li", {},
    link(`contracts.html?q=${encodeURIComponent(c.vendor)}`, c.vendor), el("strong", {}, c.amount_label), el("span", { class: "quiet" }, c.purpose))));
}).catch(() => problem($("newest"), "Contracts"));

load("crashes-latest").then(({ year, crashes, killed }) => {
  $("crash-year").append(el("strong", { class: "figure" }, number(crashes)), ` reported in Bibb County in ${year}, with ${number(killed)} people killed.`);
}).catch(() => problem($("crash-year"), "Crash numbers"));
