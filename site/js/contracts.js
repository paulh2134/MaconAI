import { $, day, el, link, load, number, problem } from "./common.js";
import { finds, highlight, money, suggest, within } from "./search.js";

const STATUS = { approved: "Approved", unconfirmed: "Not confirmed", upcoming: "Upcoming vote" };
let contracts = [];

// Everything a search looks through: names, purpose, official wording, amount, and month and year of the vote.
const searchable = (c) => `${c.vendor} ${c.purpose ?? ""} ${c.wording} ${c.amount_label} ${day(c.date, { month: "long", year: "numeric" })}`;
const marked = (text, query) => highlight(text, query).map(([part, hit]) => (hit ? el("mark", {}, part) : part));
const everything = () => { $("type").value = ""; $("status").value = ""; };
const anyAmount = () => { $("min").value = ""; $("max").value = ""; };
const searchFor = (query) => { $("q").value = query; draw(); };

function row(c, query) {
  // Open the official wording when that is the only place the match appears.
  const buried = query && !finds(`${c.vendor} ${c.purpose ?? ""}`, query) && finds(c.wording, query);
  return el("tr", {},
    el("td", {}, el("button", { class: "link", title: `Show everything for ${c.vendor}`, onclick: () => { everything(); anyAmount(); searchFor(c.vendor); scrollTo({ top: 0 }); } }, marked(c.vendor, query))),
    el("td", {}, c.purpose ? marked(c.purpose, query) : el("span", { class: "quiet" }, "Change to an earlier agreement or order; see the wording"),
      el("details", buried ? { open: "" } : {}, el("summary", {}, "Official wording"), el("p", { class: "quiet" }, marked(c.wording, query)))),
    el("td", { class: "num" }, c.amount_label === "not stated in agenda" ? el("span", { class: "quiet" }, "Not stated") : c.amount_label.replace(/^up/, "Up")),
    el("td", {}, el("span", { class: `tag ${c.status}` }, STATUS[c.status]),
      el("p", { class: "quiet" }, day(c.date, { month: "short", day: "numeric", year: "numeric" })),
      el("p", { class: "quiet" }, link(c.agenda_url, "Agenda"), c.minutes_url && [", ", link(c.minutes_url, "minutes")])));
}

function draw() {
  const query = $("q").value.trim(), type = $("type").value, status = $("status").value, sort = $("sort").value;
  const [low, high] = ["min", "max"].map((id) => money($(id).value)), ranged = low !== null || high !== null;
  const unreadable = Number.isNaN(low) || Number.isNaN(high);
  const allowed = (c) => (!type || c.type === type) && (!status || c.status === status);
  const worded = contracts.filter((c) => finds(searchable(c), query));
  const found = unreadable ? [] : worded.filter((c) => within(c.amount, low, high));
  const shown = found.filter(allowed);
  if (sort === "amount") shown.sort((a, b) => (b.amount ?? -1) - (a.amount ?? -1));
  if (sort === "vendor") shown.sort((a, b) => a.key.localeCompare(b.key) || b.date.localeCompare(a.date));
  const names = new Set(shown.map((c) => c.key)).size;
  const who = type === "company" ? (names === 1 ? "company" : "companies") : names === 1 ? "recipient" : "recipients";
  $("count").textContent = `${number(shown.length)} ${shown.length === 1 ? "item" : "items"} with ${number(names)} ${who}`;
  const hidden = query || ranged ? found.length - shown.length : 0, better = query && !worded.length ? suggest(query, contracts.map(searchable)) : null;
  const unstated = ranged && !unreadable ? worded.filter((c) => allowed(c) && c.amount === null).length : 0;
  $("more").hidden = !hidden && !better && !unstated;
  $("more").replaceChildren(...(hidden ? [`Your filters are hiding ${number(hidden)} more. `, el("button", { class: "link", onclick: () => { everything(); draw(); } }, "Show all results"), ". "]
    : better ? ["Did you mean ", el("button", { class: "link", onclick: () => searchFor(better) }, better), "?"] : []),
    ...(unstated ? [`${number(unstated)} more ${unstated === 1 ? "doesn’t" : "don’t"} list a single dollar amount.`] : []));
  const nothing = unreadable ? "Type amounts as numbers, such as 50,000 or 1.5 million." : found.length ? "Nothing matches with these filters." : worded.length ? "Nothing matches that amount. Try a wider range." : "Nothing matches. Try a shorter or more general word.";
  $("rows").replaceChildren(...(shown.length ? shown.map((c) => row(c, query)) : [el("tr", {}, el("td", { colspan: 4 }, nothing))]));
  const address = new URLSearchParams(["q", "min", "max"].map((id) => [id, $(id).value.trim()]).filter(([, value]) => value)).toString();
  history.replaceState(null, "", address ? `?${address}` : location.pathname);
}

$("finder").addEventListener("submit", (event) => { event.preventDefault(); draw(); document.activeElement.blur(); });
for (const button of document.querySelectorAll("#finder .link")) button.addEventListener("click", () => searchFor(button.textContent));
for (const id of ["q", "type", "status", "sort"]) $(id).addEventListener("input", draw);
// Wait until an amount is finished: half-typed, "50" and "50,000" mean very different things.
for (const id of ["min", "max"]) $(id).addEventListener("change", draw);
load("contracts").then((data) => {
  contracts = data.contracts;
  const asked = new URLSearchParams(location.search);
  for (const id of ["q", "min", "max"]) if (asked.get(id)) { $(id).value = asked.get(id); everything(); }
  draw();
}).catch(() => problem($("count"), "Contracts"));
