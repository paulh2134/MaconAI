import { $, clock, day, el, link, load, matches, problem } from "./common.js";

const KINDS = [["contract", "Contracts and spending"], ["budget", "Budget and taxes"], ["grant", "Grants"], ["license", "Business licenses"], ["appointment", "Appointments"], ["other", "Other business"]];
let meetings = [];

function lists(items) {
  return KINDS.flatMap(([kind, title]) => {
    const some = items.filter((i) => i.kind === kind);
    return some.length ? [el("h3", {}, title), el("ul", {}, some.map((i) => el("li", {}, i.text)))] : [];
  });
}

function meeting(m, query) {
  const found = query ? m.items.filter((i) => matches(i.text, query)) : m.items;
  const inSummary = query && m.summary && matches([m.summary.headline, ...m.summary.points].join(" "), query);
  if (query && !found.length && !inSummary) return null;
  const special = /special/i.test(m.name) ? "Special called meeting" : "Regular meeting";
  return el("article", { class: "meeting", id: m.date },
    el("time", { datetime: m.date }, `${day(m.date)}, ${clock(m.time)}`), " ",
    m.upcoming && el("span", { class: "tag upcoming" }, "Upcoming"),
    el("h2", {}, m.summary ? m.summary.headline : `${special}: ${m.items.length} items`),
    m.summary && (!query || inSummary) && [el("ul", { class: "points" }, m.summary.points.map((p) => el("li", {}, p))),
      el("p", { class: "quiet" }, "AI summary of the official ", m.upcoming ? "agenda. Nothing here has been voted on yet."
        : m.summary.from === "agenda" ? "agenda, written before the meeting. It doesn't show how the votes went." : "minutes. Check the record before relying on it.")],
    el("p", {}, link(m.agenda_url, "Official agenda packet"), m.minutes_url && [" and ", link(m.minutes_url, "minutes"), el("span", { class: "quiet" }, " (inside the next meeting's packet)")]),
    !m.upcoming && !m.has_minutes && el("p", { class: "quiet" }, "Minutes for this meeting aren't available as readable text, so this shows what was on the agenda, not how the votes went."),
    found.length > 0 && el("details", { open: Boolean(query) },
      el("summary", {}, query ? `${found.length} matching agenda ${found.length === 1 ? "item" : "items"}` : `All ${found.length} agenda items`), lists(found)));
}

function draw() {
  const query = $("q").value.trim();
  const shown = meetings.map((m) => meeting(m, query)).filter(Boolean);
  $("count").textContent = query ? `${shown.length} ${shown.length === 1 ? "meeting mentions" : "meetings mention"} “${query}”` : "";
  $("meetings").replaceChildren(...(shown.length ? shown : [el("p", { class: "empty" }, "No agenda items match. Try fewer or different words.")]));
}

$("q").addEventListener("input", draw);
load("meetings").then((data) => {
  meetings = data.meetings;
  draw();
  if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
}).catch(() => problem($("meetings"), "Meetings"));
