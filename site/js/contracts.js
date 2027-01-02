import { $, day, el, link, load, number, problem } from "./common.js";
import { finds, highlight, suggest } from "./search.js";

const STATUS = { approved: "Approved", unconfirmed: "Not confirmed", upcoming: "Upcoming vote" };
let contracts = [];

// Everything a search looks through: names, purpose, official wording, amount, and month and year of the vote.
const searchable = (c) => `${c.vendor} ${c.purpose ?? ""} ${c.wording} ${c.amount_label} ${day(c.date, { month: "long", year: "numeric" })}`;
const marked = (text, query) => highlight(text, query).map(([part, hit]) => (hit ? el("mark", {}, part) : part));
const everything = () => { $("type").value = ""; $("status").value = ""; };
const searchFor = (query) => { $("q").value = query; draw(); };

function row(c, query) {
  // Open the official wording when that is the only place the match appears.
  const buried = query && !finds(`${c.vendor} ${c.purpose ?? ""}`, query) && finds(c.wording, query);
  return el("tr", {},
    el("td", {}, el("button", { class: "link", title: `Show everything for ${c.vendor}`, onclick: () => { everything(); searchFor(c.vendor); scrollTo({ top: 0 }); } }, marked(c.vendor, query))),
    el("td", {}, c.purpose ? marked(c.purpose, query) : el("span", { class: "quiet" }, "Change to an earlier agreement or order; see the wording"),
      el("details", buried ? { open: "" } : {}, el("summary", {}, "Official wording"), el("p", { class: "quiet" }, marked(c.wording, query)))),
    el("td", { class: "num" }, c.amount_label === "not stated in agenda" ? el("span", { class: "quiet" }, "Not stated") : c.amount_label.replace(/^up/, "Up")),
    el("td", {}, el("span", { class: `tag ${c.status}` }, STATUS[c.status]),
      el("p", { class: "quiet" }, day(c.date, { month: "short", day: "numeric", year: "numeric" })),
      el("p", { class: "quiet" }, link(c.agenda_url, "Agenda"), c.minutes_url && [", ", link(c.minutes_url, "minutes")])));
}

function draw() {
  const query = $("q").value.trim(), type = $("type").value, status = $("status").value, sort = $("sort").value;
  const found = contracts.filter((c) => finds(searchable(c), query));
  const shown = found.filter((c) => (!type || c.type === type) && (!status || c.status === status));
  if (sort === "amount") shown.sort((a, b) => (b.amount ?? -1) - (a.amount ?? -1));
  if (sort === "vendor") shown.sort((a, b) => a.key.localeCompare(b.key) || b.date.localeCompare(a.date));
  const names = new Set(shown.map((c) => c.key)).size;
  const who = type === "company" ? (names === 1 ? "company" : "companies") : names === 1 ? "recipient" : "recipients";
  $("count").textContent = `${number(shown.length)} ${shown.length === 1 ? "item" : "items"} with ${number(names)} ${who}`;
  const hidden = query ? found.length - shown.length : 0, better = query && !found.length ? suggest(query, contracts.map(searchable)) : null;
  $("more").hidden = !hidden && !better;
  $("more").replaceChildren(...(hidden ? [`Your filters are hiding ${number(hidden)} more. `, el("button", { class: "link", onclick: () => { everything(); draw(); } }, "Show all results")]
    : better ? ["Did you mean ", el("button", { class: "link", onclick: () => searchFor(better) }, better), "?"] : []));
  const nothing = found.length ? "Nothing matches with these filters." : "Nothing matches. Try a shorter or more general word.";
  $("rows").replaceChildren(...(shown.length ? shown.map((c) => row(c, query)) : [el("tr", {}, el("td", { colspan: 4 }, nothing))]));
  history.replaceState(null, "", query ? `?q=${encodeURIComponent(query)}` : location.pathname);
}

$("finder").addEventListener("submit", (event) => { event.preventDefault(); draw(); $("q").blur(); });
for (const button of document.querySelectorAll("#finder .link")) button.addEventListener("click", () => searchFor(button.textContent));
for (const id of ["q", "type", "status", "sort"]) $(id).addEventListener("input", draw);
load("contracts").then((data) => {
  contracts = data.contracts;
  const asked = new URLSearchParams(location.search).get("q");
  if (asked) { $("q").value = asked; everything(); }
  draw();
}).catch(() => problem($("count"), "Contracts"));
